// Vybrana kombinace pruzkumu. Prepinace, tabulka i rada ukazuji vzdy tutez, samotny vysledek prepne stranka pomoci show.
function surveyPanel(show) {
  const panel = document.querySelector("#switches");
  if (!panel) return null;
  const cells = JSON.parse(panel.dataset.cells);
  const known = new Map(Object.entries(cells).flatMap(([key, cell]) => cell.plans.map(plan => [plan, key])));
  const places = [...document.querySelectorAll("#survey [data-cell]")];
  const paste = document.querySelector("#paste");
  const questions = [];
  for (const input of panel.querySelectorAll("[data-axis]")) (questions[input.dataset.axis] ??= []).push(input);

  function answer(inputs) {
    return inputs[0].tagName === "SELECT" ? inputs[0].value : inputs.find(input => input.checked)?.value ?? "";
  }
  function pick(key) {
    if (cells[key]) show(cells[key].plans[0]);
  }
  for (const input of questions.flat()) input.onchange = () => pick(questions.map(answer).join(","));
  // Bez skriptu vede castka na rozpis kombinace. S nim ji staci vybrat, z klavesnice slouzi prepinace.
  for (const place of places) {
    place.querySelector("a")?.replaceWith(place.textContent);
    place.onclick = () => { if (!window.getSelection().toString()) pick(place.dataset.cell); };
  }
  panel.hidden = false;

  // Zaznamy, ktere ke kombinaci patri. U spolupracujicich osob jsou dva.
  return function mark(plan) {
    const key = known.get(plan);
    const picks = key?.split(",");
    // Moznost, se kterou by kombinace neexistovala, vybrat nejde.
    const missing = (axis, value) => !cells[picks.map((old, i) => i === axis ? value : old).join(",")];
    questions.forEach((inputs, axis) => {
      for (const input of inputs) {
        if (input.tagName === "SELECT") {
          input.value = picks?.[axis] ?? "";
          for (const option of input.options) option.disabled = !!picks && missing(axis, option.value);
          continue;
        }
        input.checked = !!picks && input.value === picks[axis];
        input.disabled = !!picks && missing(axis, input.type === "checkbox" && input.checked ? "" : input.value);
      }
    });
    for (const title of document.querySelectorAll("#survey thead .chosen")) title.classList.remove("chosen");
    for (const place of places) {
      const chosen = place.dataset.cell === key;
      place.classList.toggle("chosen", chosen);
      if (!chosen) continue;
      // Hodnoty jedineho pole maji v zahlavi vlastni radek, sloupce s popisem sahaji pres oba.
      const [first, second] = place.closest("table").tHead.rows, names = place.parentElement.querySelectorAll("th").length;
      (second ? second.cells[place.cellIndex - names] : first.cells[place.cellIndex]).classList.add("chosen");
      // Na uzkem displeji posuneme tabulku jen tolik, aby byla vybrana castka videt cela vedle nazvu radku.
      const grid = place.closest(".grid"), left = place.offsetLeft - place.parentElement.cells[0].offsetWidth;
      grid.scrollLeft = Math.max(place.offsetLeft + place.offsetWidth - grid.clientWidth, Math.min(left, grid.scrollLeft));
    }
    const verdict = panel.querySelector("#verdict"), amount = cells[key]?.amount;
    verdict.textContent = cells[key]?.note ?? "";
    if (amount) {
      const title = document.createElement("strong");
      title.textContent = amount;
      verdict.prepend(title, " ");
    }
    const code = cells[key]?.header ?? "";
    paste.hidden = !code;
    // Pevne mezery by se zkopirovaly do scenare, castky proto drzi pohromade styl.
    paste.querySelector("pre").replaceChildren(...code.split(/(\d{1,3}(?: \d{3})+)/).map((text, i) =>
      i % 2 ? Object.assign(document.createElement("span"), {textContent: text}) : text));
    return cells[key]?.plans ?? [plan];
  };
}
