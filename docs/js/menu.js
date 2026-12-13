// Every page: the ≡ menu in the bar. It is a <details>, so it opens and
// closes without this script; this adds what a menu is expected to do:
// close with Escape (back on the ≡ button), on a click or a tab outside it,
// and after following a link inside the page.
(() => {
  const menu = document.querySelector(".site-menu");
  if (!menu) return;
  const button = menu.querySelector("summary");

  const close = (focus) => {
    if (!menu.open) return;
    menu.open = false;
    if (focus) button.focus();
  };

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.open) {
      e.preventDefault();
      close(true);
    }
  });
  document.addEventListener("click", (e) => {
    if (!menu.contains(e.target)) close(false);
  });
  document.addEventListener("focusin", (e) => {
    if (!menu.contains(e.target)) close(false);
  });
  menu.addEventListener("click", (e) => {
    const link = e.target.closest("a[href^='#']");
    if (link) close(false);
  });
})();
