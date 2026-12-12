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
