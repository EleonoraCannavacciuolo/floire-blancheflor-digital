// Diplomatic and interpretative pages: the "Diplomatique | Interprétative"
// switch opens the other edition at the line being read, at the same height
// on the screen.
//
// <ms>_lines.js (written by build.py) gives, for each line of the
// diplomatic edition, the verse of the interpretative edition it belongs to.
// Without it, or without this script, the switch is two plain links to the
// top of the other page.
(() => {
  const STORE = "view-switch";
  const lineId = (n) => "l" + String(n).padStart(4, "0");
  const barsBottom = () => {
    const bars = document.getElementById("top-bars");
    return bars ? Math.max(0, bars.getBoundingClientRect().bottom) : 0;
  };

  // ---- arriving from the other edition: put the line where it was ----
  let saved = null;
  try {
    saved = JSON.parse(sessionStorage.getItem(STORE) || "null");
    sessionStorage.removeItem(STORE);
  } catch (e) { /* storage blocked: the browser's own jump to #lNNNN is enough */ }

  if (saved && location.hash === "#" + saved.id) {
    const target = document.getElementById(saved.id);
    if (target) {
      const place = () => {
        const top = Math.max(saved.top, barsBottom());
        const y = target.getBoundingClientRect().top + window.scrollY - top;
        window.scrollTo({ top: y, behavior: "instant" });
      };
      place();
      // fonts and the lettrine indents can still move the text a little
      if (document.fonts) document.fonts.ready.then(place);
      window.addEventListener("load", place, { once: true });
    }
  }

  // ---- leaving: link to the line now at the top of the screen ----
  const control = document.querySelector(".view-switch");
  const current = control && control.querySelector("[aria-current]");
  if (!current || typeof window.linePairs !== "string") return;
  const here = current.dataset.view;

  // verse of each diplomatic line (index 0 = line l0001)
  const verseOf = [];
  let verse = 0;
  for (const c of window.linePairs) {
    verse += parseInt(c, 36);
    verseOf.push(verse);
  }
  // first diplomatic line of a verse (or of the next verse that has one)
  const lineOfVerse = (v) => {
    let lo = 0, hi = verseOf.length - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (verseOf[mid] < v) lo = mid + 1; else hi = mid;
    }
    return lo + 1;
  };

  const lines = Array.from(document.querySelectorAll("#edition-text .line[id^='l']"));

  // the first line not hidden under the sticky bars
  function lineInView() {
    const top = barsBottom();
    let lo = 0, hi = lines.length - 1;
    while (lo < hi) {
      const mid = (lo + hi) >> 1;
      if (lines[mid].getBoundingClientRect().bottom <= top + 1) lo = mid + 1; else hi = mid;
    }
    return lines[lo];
  }

  control.querySelectorAll("a[data-view]").forEach((link) => {
    if (link === current) return;
    const page = link.getAttribute("href").split("#")[0];

    // point the link at the line in view: on click, and before a middle
    // click, a right click ("copy link") or a keyboard press
    function aim(remember) {
      const line = lineInView();
      if (!line) return;
      const n = parseInt(line.id.slice(1), 10);
      const target = lineId(here === "diplomatic" ? verseOf[n - 1] || 1 : lineOfVerse(n));
      link.setAttribute("href", page + "#" + target);
      if (remember) {
        try {
          sessionStorage.setItem(STORE, JSON.stringify({
            id: target, top: Math.round(line.getBoundingClientRect().top),
          }));
        } catch (e) { /* the link alone still opens the right line */ }
      }
    }

    link.addEventListener("click", (e) => aim(!(e.ctrlKey || e.metaKey || e.shiftKey)));
    ["pointerdown", "contextmenu", "focus"].forEach((type) =>
      link.addEventListener(type, () => aim(false)));
  });
})();
