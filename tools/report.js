const cards = document.querySelectorAll(".hero");
const rows = document.querySelectorAll("tr[data-index]");
const results = document.querySelectorAll("#calculation article");
const sources = document.querySelectorAll("#inputs details");

const pair = document.querySelector("#pair");
const reference = document.querySelector("#reference");
const output = document.querySelector("#pair-output");
const {plans, purpose, label: purposeLabel, labels, mode, skipped} = JSON.parse(pair.dataset.plans);
const comparable = plans.map((p, i) => p.value === null ? null : i).filter(i => i !== null);
const brief = document.createElement("section");
brief.id = "brief";
pair.after(brief);

// Stejna desetinna stupnice pro vsechny castky. Na Number prechazime jen u sire pruhu.
const digits = plans.reduce((places, p) => Math.max(places, ...[p.value, p.change, ...Object.values(p.amounts)]
  .map(v => v?.split(".")[1]?.length || 0)), 0);
const scale = 10n ** BigInt(digits);
function units(value) {
  const [whole, fraction = ""] = value.split(".");
  return BigInt(whole + fraction.padEnd(digits, "0"));
}
function money(n, signed = false) {
  const a = n < 0n ? -n : n;
  const fraction = String(a % scale).padStart(digits, "0").replace(/0+$/, "");
  const whole = String(a / scale).replace(/\B(?=(\d{3})+(?!\d))/g, "\u00a0");
  return (n < 0n ? "−" : signed && n > 0n ? "+" : "") + whole + (fraction ? "," + fraction : "") + "\u00a0Kč";
}
// Pokracovani slova zbude, stejne jako more_or_less v presentation.py.
function moreOrLess(delta) {
  return delta ? "o " + money(delta < 0n ? -delta : delta) + (delta > 0n ? " více" : " méně") : "stejně";
}
function node(tag, text) {
  const e = document.createElement(tag);
  e.textContent = text;
  return e;
}

// Vyssi odvody znamenaji, ze zbude mene. Pri odlisnem rozsahu slozek ponechame jen celkove odvody.
function waterfall(base, selected) {
  const start = units(base.value), end = units(selected.value);
  const fees = units(base.amounts.odvody) - units(selected.amounts.odvody);
  const payments = end - start - fees;
  let changes = [];
  for (const key of new Set([...Object.keys(base.amounts), ...Object.keys(selected.amounts)])) {
    if (key === "odvody" || key === "tokPoOdvodech") continue;
    if (base.amounts[key] == null || selected.amounts[key] == null) {
      changes = [];
      break;
    }
    const change = units(base.amounts[key]) - units(selected.amounts[key]);
    if (change) changes.push([labels[key], change]);
  }
  if (changes.reduce((total, [, n]) => total + n, 0n) !== fees) changes = [["Odvody", fees]];
  if (payments) changes.unshift(["Peníze před odvody", payments]);
  const steps = [["Výchozí částka", 0n, start]];
  let balance = start;
  for (const [label, change] of changes) {
    steps.push([label, balance, balance + change]);
    balance += change;
  }
  steps.push(["Výsledná částka", 0n, end]);
  const points = steps.flatMap(([, a, b]) => [a,b]);
  const low = points.reduce((a,b) => a < b ? a : b);
  const high = points.reduce((a,b) => a > b ? a : b);
  const percent = n => Number(n * 10000n / (high - low || 1n)) / 100 + "%";
  const chart = node("figure", "");
  chart.className = "waterfall";
  chart.append(node("figcaption", "Z čeho se rozdíl skládá · kladné částky znamenají, že zbude více"));
  steps.forEach(([label, a, b], i) => {
    const total = i === 0 || i === steps.length - 1;
    const line = node("div", "");
    const track = node("span", "");
    track.setAttribute("aria-hidden", "true");
    const bar = node("i", "");
    bar.className = total ? "total" : b >= a ? "gain" : "loss";
    bar.style.left = percent((a < b ? a : b) - low);
    bar.style.width = percent(a < b ? b - a : a - b);
    track.style.setProperty("--zero", percent(-low));
    track.append(bar);
    line.append(node("span", label), track, node("b", money(b-a, !total)));
    chart.append(line);
  });
  return chart;
}
function comparePair(index, reset) {
  const plan = plans[index];
  const options = plan.change ? [plan.base] : comparable.filter(i => i !== index && plan.value !== null);
  if (reset) {
    const previous = reference.value === "" ? null : Number(reference.value);
    reference.replaceChildren(...options.map(i => new Option(plans[i].name, i)));
    reference.value = options.includes(previous) ? previous : plan.base ?? options[0] ?? "";
    reference.onchange = () => comparePair(index, false);
  }
  const base = options.length ? plans[Number(reference.value)] : null;
  reference.parentElement.hidden = !base;
  pair.querySelector("h2").textContent = base ? "Vlastní porovnání" : "Podklady pro konzultaci";
  output.replaceChildren();
  pair.hidden = false;
  const heading = node("h2", "Ke konzultaci · " + document.title);
  brief.replaceChildren(heading, node("p", mode));
  const missing = plan.change ? purposeLabel + " neúplné" : "mimo srovnání";
  const result = p => p.name + " · " + (p.value === null ? missing : purposeLabel + " " + money(units(p.value))) +
    (p.estimate ? " · odhad" : "");
  brief.append(node("h3", result(plan)));
  if (base) {
    const delta = plan.change ? units(plan.change) : units(plan.value) - units(base.value);
    const change = (plan.estimate || base.estimate ? "Odhad · " : "") +
      plan.name + " oproti „" + base.name + "“ · " + (purpose === "doplatek" ? "Změna salda" : purposeLabel) + " " +
      (purpose === "tok" ? moreOrLess(delta) : money(delta, true));
    output.append(node("strong", change));
    brief.append(node("p", "Základ · " + result(base)), node("h3", change));
    if (purpose === "tok" && plan.amounts.odvody != null && base.amounts.odvody != null) {
      const chart = waterfall(base, plan);
      output.append(chart);
      brief.append(chart.cloneNode(true));
    }
  }
  brief.append(node("h3", "Předpoklady a otevřené otázky"));
  const notes = new Set([plan, base].filter(Boolean).flatMap(p =>
    p.notes.map(text => (base ? p.name + " · " : "") + text)));
  if (skipped) notes.add("Počet vynechaných variant · " + skipped);
  if (!notes.size) notes.add("Bez upozornění pro daný účel. Ověřte úplnost příjmů a podkladů.");
  for (const text of notes) brief.append(node("p", text));
  brief.append(node("p", "K ověření · odpovídají vstupy skutečným platbám a zvolenému období?"));
}
document.querySelector("#brief-print").onclick = () => {
  document.body.classList.add("brief-only");
  window.print();
};
window.addEventListener("afterprint", () => document.body.classList.remove("brief-only"));

// Zprava s pruzkumem ma misto radku tabulky prepinace. Kombinace, kterou nejde spocitat, nema rozpis ani podklady.
const survey = window.surveyPanel?.(choose);

function choose(index) {
  const chosen = survey?.(index) ?? [index];
  const result = document.getElementById("result-" + index);
  if (result) comparePair(Number(index), true);
  else pair.hidden = true;
  for (const card of cards) card.hidden = !chosen.includes(card.dataset.index);
  for (const article of results) article.hidden = !chosen.includes(article.id.slice(7));
  for (const source of sources) source.hidden = source.id !== "source-" + result?.dataset.source;
  document.querySelector("#inputs").hidden = !result;
  for (const row of rows) {
    const active = row.dataset.index === index;
    row.classList.toggle("chosen", active);
    row.querySelector("input").checked = active;
  }
}

// Bez skriptu vede nazev primo na rozpis. S nim lze prepinat i sipkami.
for (const row of rows) {
  const link = row.querySelector("a");
  const radio = document.createElement("input");
  radio.type = "radio";
  radio.name = "variant";
  radio.value = row.dataset.index;
  radio.setAttribute("aria-controls", link.hash.slice(1));
  radio.onchange = () => choose(radio.value);
  const label = document.createElement("label");
  label.append(radio, ...link.childNodes);
  link.replaceWith(label);
  row.onclick = event => {
    if (!event.target.closest("label") && !window.getSelection().toString()) {
      radio.focus({preventScroll:true});
      radio.click();
    }
  };
}
choose(cards[0].dataset.index);

function normalize(text) {
  return text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/\s+/g, " ").trim();
}
function setupSearch(panel) {
  const search = panel.querySelector(".search");
  const input = search.querySelector("input");
  const items = Array.from(panel.querySelectorAll("li"), row => [row, normalize(row.textContent)]);
  function filter() {
    const query = normalize(input.value);
    let count = 0;
    for (const [row, text] of items) {
      row.hidden = !text.includes(query);
      if (!row.hidden) count++;
    }
    search.querySelector("output").textContent = count ? count + " z " + items.length : "Žádné shody";
  }
  input.oninput = filter;
  filter();
  search.hidden = false;
  return () => { input.value = ""; filter(); };
}
const clearCitations = setupSearch(document.getElementById("laws"));
setupSearch(document.getElementById("proofs"));

function reveal() {
  const target = document.getElementById(location.hash.slice(1));
  if (!target) return;
  if (target.id.startsWith("result-")) choose(target.id.slice(7));
  if (target.id.startsWith("source-") && target.hidden) {
    const result = Array.from(results).find(item => "source-" + item.dataset.source === target.id);
    choose(result.id.slice(7));
  }
  if (target.id.startsWith("rule-") && target.hidden) {
    clearCitations();
  }
  const panel = target.id === "inputs" ? target.querySelector("details:not([hidden])") : target.closest("details");
  if (panel) panel.open = true;
  target.scrollIntoView();
}
window.addEventListener("hashchange", reveal);
document.addEventListener("click", event => {
  const link = event.target.closest("a");
  if (link && link.hash === location.hash) reveal();
});
reveal();
