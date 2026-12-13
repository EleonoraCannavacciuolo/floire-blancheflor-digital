// Light or dark colours (style.css: :root[data-theme="dark"]).
//
// Loaded in <head>, before the page is drawn, so a dark page never flashes
// light. Without a choice of the reader the page follows the system setting;
// the switch in the ≡ menu (#theme-switch) makes a choice, which is kept in
// localStorage for the next pages and visits. Without JavaScript the switch
// stays hidden and the page is light.
(() => {
  const root = document.documentElement;
  const system = window.matchMedia("(prefers-color-scheme: dark)");
  const KEY = "theme";

  function stored() {
    try {
      return localStorage.getItem(KEY);
    } catch {
      return null; // storage blocked: follow the system
    }
  }

  function apply(theme) {
    root.dataset.theme = theme;
    const sw = document.getElementById("theme-switch");
    if (sw) sw.setAttribute("aria-checked", String(theme === "dark"));
  }

  apply(stored() || (system.matches ? "dark" : "light"));
  system.addEventListener?.("change", (e) => {
    if (!stored()) apply(e.matches ? "dark" : "light");
  });
  // the switch does not exist yet: set its state once the page is parsed
  document.addEventListener("DOMContentLoaded", () => apply(root.dataset.theme));

  document.addEventListener("click", (e) => {
    if (!e.target.closest("#theme-switch")) return;
    const theme = root.dataset.theme === "dark" ? "light" : "dark";
    try {
      localStorage.setItem(KEY, theme);
    } catch {
      /* not remembered, still switched */
    }
    apply(theme);
  });

  // another tab changed it
  window.addEventListener("storage", (e) => {
    if (e.key === KEY) apply(e.newValue || (system.matches ? "dark" : "light"));
  });
})();
