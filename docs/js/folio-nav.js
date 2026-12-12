// Diplomatic pages: highlight, in the folio sidebar, the folio being read.
(() => {
  const sidebar = document.getElementById("page-index");
  const folios = [...document.querySelectorAll("section.folio")];
  if (!sidebar || !folios.length) return;

  const links = new Map();
  sidebar.querySelectorAll('a[href^="#"]').forEach((a) => {
    links.set(decodeURIComponent(a.getAttribute("href").slice(1)), a);
  });

  let current = null;

  function update() {
    // the reading line is just below the sticky header and title bar
    const line = (parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0) + 1;
    let active = folios[0];
    for (const folio of folios) {
      if (folio.getBoundingClientRect().top <= line) active = folio;
      else break;
    }
    if (active === current) return;

    if (current) links.get(current.id)?.removeAttribute("aria-current");
    current = active;
    const link = links.get(active.id);
    if (!link) return;
    link.setAttribute("aria-current", "location");

    // keep the highlighted folio visible inside the sidebar (without scrolling the page)
    const box = sidebar.getBoundingClientRect();
    const item = link.getBoundingClientRect();
    if (item.top < box.top || item.bottom > box.bottom) {
      sidebar.scrollTop += item.top - box.top - box.height / 2;
    }
  }

  let pending = false;
  window.addEventListener("scroll", () => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { pending = false; update(); });
  }, { passive: true });
  window.addEventListener("resize", update);
  update();
})();
