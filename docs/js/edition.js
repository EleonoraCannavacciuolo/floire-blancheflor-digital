// Diplomatic pages: the abbreviations switch (in the ≡ menu), and transposed words.
(() => {
  // highlight every abbreviation glyph on/off
  const button = document.getElementById("toggle-abbreviations");
  if (button) {
    button.addEventListener("click", () => {
      const on = document.body.classList.toggle("show-abbreviations");
      button.setAttribute("aria-checked", String(on));
    });
  }

  // hovering a transposed word (or line) also highlights the one it swaps with
  const partner = (el) =>
    document.querySelector(`[data-seg="${CSS.escape(el.dataset.corresp)}"]`);

  document.querySelectorAll("[data-corresp]").forEach((el) => {
    el.addEventListener("mouseenter", () => {
      el.classList.add("transposed-active");
      partner(el)?.classList.add("transposed-active");
    });
    el.addEventListener("mouseleave", () => {
      el.classList.remove("transposed-active");
      partner(el)?.classList.remove("transposed-active");
    });
  });
})();

// Lettrines: move the lines next to each lettrine just to the right of it.
// (style.css has fallback widths if this script does not run.)
(() => {
  function place() {
    document.querySelectorAll(".line .lettrine:not(.lettrine-1)").forEach((letter) => {
      const line = letter.closest(".line");
      const text = line.querySelector(".line-text");
      const em = parseFloat(getComputedStyle(text).fontSize);
      const indent = letter.getBoundingClientRect().width / em + 0.25;
      document.querySelectorAll(`.line[data-lettrine="${line.id}"]`).forEach((l) => {
        l.style.setProperty("--lettrine-indent", indent.toFixed(2) + "em");
      });
    });
  }
  place();
  if (document.fonts) document.fonts.ready.then(place);
})();

// Touch screens never show title="" tooltips: tapping a word that has one
// (abbreviation, correction, lettrine…) shows it in a small bubble instead.
(() => {
  if (!window.matchMedia("(hover: none)").matches) return;
  const tip = document.createElement("div");
  tip.className = "tap-tip";
  tip.setAttribute("role", "tooltip");
  tip.hidden = true;
  document.body.append(tip);
  let shown = null;

  document.addEventListener("click", (e) => {
    const el = e.target.closest(".text [title]");
    if (!el || el === shown) {
      tip.hidden = true;
      shown = null;
      return;
    }
    shown = el;
    tip.textContent = el.title;
    tip.hidden = false;
    const r = el.getBoundingClientRect();
    const left = Math.min(Math.max(8, r.left), window.innerWidth - tip.offsetWidth - 8);
    tip.style.left = left + window.scrollX + "px";
    tip.style.top = r.bottom + window.scrollY + 6 + "px";
  });
})();
