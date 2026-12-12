// Synoptic view of A, B and V (compare_xii.html).
//
// alignment.json lists one row per verse position: the line id of each
// witness at that position, or null when the witness has no verse there.
// A short run of empty rows shows one "[---]" per row, so the verses around
// it stay side by side; a run of at least MIN_RUN rows (V's lacunae, the
// passages only one version has) is shown as a single line instead.
//
// Clicking a verse leaves it where it is and scrolls the other columns so
// that the matching verses come level with it.

// Folding of long gaps. Off by default (every empty row shows "[---]");
// FOLD_GAPS = true turns runs of MIN_RUN_DEFAULT empty rows or more into one
// "[lacune]" line. Either way it can be tried from the address bar:
//   compare_xii.html?plier=0    no folding
//   compare_xii.html?plier=1    fold runs of MIN_RUN_DEFAULT rows or more
//   compare_xii.html?plier=25   fold runs of 25 rows or more
const FOLD_GAPS = false;
const MIN_RUN_DEFAULT = 10;

const plier = new URLSearchParams(location.search).get("plier");
const MIN_RUN =
  plier === null
    ? FOLD_GAPS ? MIN_RUN_DEFAULT : Infinity
    : plier === "0" ? Infinity
    : parseInt(plier, 10) > 1 ? parseInt(plier, 10)
    : MIN_RUN_DEFAULT;
const WITNESSES = ["A", "B", "V"];

// "l0137" -> 137
const verseNumber = (id) => parseInt(id.replace(/\D/g, ""), 10);

function range(rows, witness) {
  const nums = rows.map((r) => r[witness]).filter(Boolean).map(verseNumber);
  if (!nums.length) return null;
  const lo = Math.min(...nums), hi = Math.max(...nums);
  return lo === hi ? `${witness} ${lo}` : `${witness} ${lo}–${hi}`;
}

function gapLine(alignId) {
  const p = document.createElement("p");
  p.className = "line gap";
  p.dataset.align = alignId;
  p.innerHTML = '<span class="ln"></span><span class="line-text">[---]</span>';
  return p;
}

function gapRunLine(rows, witness) {
  const others = WITNESSES.filter((w) => w !== witness)
    .map((w) => range(rows, w))
    .filter(Boolean);
  const p = document.createElement("p");
  p.className = "line gap gap-run";
  p.dataset.align = rows[0].align;
  p.dataset.alignLast = rows[rows.length - 1].align;
  p.innerHTML = '<span class="ln"></span><span class="line-text"></span>';
  const text = p.lastElementChild;
  text.textContent = "[lacune]";
  if (others.length) {
    const where = document.createElement("small");
    where.textContent = others.join(" · ");
    text.append(" ", where);
    p.title = `Lacune dans ${witness} : ${others.join(", ")}`;
  }
  return p;
}

async function buildSynopticEdition() {
  const alignment = await fetch("alignment.json").then((r) => r.json());
  const docs = await Promise.all(
    WITNESSES.map((w) =>
      fetch(`xii/${w}_text-only.html`)
        .then((r) => r.text())
        .then((t) => new DOMParser().parseFromString(t, "text/html"))
    )
  );

  // per witness: align id -> the line shown for it (a run line stands for
  // every row of its run)
  const lineFor = {};

  WITNESSES.forEach((w, i) => {
    const doc = docs[i];
    const frag = document.createDocumentFragment();
    const map = (lineFor[w] = new Map());
    let run = [];

    const flush = () => {
      if (!run.length) return;
      if (run.length >= MIN_RUN) {
        const p = gapRunLine(run, w);
        run.forEach((r) => map.set(r.align, p));
        frag.append(p);
      } else {
        run.forEach((r) => {
          const p = gapLine(r.align);
          map.set(r.align, p);
          frag.append(p);
        });
      }
      run = [];
    };

    for (const row of alignment) {
      const source = row[w] ? doc.getElementById(row[w]) : null;
      if (!source) {
        run.push(row);
        continue;
      }
      flush();
      const line = document.importNode(source, true);
      line.id = `${w}-${source.id}`; // the same verse ids exist in every witness
      line.dataset.align = row.align;
      map.set(row.align, line);
      frag.append(line);
    }
    flush();
    document.getElementById(`col${w}`).append(frag);
  });

  // Keyboard: each column is one Tab stop; the arrow keys move from verse
  // to verse inside it, Enter (or Space) aligns the other columns.
  WITNESSES.forEach((w) => {
    const first = document.querySelector(`#col${w} .line`);
    document.querySelectorAll(`#col${w} .line`).forEach((l) => (l.tabIndex = -1));
    if (first) first.tabIndex = 0;
  });

  const smooth = () =>
    matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";

  function align(clicked) {
    const alignId = clicked.dataset.align;
    const ownColumn = clicked.closest(".column");
    // where the clicked verse is, measured from the top of its column
    let offset =
      clicked.getBoundingClientRect().top - ownColumn.getBoundingClientRect().top;
    // a verse outside its column's visible part (clicked from a script or
    // a link): centre it in every column, its own included
    const visible = offset >= 0 && offset + clicked.offsetHeight <= ownColumn.clientHeight;
    if (!visible) offset = (ownColumn.clientHeight - clicked.offsetHeight) / 2;

    WITNESSES.forEach((w) => {
      const target = lineFor[w].get(alignId);
      if (!target) return;
      const col = target.closest(".column");
      if (col !== ownColumn || !visible) {
        const t = target.getBoundingClientRect().top;
        const c = col.getBoundingClientRect().top;
        // scroll only this column (scrollIntoView would also scroll the page)
        col.scrollTo({ top: Math.max(0, col.scrollTop + (t - c) - offset), behavior: smooth() });
      }
      target.classList.add("highlight");
      setTimeout(() => target.classList.remove("highlight"), 1000);
    });
  }

  // the verse that Tab comes back to in its column
  function makeCurrent(line) {
    const old = line.closest(".column").querySelector('.line[tabindex="0"]');
    if (old && old !== line) old.tabIndex = -1;
    line.tabIndex = 0;
  }

  // keep a focused verse visible inside its column, below the sticky label
  function reveal(line) {
    const col = line.closest(".column");
    const label = col.querySelector("h2");
    const top = col.getBoundingClientRect().top + (label ? label.offsetHeight : 0);
    const bottom = col.getBoundingClientRect().top + col.clientHeight;
    const r = line.getBoundingClientRect();
    if (r.top < top) col.scrollTop -= top - r.top;
    else if (r.bottom > bottom) col.scrollTop += r.bottom - bottom;
  }

  const synoptic = document.querySelector(".synoptic");

  synoptic.addEventListener("click", (e) => {
    const clicked = e.target.closest(".line[data-align]");
    if (!clicked) return;
    makeCurrent(clicked);
    align(clicked);
  });

  synoptic.addEventListener("keydown", (e) => {
    const line = e.target.closest(".line[data-align]");
    if (!line) return;
    let next = null;
    if (e.key === "ArrowDown") next = line.nextElementSibling;
    else if (e.key === "ArrowUp") next = line.previousElementSibling;
    else if (e.key === "Home") next = line.parentElement.querySelector(".line");
    else if (e.key === "End") next = [...line.parentElement.querySelectorAll(".line")].pop();
    else if (e.key === "Enter" || e.key === " ") {
      e.preventDefault();
      align(line);
      return;
    } else return;
    e.preventDefault();
    if (!next || !next.matches(".line")) return;
    makeCurrent(next);
    next.focus({ preventScroll: true });
    reveal(next);
  });
}

document.addEventListener("DOMContentLoaded", buildSynopticEdition);
