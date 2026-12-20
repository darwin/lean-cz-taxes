const root = document.documentElement;
const theme = document.querySelector("#theme");
function setTheme(dark) {
  root.classList.toggle("dark", dark);
  theme.setAttribute("aria-pressed", String(dark));
}
setTheme(window.matchMedia("(prefers-color-scheme: dark)").matches);
theme.onclick = () => setTheme(!root.classList.contains("dark"));
const printButton = document.querySelector("#print");
printButton.onclick = () => window.print();
theme.hidden = printButton.hidden = false;

const cards = document.querySelectorAll(".hero");
const rows = document.querySelectorAll("tr[data-index]");
const results = document.querySelectorAll("#calculation article");
const sources = document.querySelectorAll("#inputs details");

function choose(index) {
  const result = document.getElementById("result-" + index);
  for (const card of cards) card.hidden = card.dataset.index !== index;
  for (const article of results) article.hidden = article !== result;
  for (const source of sources) source.hidden = source.id !== "source-" + result.dataset.source;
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
