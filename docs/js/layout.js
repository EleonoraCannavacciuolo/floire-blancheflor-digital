// Every page: measure the sticky bar and tell the CSS how much room it takes.
//
// --header-height  height of the bar at the top (it wraps to two rows on
//                  phones, and when the title is long)
// --sticky-offset  height covered at the top of the screen once the page is
//                  scrolled (used by anchors, the folio sidebar and labels)
// --strip-height   on phones without JavaScript, the height of the horizontal
//                  folio strip (with this script, the "Folio" menu replaces it)
//
// Without this script, style.css falls back to the desktop sizes.
(() => {
  const root = document.documentElement;
  const phone = window.matchMedia("(max-width: 700px)");

  function px(name, value) {
    root.style.setProperty(name, Math.round(value) + "px");
  }

  function measure() {
    const header = document.querySelector("header");
    const strip = document.getElementById("page-index");
    const h = header ? header.offsetHeight : 0;
    px("--header-height", h);
    px("--sticky-offset", h);
    px("--strip-height", phone.matches && strip ? strip.offsetHeight : 0);
  }

  measure();
  if ("ResizeObserver" in window) {
    const ro = new ResizeObserver(measure);
    ["header", "#page-index"].forEach((sel) => {
      const el = document.querySelector(sel);
      if (el) ro.observe(el);
    });
  } else {
    window.addEventListener("resize", measure);
  }
  phone.addEventListener?.("change", measure);
})();
