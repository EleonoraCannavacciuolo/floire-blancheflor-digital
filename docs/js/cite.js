// Home page, "Citer ce site": puts today's date in the citation and the
// BibTeX entry, and shows the "Copier" buttons. Without JavaScript the
// citation reads "(date de consultation)" and the buttons stay hidden.
(function () {
  var now = new Date();
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var iso = now.getFullYear() + '-' + pad(now.getMonth() + 1) + '-' + pad(now.getDate());
  var text = 'consulté le ' + now.toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' })
    .replace(/^1 /, '1er ').replace(/ /g, '\u00a0');

  document.querySelectorAll('[data-today]').forEach(function (el) {
    el.textContent = el.dataset.today === 'iso' ? iso : text;
  });

  function copied(button) {
    var label = button.textContent;
    button.textContent = 'Copié';
    setTimeout(function () { button.textContent = label; }, 2000);
  }

  // last resort for browsers without the clipboard API (or file:// pages):
  // select the text so that Ctrl+C copies it
  function select(el) {
    var range = document.createRange();
    range.selectNodeContents(el);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }

  document.querySelectorAll('.copy-button[data-copy]').forEach(function (button) {
    var source = document.getElementById(button.dataset.copy);
    if (!source) return;
    button.hidden = false;
    button.addEventListener('click', function () {
      var value = source.tagName === 'PRE'
        ? source.textContent
        : source.textContent.replace(/\s+/g, ' ').trim();
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(value).then(function () { copied(button); },
          function () { select(source); });
      } else {
        select(source);
      }
    });
  });
})();
