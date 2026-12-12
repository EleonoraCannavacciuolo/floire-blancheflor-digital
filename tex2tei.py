#!/usr/bin/env python3
"""Rewrite the interpretative TEI files and the synoptic alignment from the LaTeX edition.

Usage
    python tex2tei.py            rewrite the TEI files and docs/alignment.json
    python tex2tei.py --check    only report whether they are what the .tex
                                 gives (exit code 1 if not)
    python tex2tei.py --report   also list the places where the columns of
                                 the .tex look shifted by a line or two

Then run  python build.py  to regenerate the HTML pages.

The LaTeX file (files_tex/EdSinottica.tex) is the source of the
interpretative edition of the three manuscripts of the Première version.
It is a paracol document with one column per manuscript:

    \\testoV, \\testoB, \\testoA          switch to a column (\\switchcolumn[n])
    \\testoVSinc, \\testoBSinc, …         switch and line the columns up
                                         (\\switchcolumn[n]*)
    one verse per source line, ending with \\\\
    a line holding only \\\\              an empty row, keeps the columns level
    \\\\%footnote                        an empty row that only makes room for
                                         the footnotes of another column on
                                         the printed page: not a row of the
                                         synoptic view

What it writes
  files_xml/X_normalised.xml   one <l> per verse, in the <body>; the
                               <teiHeader> and everything outside the
                               <body> are kept as they are
  docs/alignment.json          the rows of the synoptic view: verses that
                               stand side by side in the .tex share a row

How the LaTeX becomes TEI
  \\textbf{O} at the start of a verse      <hi rend="initial">O</hi>
  \\footnote{…}                           <note>…</note> (not shown on the site)
  \\textsuperscript{…}, \\textit{…}        <hi rend="sup">, <hi rend="italic">
  \\"i  \\char"0364  $\\dagger$  $[$  <<    ï, the character, †, [, «
  the macros of the preamble (\\canc, \\esuper, \\cruxdesp…) are expanded
  % comments are dropped
Any other command stops the script with its line number, so that nothing
is lost silently.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# LaTeX source → (TEI file of each witness, alignment file of the synoptic view)
SOURCES = [
    {
        "tex": ROOT / "files_tex" / "EdSinottica.tex",
        "tei": ROOT / "files_xml" / "{sigil}_normalised.xml",
        "alignment": ROOT / "docs" / "alignment.json",
    },
]

# \testoA, \testoBSinc… : the macro names that switch column; the letter is
# the manuscript siglum
COLUMN_MACRO = re.compile(r"testo([A-Z])(?:Sinc)?")

# accents written as \"i, \'e…  (combining character added after the letter)
ACCENTS = {'"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302",
           "~": "\u0303", "c": "\u0327", "d": "\u0323", "=": "\u0304"}
# commands that stand for a character
SYMBOLS = {"dagger": "†", "ddagger": "‡", "S": "§", "P": "¶", "ldots": "…",
           "dots": "…", "textellipsis": "…", "oe": "œ", "OE": "Œ", "ae": "æ",
           "AE": "Æ", "ss": "ß", "i": "ı", "j": "ȷ", "guillemotleft": "«",
           "guillemotright": "»", "textendash": "–", "textemdash": "—",
           "nobreakspace": "\u00a0", "textasciitilde": "~"}
ESCAPED = set("%&#$_{} ")
# text ligatures of TeX fonts (fontspec Ligatures=TeX)
LIGATURES = [("---", "—"), ("--", "–"), ("``", "“"), ("''", "”"),
             ("<<", "«"), (">>", "»"), ("~", "\u00a0")]
# \command{…} → TEI element
WRAPPERS = {"textsuperscript": ("hi", {"rend": "sup"}),
            "textit": ("hi", {"rend": "italic"}),
            "emph": ("hi", {"rend": "italic"}),
            "textbf": ("hi", {"rend": "bold"}),
            "footnote": ("note", {})}


class TexError(Exception):
    def __init__(self, line: int, message: str):
        super().__init__(f"line {line}: {message}")


# ---------------------------------------------------------------- the preamble

@dataclass
class Macro:
    args: int
    body: str


def braced(text: str, start: int, line: int) -> tuple[str, int]:
    """The content of the {…} group opening at text[start], and the index after it."""
    if start >= len(text) or text[start] != "{":
        raise TexError(line, f"'{{' expected: {text[start:start + 30]!r}")
    depth, i = 0, start
    while i < len(text):
        c = text[i]
        if c == "\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1
    raise TexError(line, "unbalanced braces")


def read_macros(preamble: str) -> dict[str, Macro]:
    macros = {}
    for m in re.finditer(r"\\(?:re)?newcommand\s*\{?\\([A-Za-z]+)\}?\s*(?:\[(\d)\])?\s*(?=\{)", preamble):
        line = preamble.count("\n", 0, m.start()) + 1
        body, _ = braced(preamble, m.end(), line)
        macros[m.group(1)] = Macro(int(m.group(2) or 0), body)
    return macros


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


# ----------------------------------------------------------- LaTeX → TEI text

def expand(text: str, macros: dict[str, Macro], line: int) -> str:
    """Replace the macros of the preamble by their definition."""
    for _ in range(20):
        out, i, changed = [], 0, False
        while i < len(text):
            m = re.compile(r"\\([A-Za-z]+)\s*").match(text, i) if text[i] == "\\" else None
            if m and m.group(1) in macros:
                macro, j = macros[m.group(1)], m.end()
                body = macro.body
                for k in range(1, macro.args + 1):
                    while j < len(text) and text[j] == " ":
                        j += 1
                    if j < len(text) and text[j] == "{":
                        arg, j = braced(text, j, line)
                    elif j < len(text) and text[j] == "\\":
                        a = re.compile(r"\\([A-Za-z]+|.)").match(text, j)
                        arg, j = a.group(), a.end()
                    else:
                        arg, j = text[j:j + 1], j + 1
                    body = body.replace(f"#{k}", "{" + arg + "}")
                # a control word swallows the spaces after it, unless its body
                # is followed by nothing
                out.append("{" + body + "}")
                i, changed = j, True
            elif text[i] == "\\" and i + 1 < len(text):
                out.append(text[i:i + 2])
                i += 2
            else:
                out.append(text[i])
                i += 1
        text = "".join(out)
        if not changed:
            return text
    raise TexError(line, "macros expand without end")


class Converter:
    """Turns the LaTeX of one verse into TEI markup (an XML string)."""

    def __init__(self, text: str, line: int):
        self.text, self.i, self.line = text, 0, line

    def error(self, message: str):
        raise TexError(self.line, message)

    def run(self) -> str:
        xml = self.parse(top=True)
        return xml

    def parse(self, top=False, math=False) -> str:
        out = []
        while self.i < len(self.text):
            c = self.text[self.i]
            if c == "}":
                if top:
                    self.error("unbalanced '}'")
                self.i += 1
                return "".join(out)
            if c == "{":
                self.i += 1
                out.append(self.parse())
            elif c == "$":
                self.i += 1
                if math:
                    return "".join(out)
                out.append(self.parse(math=True))
            elif c == "\\":
                out.append(self.command(math))
            else:
                for tex, char in LIGATURES:
                    if self.text.startswith(tex, self.i):
                        out.append(escape(char, quote=False))
                        self.i += len(tex)
                        break
                else:
                    out.append(escape(c, quote=False))
                    self.i += 1
        if not top:
            self.error("unbalanced '{' or '$'")
        return "".join(out)

    def argument(self) -> str:
        """The next argument: a {group}, a command or one character."""
        while self.text[self.i:self.i + 1] == " ":
            self.i += 1
        if self.text[self.i:self.i + 1] == "{":
            self.i += 1
            return self.parse()
        if self.text[self.i:self.i + 1] == "\\":
            return self.command(False)
        if self.i >= len(self.text):
            self.error("argument missing")
        self.i += 1
        return escape(self.text[self.i - 1], quote=False)

    def command(self, math: bool) -> str:
        m = re.compile(r"\\([A-Za-z]+)\s*|\\(.)").match(self.text, self.i)
        if not m:
            self.error("lone backslash")
        self.i = m.end()
        name, symbol = m.group(1), m.group(2)
        if symbol is not None:
            if symbol in ACCENTS:
                return self.argument() + ACCENTS[symbol]
            if symbol in ESCAPED:
                return escape(symbol, quote=False)
            if symbol == "\\":
                self.error("\\\\ inside a verse (one verse per line)")
            self.error(f"unknown command \\{symbol}")
        if name in ACCENTS:                       # \c{c}, \d{o}
            return self.argument() + ACCENTS[name]
        if name in SYMBOLS:
            return SYMBOLS[name]
        if name == "char":
            n = re.compile(r'"([0-9A-Fa-f]+)|(\d+)|`(.)').match(self.text, self.i)
            if not n:
                self.error("\\char without a character number")
            self.i = n.end()
            while self.text[self.i:self.i + 1] == " ":
                self.i += 1
            code = int(n.group(1), 16) if n.group(1) else \
                int(n.group(2)) if n.group(2) else ord(n.group(3))
            return escape(chr(code), quote=False)
        if name in WRAPPERS:
            element, attributes = WRAPPERS[name]
            content = self.argument()
            if name == "textbf" and not self.text[:m.start()].strip(" {") and \
                    len(re.sub(r"<[^>]*>|&\w+;", "x", content)) == 1:
                attributes = {"rend": "initial"}   # the initial of a section
            attrs = "".join(f' {k}="{v}"' for k, v in attributes.items())
            return f"<{element}{attrs}>{content.strip() if name == 'footnote' else content}</{element}>"
        self.error(f"unknown command \\{name}")


def verse_to_tei(tex: str, macros: dict[str, Macro], line: int) -> str:
    xml = Converter(expand(tex, macros, line), line).run()
    xml = unicodedata.normalize("NFC", xml)
    # the space before a footnote goes after it: "plus <note/> bele" → "plus<note/> bele"
    xml = re.sub(r"\s+(<note>(?:(?!</note>).)*</note>)\s*", r"\1 ", xml)
    xml = re.sub(r"\s+", " ", xml).strip()
    return xml


# ------------------------------------------------------------ the paracol body

@dataclass
class Row:
    line: int                 # line of the .tex
    tei: str | None           # the verse in TEI markup; None for an empty row
    room_for_notes: bool = False   # \\%footnote: not a row of the synoptic view


@dataclass
class Segment:
    """The text between two places where the columns are lined up."""
    rows: dict[str, list[Row]] = field(default_factory=dict)


def strip_comment(line: str) -> tuple[str, str]:
    m = re.search(r"(?<!\\)(?:\\\\)*%", line)
    if not m:
        return line, ""
    return line[:m.end() - 1], line[m.end():]


def read_tex(path: Path, warnings: list[str]):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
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
    pending: tuple[int, str] | None = None   # a verse without \\ (joins the next line)

    def add_row(line: int, tex: str, comment: str):
        rows = segments[-1].rows[column]
        if tex.strip():
            rows.append(Row(line, verse_to_tei(tex, text_macros, line)))
        else:
            rows.append(Row(line, None, room_for_notes="footnote" in comment.lower()))

    def flush():
        nonlocal pending
        if pending:
            add_row(*pending, "")
            pending = None

    for offset, raw in enumerate(lines):
        line = first_line + offset
        if offset == 0:
            raw = raw.lstrip()
        code, comment = strip_comment(raw)
        s = code.strip()
        if not s:
            if not comment and pending:   # blank line: end of the paragraph
                flush()
            continue
        switch = re.fullmatch(r"\\([A-Za-z]+)", s)
        if switch and switch.group(1) in switches:
            flush()
            sigil, _, sync = switches[switch.group(1)]
            if sync:
                segments.append(Segment({x: [] for x in sigla.values()}))
            column = sigil
            continue
        if re.search(r"\\switchcolumn", s):
            raise TexError(line, "\\switchcolumn used directly; use the \\testo… macros")
        if pending:                         # LaTeX would join the two lines
            warnings.append(f"line {pending[0]}: verse without \\\\ at the end, "
                            f"joined with line {line} as LaTeX does")
            s = pending[1] + " " + s
            line = pending[0]
            pending = None
        if re.search(r"(?<!\\)(?:\\\\)*\\$", s):     # "verse\" : a space for LaTeX
            warnings.append(f"line {line}: odd backslash at the end of the line, ignored")
            s = s[:-1].rstrip()
        m = re.fullmatch(r"(.*?)\\\\(\\?)\s*(?:\[[^\]]*\])?", s)
        if m:
            if m.group(2):
                warnings.append(f"line {line}: stray backslash after \\\\")
            add_row(line, m.group(1), comment)
        else:
            pending = (line, s)
    flush()
    return sigla, segments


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


def tei_file(template: str, verses: list[str], source: str) -> str:
    """The TEI file with a new <body>; the rest of the file is kept."""
    body = "\n".join(f"    <l>{v}</l>" for v in verses)
    new = (f"<body>\n    <!-- Generated from {source} by tex2tei.py:"
           f" edit the .tex, not this file. -->\n{body}\n  </body>")
    result, n = re.subn(r"<body>.*?</body>", lambda _: new, template, count=1, flags=re.S)
    if n != 1:
        raise TexError(0, "the TEI file has no <body>")
    return result


def report(segments, sigla, rows_by_sigil, aligned):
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing, report stale files")
    parser.add_argument("--report", action="store_true", help="list rows that look shifted")
    args = parser.parse_args()

    stale = []
    for source in SOURCES:
        tex = source["tex"]
        name = tex.relative_to(ROOT).as_posix()
        warnings: list[str] = []
        try:
            sigla_by_col, segments = read_tex(tex, warnings)
        except TexError as e:
            print(f"{name}, {e}")
            return 1
        sigla = [sigla_by_col[c] for c in sorted(sigla_by_col)]
        sigla_sorted = sorted(sigla)
        rows_by_sigil = {s: [r for seg in segments for r in seg.rows[s] if r.tei is not None]
                         for s in sigla}
        aligned = alignment(segments, sigla_sorted)
        outputs = {}
        for s in sigla_sorted:
            path = Path(str(source["tei"]).format(sigil=s))
            template = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            outputs[path] = tei_file(template, [r.tei for r in rows_by_sigil[s]], name)
        outputs[source["alignment"]] = json.dumps(aligned, indent=2, ensure_ascii=False)

        for w in warnings:
            print(f"{name}, {w}")
        print(f"{name}: " + ", ".join(f"{s} {len(rows_by_sigil[s])} verses" for s in sigla_sorted)
              + f"; {len(aligned)} synoptic rows")
        if args.report:
            for line in report(segments, sigla_sorted, rows_by_sigil, aligned):
                print(f"  {line}")

        for path, content in outputs.items():
            old = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else None
            if old == content:
                continue
            if args.check:
                stale.append(path)
            else:
                path.write_text(content, encoding="utf-8", newline="\n")
                print(f"wrote {path.relative_to(ROOT).as_posix()}")
    if stale:
        print("These files do not match the LaTeX source; run  python tex2tei.py")
        for path in stale:
            print(f"  {path.relative_to(ROOT).as_posix()}")
        return 1
    if args.check:
        print("The TEI files and the alignment are up to date with the LaTeX source.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
