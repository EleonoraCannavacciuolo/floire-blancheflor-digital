"""What every LaTeX → TEI conversion of the project shares.

The macros of the preamble, a small reader of LaTeX text that turns it into
TEI markup, comments, and the writing of the <body> of a TEI file.
Only the commands used in the editions are known: any other one stops the
conversion with its line number, so that nothing is lost silently.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from html import escape

# accents written as \"i, \'e…  (combining character added after the letter)
ACCENTS = {'"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302",
           "~": "\u0303", "c": "\u0327", "d": "\u0323", "=": "\u0304",
           # math accents: $\tilde{e}$
           "tilde": "\u0303", "bar": "\u0304", "dot": "\u0307", "ddot": "\u0308"}
# commands that stand for a character
SYMBOLS = {"dagger": "†", "ddagger": "‡", "S": "§", "P": "¶", "ldots": "…",
           "dots": "…", "textellipsis": "…", "oe": "œ", "OE": "Œ", "ae": "æ",
           "AE": "Æ", "ss": "ß", "i": "ı", "j": "ȷ", "guillemotleft": "«",
           "guillemotright": "»", "textendash": "–", "textemdash": "—",
           "nobreakspace": "\u00a0", "textasciitilde": "~", "cdot": "·"}
ESCAPED = set("%&#$_{} ")
# text ligatures of TeX fonts (fontspec Ligatures=TeX)
LIGATURES = [("---", "—"), ("--", "–"), ("``", "“"), ("''", "”"),
             ("<<", "«"), (">>", "»"), ("~", "\u00a0")]
# \command{…} → TEI element (None: only the content is kept)
WRAPPERS = {"textsuperscript": ("hi", {"rend": "sup"}),
            "textit": ("hi", {"rend": "italic"}),
            "emph": ("hi", {"rend": "italic"}),
            "textbf": ("hi", {"rend": "bold"}),
            "mathrm": None,
            "footnote": ("note", {})}
# \char"0305e is U+0305 followed by "e": TeX only reads capital hexadecimal digits
CHAR = re.compile(r'"([0-9A-F]+)|(\d+)|`\\?(.)')
CONTROL = re.compile(r"\\([A-Za-z]+)\s*|\\(.)")


class TexError(Exception):
    def __init__(self, line: int, message: str):
        super().__init__(f"line {line}: {message}" if line else message)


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


def strip_comment(line: str) -> tuple[str, str]:
    """(the code, the comment) of one line; \\% is a percent sign, \\\\% a comment."""
    m = re.search(r"(?<!\\)(?:\\\\)*%", line)
    if not m:
        return line, ""
    return line[:m.end() - 1], line[m.end():]


def without_comments(text: str) -> str:
    return "\n".join(strip_comment(line)[0] for line in text.split("\n"))


def read_macros(preamble: str) -> dict[str, Macro]:
    """The \\newcommand and \\renewcommand of the preamble (comments left out)."""
    preamble = without_comments(preamble)
    macros = {}
    for m in re.finditer(r"\\(?:re)?newcommand\s*\{?\\([A-Za-z]+)\}?\s*(?:\[(\d)\])?\s*(?=\{)", preamble):
        line = preamble.count("\n", 0, m.start()) + 1
        body, _ = braced(preamble, m.end(), line)
        macros[m.group(1)] = Macro(int(m.group(2) or 0), body)
    return macros


def read_source(path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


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
                    arg, j = macro_argument(text, j, line)
                    body = body.replace(f"#{k}", "{" + arg + "}")
                # a control word swallows the spaces after it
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


def macro_argument(text: str, j: int, line: int) -> tuple[str, int]:
    """The LaTeX of the argument starting at text[j] (a {group}, a command or a character)."""
    while j < len(text) and text[j] in " \n":
        j += 1
    if j < len(text) and text[j] == "{":
        return braced(text, j, line)
    if j < len(text) and text[j] == "\\":
        a = CONTROL.match(text, j)
        return a.group().rstrip(), a.end()
    if j >= len(text):
        raise TexError(line, "argument missing")
    return text[j], j + 1


def attributes(attrs: dict[str, str]) -> str:
    return "".join(f' {k}="{escape(v)}"' for k, v in attrs.items())


class Converter:
    """Turns the LaTeX of one verse into TEI markup (an XML string)."""

    wrappers = WRAPPERS

    def __init__(self, text: str, line: int):
        self.text, self.i, self.line = text, 0, line

    def error(self, message: str):
        raise TexError(self.line, message)

    def run(self) -> str:
        return self.parse(top=True)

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
                out.append(self.math(self.parse(math=True)))
            elif c == "\\":
                out.append(self.command(math))
            elif math and c in " \t\n":           # spaces do not count in math
                self.i += 1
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

    def skip_spaces(self):
        while self.text[self.i:self.i + 1] in (" ", "\t", "\n") and self.i < len(self.text):
            self.i += 1

    def argument(self) -> str:
        """The next argument: a {group}, a command or one character."""
        self.skip_spaces()
        if self.text[self.i:self.i + 1] == "{":
            self.i += 1
            return self.parse()
        if self.text[self.i:self.i + 1] == "\\":
            return self.command(False)
        if self.i >= len(self.text):
            self.error("argument missing")
        self.i += 1
        return escape(self.text[self.i - 1], quote=False)

    def optional_argument(self) -> str | None:
        """The [option] after a command, as LaTeX text."""
        if self.text[self.i:self.i + 1] != "[":
            return None
        end = self.text.find("]", self.i)
        if end < 0:
            self.error("unclosed '['")
        value, self.i = self.text[self.i + 1:end], end + 1
        return value

    def character(self, code: int) -> str:
        return escape(chr(code), quote=False)

    def math(self, xml: str) -> str:
        """What a $…$ group gives."""
        return xml

    def command(self, math: bool) -> str:
        m = CONTROL.match(self.text, self.i)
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
        special = self.special(name, m)
        if special is not None:
            return special
        if name in ACCENTS:                       # \c{c}, \d{o}, $\tilde{e}$
            return self.argument() + ACCENTS[name]
        if name in SYMBOLS:
            return escape(SYMBOLS[name], quote=False)
        if name == "char":
            n = CHAR.match(self.text, self.i)
            if not n:
                self.error("\\char without a character number")
            self.i = n.end()
            # the space that ends the number (TeX reads several spaces as one)
            while self.text[self.i:self.i + 1] == " ":
                self.i += 1
            return self.character(int(n.group(1), 16) if n.group(1) else
                                  int(n.group(2)) if n.group(2) else ord(n.group(3)))
        if name in self.wrappers:
            return self.wrap(name, self.argument(), m)
        self.error(f"unknown command \\{name}")

    def special(self, name: str, m: re.Match) -> str | None:
        """Commands of one kind of edition (None: not one of them)."""
        return None

    def wrap(self, name: str, content: str, m: re.Match) -> str:
        if self.wrappers[name] is None:
            return content
        element, attrs = self.wrappers[name]
        if name == "textbf" and not self.text[:m.start()].strip(" {") and \
                len(re.sub(r"<[^>]*>|&\w+;", "x", content)) == 1:
            attrs = {"rend": "initial"}   # the initial of a section
        if name == "footnote":
            content = content.strip()
        return f"<{element}{attributes(attrs)}>{content}</{element}>"


def tidy(xml: str) -> str:
    """NFC, the spaces around footnotes, runs of spaces made one."""
    xml = unicodedata.normalize("NFC", xml)
    # the space before a footnote goes after it: "plus <note/> bele" → "plus<note/> bele"
    xml = re.sub(r"\s+(<note>(?:(?!</note>).)*</note>)\s*", r"\1 ", xml)
    return re.sub(r"\s+", " ", xml).strip()


def verse_to_tei(tex: str, macros: dict[str, Macro], line: int) -> str:
    """One verse of an interpretative edition: the macros are simply expanded."""
    return tidy(Converter(expand(tex, macros, line), line).run())


# ---------------------------------------------------------- the TEI file

def replace_body(template: str, body_lines: list[str], source: str, script: str) -> str:
    """The TEI file with a new <body>; the rest of the file is kept."""
    body = "\n".join(f"    {x}" for x in body_lines)
    new = (f"<body>\n    <!-- Generated from {source} by {script}:"
           f" edit the .tex, not this file. -->\n{body}\n  </body>")
    result, n = re.subn(r"<body>.*?</body>", lambda _: new, template, count=1, flags=re.S)
    if n != 1:
        raise TexError(0, "the TEI file has no <body>")
    return result
