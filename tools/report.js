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
  if (target && target.matches("details")) {
    target.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener("hashchange", reveal);
reveal();
