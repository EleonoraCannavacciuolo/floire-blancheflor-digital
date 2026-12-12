// Every page: measure the sticky bars and tell the CSS how much room they take.
//
// --sticky-offset  height covered at the top of the screen once the page is
//                  scrolled (used by anchors, the folio sidebar and labels)
// --top-bars-top   on phones the site header scrolls away and only the title
//                  bar stays: the bars stick at minus the header's height
// --strip-height   on phones, the height of the horizontal folio strip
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
    const bar = document.getElementById("edition-title");
    const strip = document.getElementById("page-index");
    const h = header ? header.offsetHeight : 0;
    const b = bar ? bar.offsetHeight : 0;
    px("--header-height", h);
    px("--edition-title-height", b);
    if (phone.matches) {
      px("--sticky-offset", b);          // only the title bar stays (0 if none)
      px("--top-bars-top", -h);
      px("--strip-height", strip ? strip.offsetHeight : 0);
    } else {
      px("--sticky-offset", h + b);
      px("--top-bars-top", 0);
      px("--strip-height", 0);
    }
  }

  measure();
  if ("ResizeObserver" in window) {
    const ro = new ResizeObserver(measure);
    ["header", "#edition-title", "#page-index"].forEach((sel) => {
      const el = document.querySelector(sel);
      if (el) ro.observe(el);
    });
  } else {
    window.addEventListener("resize", measure);
  }
  phone.addEventListener?.("change", measure);
})();
