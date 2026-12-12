// Diplomatic pages: the "Abréviations" button, and transposed words.
(() => {
  // highlight every abbreviation glyph on/off
  const button = document.getElementById("toggle-abbreviations");
  if (button) {
    button.addEventListener("click", () => {
      const on = document.body.classList.toggle("show-abbreviations");
      button.setAttribute("aria-pressed", String(on));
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
