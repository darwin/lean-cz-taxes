const root = document.documentElement;
const theme = document.querySelector("#theme");
function setTheme(dark) {
  root.classList.toggle("dark", dark);
  theme.setAttribute("aria-pressed", String(dark));
}
setTheme(window.matchMedia("(prefers-color-scheme: dark)").matches);
theme.onclick = () => setTheme(!root.classList.contains("dark"));
document.querySelector("#print").onclick = () => window.print();
const picker = document.querySelector("#variant");
if (picker) {
  function choose() {
    for (const card of document.querySelectorAll(".hero")) {
      card.hidden = card.dataset.index !== picker.value;
    }
    for (const row of document.querySelectorAll("tr[data-index]")) {
      row.classList.toggle("chosen", row.dataset.index === picker.value);
    }
  }
  picker.onchange = choose;
  choose();
}
function reveal() {
  const target = document.getElementById(location.hash.slice(1));
  const panel = target?.closest("details");
  if (!panel) return;
  if (picker && panel.id.startsWith("result-")) {
    picker.value = panel.id.slice(7);
    picker.onchange();
  }
  panel.open = true;
  target.scrollIntoView();
}
window.addEventListener("hashchange", reveal);
document.addEventListener("click", event => {
  const link = event.target.closest("a");
  if (link && link.hash === location.hash) reveal();
});
reveal();
