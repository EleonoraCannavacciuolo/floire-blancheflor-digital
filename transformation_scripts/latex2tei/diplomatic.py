"""Diplomatic transcriptions: folios, columns, lines, abbreviations, corrections.

The LaTeX file has one environment per manuscript page (or part of a page)
and one source line per manuscript line:

    \\begin{paginamanoscritto}{248r}       folio 248r, columns a, b…
    \\begin{paginamanoscritto}{247v bc}    folio 247v, columns b and c
    \\columnbreak                          the next column
    a line of text, with or without \\\\    a line of the manuscript
    a line holding only \\\\                room for a lettrine: no line

What the commands become
    \\lettrine[lines=N]{S}{ignor}      <hi rend="lettrine" style="line-height:N">S</hi>ignor
    a macro of the preamble          <g ref="#abbr-NAME">its characters</g>, NAME
                                     being the name of the macro (\\PAR → per);
                                     for a macro with an argument (\\tit{a}),
                                     the argument stays outside: a<g …>̃</g>
    a macro giving only letters      <g type="ligature-nt">nt</g>  (\\nt)
    a macro giving a dot below (\\canc{a})   <del type="dot-below">a</del>
    a macro giving ″ (\\invers)       <metamark function="transposition" place="above">
    a macro giving § (\\parag)        <g type="pilcrow">§</g>
    a macro giving † (\\crux)         †
    $\\cdot$, \\char"F161, \\char"F160, \\char"F1F0       <pc>…</pc>
    \\textsuperscript{s} in the text  <add place="above">s</add>
    $[$...$]$                        <del type="erasure">[...]</del>
    \\colorbox{…}{text}               text (a working highlight)
    % comments                       dropped

Commands of the project, defined in the preamble of each transcription
(the options in [ ] can be left out, or combined: [marg,mano]):
    \\sost[…]{\\canc{z}}{s}       a correction: <subst><del>z</del><add>s</add></subst>;
                                 the <del> is "dot-below" if the first argument
                                 has \\canc, "erasure" if it has $[$…$]$
    \\agg[…]{s}                   an addition: <add place="above">s</add>
        option marg              written in the margin: place="left"
        option mano              by another hand: hand="scribe2"
    \\transp{fait}                one of the two passages that a transposition
                                 sign (\\invers) swaps: <seg>; the 1st and the 2nd
                                 \\transp of the file point to each other
                                 (@corresp), then the 3rd and the 4th…
    \\rubrica{…}                  a rubric: <hi rend="rubric">
Anything before the first page (the title) is left out.
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from html import escape, unescape
from pathlib import Path

from .latex import (Converter, Macro, TexError, WRAPPERS, attributes, expand,
                    macro_argument, read_macros, read_source, strip_comment, tidy)

# punctuation of the manuscripts (Junicode / MUFI private use area)
PUNCTUATION = {"·", "\uF160", "\uF161", "\uF1F0"}
# macros that are names for the tilde: the reference is "nasal-tilde"
TILDE_MACROS = {"tit", "titm", "titen", "titan", "td"}
# one manuscript page
PAGE = re.compile(r"\\begin\{(paginamanoscritto[A-Za-z]*)\}\{([^}]*)\}")
# the commands of the project (see above), whatever their LaTeX definition
STRUCTURE = {"sost", "agg", "transp", "rubrica"}
OPTIONS = {"marg": ("place", "left"), "mano": ("hand", "scribe2")}
# $[$ and $]$ while a line is converted
OPEN, CLOSE = "\x01", "\x02"
# commands of a line that are only layout
LAYOUT = re.compile(r"\\(resetlinenumber|columnbreak|newpage|vfill|par|noindent)\b|"
                    r"\\vspace\*?\{[^}]*\}")


def ref_name(macro: str) -> str:
    """The abbreviation id of a macro: \\qui → qui, \\Molt → Molt, \\PAR → per… """
    if macro in TILDE_MACROS:
        return "nasal-tilde"
    return macro.lower() if macro.isupper() else macro


@dataclass
class Shared:
    """What the lines of one file share."""
    glyphs: Counter = field(default_factory=Counter)    # {(abbreviation id, glyph): count}
    segments: int = 0                                   # \\transp so far


class DiplomaticConverter(Converter):
    """One manuscript line: the macros of the preamble become TEI elements."""

    wrappers = {**WRAPPERS, "textsuperscript": ("add", {"place": "above"}),
                "colorbox": None}

    def __init__(self, text: str, line: int, macros: dict[str, Macro], shared: Shared):
        super().__init__(text, line)
        self.macros, self.shared = macros, shared
        self.glyphs = shared.glyphs
        # a character written with \char"…, alone, that a macro also gives
        self.char_macros = {}
        for name, m in macros.items():
            c = re.fullmatch(r'\\char"([0-9A-F]+)', m.body.strip())
            if m.args == 0 and c:
                self.char_macros.setdefault(int(c.group(1), 16), name)

    def flat(self, tex: str) -> str:
        """The TEI of a macro body: inner macros expanded, no <g>."""
        return tidy(Converter(expand(tex, self.macros, self.line), self.line).run())

    def character(self, code: int) -> str:
        c = chr(code)
        if c in PUNCTUATION:
            return f"<pc>{escape(c)}</pc>"
        if code in self.char_macros:
            return self.glyph(self.char_macros[code], escape(c))
        return escape(c, quote=False)

    def glyph(self, macro: str, content: str) -> str:
        """The TEI of what a macro gives, by what it gives."""
        text = unescape(re.sub(r"<[^>]+>", "", content))
        if text in PUNCTUATION:
            return f"<pc>{content}</pc>"
        if text == "†":
            return content
        if text == "″":
            return f'<metamark function="transposition" place="above">{content}</metamark>'
        if "§" in text:
            return f'<g type="pilcrow">{escape("§")}</g>'
        if re.fullmatch(r"[A-Za-z]+", text) and content == text:
            return f'<g type="ligature-{text}">{content}</g>'
        key = ref_name(macro)
        self.glyphs[(key, content)] += 1
        return f'<g ref="#abbr-{key}">{content}</g>'

    def math(self, xml: str) -> str:
        return {"[": OPEN, "]": CLOSE}.get(xml, xml)

    def inner(self, tex: str) -> str:
        return DiplomaticConverter(tex, self.line, self.macros, self.shared).run()

    def options(self) -> dict[str, str]:
        attrs = {}
        for option in filter(None, re.split(r"\s*,\s*", (self.optional_argument() or "").strip())):
            if option not in OPTIONS:
                self.error(f"unknown option [{option}]: {', '.join(OPTIONS)} expected")
            key, value = OPTIONS[option]
            attrs[key] = value
        return attrs

    def structure(self, name: str) -> str:
        if name == "rubrica":
            return f'<hi rend="rubric">{self.argument()}</hi>'
        if name == "transp":
            self.shared.segments += 1
            n = self.shared.segments
            other = n + 1 if n % 2 else n - 1
            return (f'<seg xml:id="transp{n}" corresp="#transp{other}">'
                    f'{self.argument()}</seg>')
        attrs = self.options()
        add_attrs = {"place": attrs.get("place", "above"),
                     **({"hand": attrs["hand"]} if "hand" in attrs else {})}
        if name == "agg":
            return f"<add{attributes(add_attrs)}>{self.argument()}</add>"
        # sost: what is struck out, then what replaces it
        deleted, added = self.argument(), self.argument()
        dots = "<del type=\"dot-below\">" in deleted
        erased = OPEN in deleted
        deleted = re.sub(r'</?del(?: type="dot-below")?>', "", deleted)
        deleted = deleted.replace(OPEN, "[").replace(CLOSE, "]")
        del_attrs = {"type": "erasure", **({"ana": "dot-below"} if dots else {})} if erased \
            else {"type": "dot-below"} if dots else {}
        if "hand" in attrs:
            del_attrs["hand"] = attrs["hand"]
        return (f"<subst><del{attributes(del_attrs)}>{deleted}</del>"
                f"<add{attributes(add_attrs)}>{added}</add></subst>")

    def special(self, name: str, m: re.Match) -> str | None:
        if name in STRUCTURE:
            return self.structure(name)
        if name == "cdot":
            return "<pc>·</pc>"
        if name == "lettrine":
            option = self.optional_argument() or ""
            letter, rest = self.argument(), self.argument()
            lines = re.search(r"lines\s*=\s*(\d+)", option)
            style = {"style": f"line-height:{lines.group(1)}"} if lines else {}
            return f'<hi{attributes({"rend": "lettrine", **style})}>{letter}</hi>{rest}'
        if name == "colorbox":
            self.argument()                  # the colour
            return self.argument()
        if name not in self.macros:
            return None
        macro = self.macros[name]
        if macro.args == 0:
            return self.glyph(name, self.flat(macro.body))
        args = []
        for _ in range(macro.args):
            tex, self.i = macro_argument(self.text, self.i, self.line)
            args.append(tex)
        one = re.fullmatch(r"#1(.*)", macro.body.strip(), re.S)
        if macro.args == 1 and one and "#" not in one.group(1):
            inner = self.inner(args[0])
            mark = self.flat(one.group(1))
            if mark == "\u0323":            # a dot below: an expunctuated letter
                return f'<del type="dot-below">{inner}</del>'
            return inner + self.glyph(name, mark)
        body = macro.body
        for k, tex in enumerate(args, 1):
            body = body.replace(f"#{k}", "{" + tex + "}")
        return self.glyph(name, self.flat(body))


def line_to_tei(tex: str, macros: dict[str, Macro], line: int, shared: Shared) -> str:
    xml = tidy(DiplomaticConverter(tex, line, macros, shared).run())
    # an erased passage: $[$...$]$
    xml = re.sub(f"{OPEN}(\\.\\.\\.|…){CLOSE}", r'<del type="erasure">[\1]</del>', xml)
    xml = xml.replace(OPEN, "[").replace(CLOSE, "]")
    # combining marks and private-use characters are written &#x…; so that they
    # can be read in an editor (a lone mark after a tag shows badly)
    return "".join(f"&#x{ord(c):04X};" if unicodedata.category(c) in ("Mn", "Co") else c
                   for c in xml)


@dataclass
class Page:
    folio: str
    columns: str                     # the letters of its columns ("" : a, b…)
    line: int
    content: list = field(default_factory=list)   # "cb" or TEI <l> content


def read_diplomatic(path: Path, warnings: list[str]):
    """(the pages, the abbreviations used {(id, glyph): count})."""
    text = read_source(path)
    begin = text.find("\\begin{document}")
    if begin < 0:
        raise TexError(0, "no \\begin{document}")
    macros = read_macros(text[:begin])
    shared = Shared()
    pages: list[Page] = []
    page = None
    # a line of text without \\, and its line number: LaTeX joins it with the
    # next line of text, unless a blank line, a lettrine or a column comes first
    pending: tuple[int, str] | None = None

    def add(number: int, s: str):
        # two lines of the manuscript on one source line: "… \\ E t de …"
        for part in re.split(r"(?<!\\)(?:\\\\)+\s*(?:\[[^\]]*\])?", s) if s else []:
            if part.strip():                 # (a line holding only \\ : room for a lettrine)
                page.content.append(line_to_tei(part, macros, number, shared))

    def flush():
        nonlocal pending
        if pending:
            add(*pending)
            pending = None

    for number, raw in enumerate(text.split("\n"), 1):
        if number <= text.count("\n", 0, begin):
            continue
        code, comment = strip_comment(raw)
        s = code.strip()
        start = PAGE.search(s)
        if start:
            if page:
                raise TexError(number, "a page begins before the end of the previous one")
            folio, _, columns = start.group(2).strip().partition(" ")
            page = Page(folio, columns.strip(), number)
            pages.append(page)
            continue
        if re.search(r"\\end\{paginamanoscritto[A-Za-z]*\}", s):
            flush()
            page = None
            continue
        if page is None:
            continue                         # the title
        if not s:
            if not comment:                  # a blank line ends the paragraph
                flush()
            continue
        if "\\columnbreak" in s:
            if LAYOUT.sub("", s).strip():
                raise TexError(number, "text on the line of \\columnbreak")
            flush()
            page.content.append("cb")
            continue
        s = LAYOUT.sub("", s).strip()
        if not s:
            continue
        if re.search(r"(?<!\\)(?:\\\\)*\\$", s):
            warnings.append(f"line {number}: odd backslash at the end of the line, ignored")
            s = s[:-1].rstrip()
        if pending:
            if s.startswith("\\lettrine"):
                flush()
            else:
                warnings.append(f"line {pending[0]}: line without \\\\ at the end, "
                                f"joined with line {number} as LaTeX does")
                s, number = pending[1] + " " + s, pending[0]
                pending = None
        if re.search(r"(?<!\\)(?:\\\\)+\s*(\[[^\]]*\])?$", s):
            add(number, s)
        else:
            pending = (number, s)
    if page:
        raise TexError(page.line, "the page is not closed")
    if shared.segments % 2:
        warnings.append(f"{shared.segments} \\transp: the last one has no partner")
    return pages, shared.glyphs


def body_lines(pages: list[Page], facs) -> list[str]:
    """<pb/>, <cb/> and <l> lines; facs(folio) gives the image of a folio."""
    out, folio = [], None
    for page in pages:
        if page.folio != folio:
            out.append(f'<pb{attributes({"n": page.folio, "facs": facs(page.folio)})}/>')
            folio = page.folio
        letters = page.columns or "abcdefgh"
        column = 0
        out.append(f'<cb n="{letters[0]}"/>')
        for item in page.content:
            if item == "cb":
                column += 1
                if column >= len(letters):
                    raise TexError(page.line, f"folio {page.folio}: more columns than {page.columns!r}")
                out.append(f'<cb n="{letters[column]}"/>')
            else:
                out.append(f"<l>{item}</l>")
    return out


def folio_index(folio: str) -> int:
    m = re.fullmatch(r"(\d+)([rv])", folio)
    if not m:
        raise TexError(0, f"folio {folio!r}: a number and r or v expected")
    return int(m.group(1)) * 2 + (m.group(2) == "v")


def facs_numbering(first_folio: str, first_image: int, pattern: str):
    """facs(folio) for images numbered one per page from the first folio."""
    def facs(folio: str) -> str:
        return pattern.format(first_image + folio_index(folio) - folio_index(first_folio))
    return facs


def abbreviation_list(template: str, glyphs: Counter) -> str:
    """The <list type="abbreviations"> of the <back>, one <item> per abbreviation used.

    The expansion written in the list is kept for the ids that were already
    there; a new id gets its own name."""
    m = re.search(r'(<list type="abbreviations">)(.*?)(\n\s*</list>)', template, re.S)
    if not m:
        return template
    known = {i.group(1): i.group(2).strip() for i in
             re.finditer(r'<item xml:id="abbr-([^"]+)">.*?<expan>(.*?)</expan>', m.group(2), re.S)}
    seen: dict[str, str] = {}
    for (key, content), _ in glyphs.most_common():
        seen.setdefault(key, content)
    items = []
    for key in sorted(seen, key=lambda k: (k.lower(), k)):
        glyph = re.sub(r"<[^>]+>", "", seen[key])
        glyph = "".join(c if c.isascii() and c.isprintable() else f"&#x{ord(c):04X};" for c in unescape(glyph))
        expan = known.get(key, key)
        items.append(f'\n          <item xml:id="abbr-{key}">\n'
                     f'            <abbr type="{key}">{glyph}</abbr> stands for <expan>{expan}</expan>\n'
                     f'          </item>')
    return template[:m.start(2)] + "".join(items) + template[m.end(2):]
