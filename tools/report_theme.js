(() => {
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
})();
