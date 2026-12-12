"""Interpretative editions: one <l> per verse, the macros expanded.

Two kinds of LaTeX file:

  synoptic   files_tex/EdSinottica.tex, a paracol document with one column
             per manuscript; it also gives the rows of the synoptic view
                 \\testoV, \\testoB, \\testoA     switch to a column (\\switchcolumn[n])
                 \\testoVSinc, …                switch and line the columns up
                                               (\\switchcolumn[n]*)
                 a line holding only \\\\         an empty row, keeps the columns level
                 \\\\%footnote                   an empty row that only makes room for
                                               the footnotes of another column on the
                                               printed page: not a row of the synoptic
                                               view
  text       a single text (testo_roman.tex): every line of the document that
             ends with \\\\ is a verse

In both, one verse per source line, ending with \\\\.

  \\textbf{O} at the start of a verse      <hi rend="initial">O</hi>
  \\footnote{…}                           <note>…</note> (not shown on the site)
  \\textsuperscript{…}, \\textit{…}        <hi rend="sup">, <hi rend="italic">
  \\"i  \\char"0364  $\\dagger$  $[$  <<    ï, the character, †, [, «
  the macros of the preamble (\\canc, \\esuper, \\crux…) are expanded
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from pathlib import Path

from .latex import Macro, TexError, read_macros, read_source, strip_comment, verse_to_tei

# \testoA, \testoBSinc… : the macro names that switch column; the letter is
# the manuscript siglum
COLUMN_MACRO = re.compile(r"testo([A-Z])(?:Sinc)?")


@dataclass
class Row:
    line: int                 # line of the .tex
    tei: str | None           # the verse in TEI markup; None for an empty row
    room_for_notes: bool = False   # \\%footnote: not a row of the synoptic view


@dataclass
class Segment:
    """The text between two places where the columns are lined up."""
    rows: dict[str, list[Row]] = field(default_factory=dict)


def column_switches(macros: dict[str, Macro]) -> dict[str, tuple[str, int, bool]]:
    """{macro name: (siglum, column number, lines the columns up)}"""
    switches = {}
    for name, macro in macros.items():
        m = re.fullmatch(r"\s*\\switchcolumn\s*\[(\d+)\]\s*(\*?)\s*", macro.body)
        n = COLUMN_MACRO.fullmatch(name)
        if m and n:
            switches[name] = (n.group(1), int(m.group(1)), m.group(2) == "*")
    columns = {}
    for sigil, col, _ in switches.values():
        if columns.setdefault(col, sigil) != sigil:
            raise TexError(0, f"column {col} is given to both {columns[col]} and {sigil}")
    return switches


class VerseReader:
    """Cuts the lines of a document into verses ending with \\\\, as LaTeX reads them."""

    def __init__(self, macros: dict[str, Macro], warnings: list[str]):
        self.macros, self.warnings = macros, warnings
        self.pending: tuple[int, str] | None = None   # a verse without \\ (joins the next line)
        self.add = None                               # add(line, tex or "", comment)

    def flush(self):
        if self.pending:
            self.add(*self.pending, "")
            self.pending = None

    def blank(self, comment: str):
        if not comment and self.pending:   # blank line: end of the paragraph
            self.flush()

    def line(self, line: int, s: str, comment: str):
        if self.pending:                    # LaTeX would join the two lines
            self.warnings.append(f"line {self.pending[0]}: verse without \\\\ at the end, "
                                 f"joined with line {line} as LaTeX does")
            s = self.pending[1] + " " + s
            line = self.pending[0]
            self.pending = None
        if re.search(r"(?<!\\)(?:\\\\)*\\$", s):     # "verse\" : a space for LaTeX
            self.warnings.append(f"line {line}: odd backslash at the end of the line, ignored")
            s = s[:-1].rstrip()
        m = re.fullmatch(r"(.*?)\\\\(\\?)\s*(?:\[[^\]]*\])?", s)
        if m:
            if m.group(2):
                self.warnings.append(f"line {line}: stray backslash after \\\\")
            self.add(line, m.group(1), comment)
        else:
            self.pending = (line, s)


def read_synoptic(path: Path, warnings: list[str]):
    """(sigla by column number, segments) of a paracol document."""
    text = read_source(path)
    begin = re.search(r"\\begin\{paracol\}\{(\d+)\}", text)
    end = text.find("\\end{paracol}")
    if not begin or end < 0:
        raise TexError(0, "no \\begin{paracol}…\\end{paracol}")
    macros = read_macros(text[:begin.start()])
    switches = column_switches(macros)
    sigla = {col: sigil for sigil, col, _ in switches.values()}
    if len(sigla) != int(begin.group(1)):
        raise TexError(0, f"{begin.group(1)} columns but switch macros for {sorted(sigla.values())}")
    text_macros = {k: v for k, v in macros.items() if k not in switches}

    first_line = text.count("\n", 0, begin.end()) + 1
    lines = text[begin.end():end].split("\n")
    segments = [Segment({s: [] for s in sigla.values()})]
    column = sigla[0]           # paracol starts in the first column
    reader = VerseReader(text_macros, warnings)

    def add_row(line: int, tex: str, comment: str):
        rows = segments[-1].rows[column]
        if tex.strip():
            rows.append(Row(line, verse_to_tei(tex, text_macros, line)))
        else:
            rows.append(Row(line, None, room_for_notes="footnote" in comment.lower()))
    reader.add = add_row

    for offset, raw in enumerate(lines):
        line = first_line + offset
        if offset == 0:
            raw = raw.lstrip()
        code, comment = strip_comment(raw)
        s = code.strip()
        if not s:
            reader.blank(comment)
            continue
        switch = re.fullmatch(r"\\([A-Za-z]+)", s)
        if switch and switch.group(1) in switches:
            reader.flush()
            sigil, _, sync = switches[switch.group(1)]
            if sync:
                segments.append(Segment({x: [] for x in sigla.values()}))
            column = sigil
            continue
        if re.search(r"\\switchcolumn", s):
            raise TexError(line, "\\switchcolumn used directly; use the \\testo… macros")
        reader.line(line, s, comment)
    reader.flush()
    return sigla, segments


# the lines of a single text that are layout, not verses
LAYOUT = re.compile(r"\\(begin|end)\{[A-Za-z*]+\}(\{[^}]*\})*|\\(modulolinenumbers|linenumbers|"
                    r"resetlinenumber|vspace\*?|newpage|clearpage|noindent|par|bigskip|"
                    r"medskip|smallskip)\b(\[[^\]]*\])?(\{[^}]*\})?")


def read_text(path: Path, warnings: list[str]) -> list[Row]:
    """The verses of a document holding one text (between \\begin{document} and \\end{document})."""
    text = read_source(path)
    begin = text.find("\\begin{document}")
    end = text.find("\\end{document}")
    if begin < 0 or end < 0:
        raise TexError(0, "no \\begin{document}…\\end{document}")
    macros = read_macros(text[:begin])
    first_line = text.count("\n", 0, begin) + 1
    rows: list[Row] = []

    def add_row(line: int, tex: str, comment: str):
        if tex.strip():
            rows.append(Row(line, verse_to_tei(tex, macros, line)))
    reader = VerseReader(macros, warnings)
    reader.add = add_row

    for offset, raw in enumerate(text[begin:end].split("\n")):
        line = first_line + offset
        code, comment = strip_comment(raw)
        s = LAYOUT.sub("", code).strip()
        if not s:
            if not code.strip():
                reader.blank(comment)
            continue
        reader.line(line, s, comment)
    reader.flush()
    return rows


# ------------------------------------------------------------------ the output

def alignment(segments: list[Segment], sigla: list[str]) -> list[dict]:
    """The rows of the synoptic view, with the line id of each witness (or null)."""
    count = {s: 0 for s in sigla}
    rows = []
    for segment in segments:
        columns = {s: [r for r in segment.rows[s] if not r.room_for_notes] for s in sigla}
        for i in range(max(map(len, columns.values()), default=0)):
            row = {}
            for s in sigla:
                r = columns[s][i] if i < len(columns[s]) else None
                if r and r.tei is not None:
                    count[s] += 1
                    row[s] = f"l{count[s]:04d}"
                else:
                    row[s] = None
            if any(row.values()):
                rows.append({"align": f"{len(rows) + 1:04d}", **row})
    return rows


def report(sigla, rows_by_sigil, aligned):
    """Places where a column looks shifted against another by one or two rows."""
    def plain(xml):
        return re.sub(r"\s+", " ", re.sub(r"<note>.*?</note>|<[^>]+>", "", xml)).lower()
    text = {s: {f"l{i + 1:04d}": plain(r.tei) for i, r in enumerate(rows_by_sigil[s])} for s in sigla}
    where = {s: {f"l{i + 1:04d}": r.line for i, r in enumerate(rows_by_sigil[s])} for s in sigla}
    found = []
    for a, b in [(x, y) for i, x in enumerate(sigla) for y in sigla[i + 1:]]:
        def sim(i, j):
            if not (0 <= j < len(aligned)) or not aligned[i][a] or not aligned[j][b]:
                return 0.0
            return difflib.SequenceMatcher(None, text[a][aligned[i][a]], text[b][aligned[j][b]]).ratio()
        run = []
        for i in range(len(aligned)):
            here = sim(i, i)
            best = max((-2, -1, 1, 2), key=lambda d: sim(i, i + d))
            if here < 0.5 and sim(i, i + best) > here + 0.3:
                run.append((i, best))
                continue
            if len(run) >= 3:
                i0, d = run[0]
                found.append(f"{a} line {where[a][aligned[i0][a]]} / {b} line "
                             f"{where[b].get(aligned[i0 + d][b], '?')}: {b} looks "
                             f"{abs(d)} row{'s' if abs(d) > 1 else ''} "
                             f"{'lower' if d > 0 else 'higher'} for {len(run)} rows")
            run = []
    return found
