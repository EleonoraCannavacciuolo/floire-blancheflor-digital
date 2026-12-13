#!/usr/bin/env python3
"""Rewrite the TEI files (and the synoptic alignment) from the LaTeX editions in files_tex/.

Usage
    python tex2tei.py            rewrite every TEI file made from a .tex
    python tex2tei.py --check    only report whether they are what the .tex
                                 files give (exit code 1 if not)
    python tex2tei.py --report   also list the places where the columns of
                                 the synoptic .tex look shifted by a line or two
    python tex2tei.py files_tex/testo_roman.tex     only the TEI of that file

Then run  python build.py  to regenerate the HTML pages.

Which .tex gives which TEI file is set in SYNOPTIC, TEXTS and DIPLOMATIC
below. Only the <body> of a TEI file is rewritten (and, for a diplomatic
transcription, the list of abbreviations in the <back>): the <teiHeader> is
kept as it is.

How each kind of file is read: transformation_scripts/latex2tei/
    interpretative.py   EdSinottica.tex (three manuscripts side by side,
                        and the rows of the synoptic view) and testo_roman.tex
    diplomatic.py       the diplomatic transcriptions, page by page
Any LaTeX command they do not know stops the script with its line number,
so that nothing is lost silently.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "transformation_scripts"))

from latex2tei.diplomatic import (abbreviation_list, body_lines, facs_numbering,  # noqa: E402
                                  read_diplomatic)
from latex2tei.interpretative import alignment, read_synoptic, read_text, report  # noqa: E402
from latex2tei.latex import TexError, read_source, replace_body  # noqa: E402

TEX = ROOT / "files_tex"
TEI = ROOT / "files_xml"

# a paracol .tex with one column per manuscript → X_normalised.xml for each,
# and the rows of the synoptic view
SYNOPTIC = [
    {"tex": TEX / "EdSinottica.tex",
     "tei": TEI / "{sigil}_normalised.xml",
     "alignment": ROOT / "docs" / "alignment.json"},
]

# a .tex holding one text → its interpretative TEI
TEXTS = [
    {"tex": TEX / "testo_roman.tex", "tei": TEI / "D_normalised.xml"},
]

# a diplomatic transcription → its TEI. facs: (first folio, number of its
# image, how the image is written in @facs); the images follow one per page.
DIPLOMATIC = [
    {"tex": TEX / "375_trascrizione_diplomatica.tex", "tei": TEI / "A_diplomatic.xml",
     "facs": ("247v", 506, "f{}.item")},
    {"tex": TEX / "1447_trascrizione_diplomatica.tex", "tei": TEI / "B_diplomatic.xml",
     "facs": ("1r", 11, "f{}.item")},
    {"tex": TEX / "1971_trascrizione_diplomatica.tex", "tei": TEI / "V_diplomatic.xml",
     "facs": ("85r", 175, "{:04d}")},
    {"tex": TEX / "19152_TrascrizioneDiplomatica.tex", "tei": TEI / "D_diplomatic.xml",
     "facs": ("193r", 393, "f{}.item")},
]

SCRIPT = "tex2tei.py"


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def template(path: Path) -> str:
    if not path.exists():
        raise TexError(0, f"{rel(path)} is missing: the TEI file must exist (its <teiHeader> is kept)")
    return read_source(path)


def synoptic(source, warnings, show_report):
    sigla_by_col, segments = read_synoptic(source["tex"], warnings)
    sigla = sorted(sigla_by_col.values())
    rows = {s: [r for seg in segments for r in seg.rows[s] if r.tei is not None] for s in sigla}
    aligned = alignment(segments, sigla)
    outputs = {}
    for s in sigla:
        path = Path(str(source["tei"]).format(sigil=s))
        outputs[path] = replace_body(template(path), [f"<l>{r.tei}</l>" for r in rows[s]],
                                     rel(source["tex"]), SCRIPT)
    outputs[source["alignment"]] = json.dumps(aligned, indent=2, ensure_ascii=False)
    summary = ", ".join(f"{s} {len(rows[s])} verses" for s in sigla) + f"; {len(aligned)} synoptic rows"
    notes = report(sigla, rows, aligned) if show_report else []
    return outputs, summary, notes


def text(source, warnings, show_report):
    rows = read_text(source["tex"], warnings)
    path = source["tei"]
    xml = replace_body(template(path), [f"<l>{r.tei}</l>" for r in rows], rel(source["tex"]), SCRIPT)
    return {path: xml}, f"{len(rows)} verses", []


def diplomatic(source, warnings, show_report):
    pages, glyphs = read_diplomatic(source["tex"], warnings)
    lines = body_lines(pages, facs_numbering(*source["facs"]))
    path = source["tei"]
    xml = replace_body(template(path), lines, rel(source["tex"]), SCRIPT)
    xml = abbreviation_list(xml, glyphs)
    folios = len({p.folio for p in pages})
    verses = sum(1 for x in lines if x.startswith("<l>"))
    return {path: xml}, f"{folios} folios, {verses} lines", []


JOBS = [(s, synoptic) for s in SYNOPTIC] + [(s, text) for s in TEXTS] + \
       [(s, diplomatic) for s in DIPLOMATIC]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="write nothing, report stale files")
    parser.add_argument("--report", action="store_true", help="list rows that look shifted")
    parser.add_argument("tex", nargs="*", type=Path, help="only these .tex files")
    args = parser.parse_args()

    wanted = {p.resolve() for p in args.tex}
    unknown = wanted - {s["tex"].resolve() for s, _ in JOBS}
    if unknown:
        print("Not a source of tex2tei.py: " + ", ".join(str(p) for p in unknown))
        return 2

    stale, failed = [], False
    for source, convert in JOBS:
        if wanted and source["tex"].resolve() not in wanted:
            continue
        name = rel(source["tex"])
        warnings: list[str] = []
        try:
            outputs, summary, notes = convert(source, warnings, args.report)
        except TexError as e:
            print(f"{name}, {e}")
            failed = True
            continue
        for w in warnings:
            print(f"{name}, {w}")
        print(f"{name}: {summary}")
        for note in notes:
            print(f"  {note}")
        for path, content in outputs.items():
            old = read_source(path) if path.exists() else None
            if old == content:
                continue
            if args.check:
                stale.append(path)
            else:
                path.write_text(content, encoding="utf-8", newline="\n")
                print(f"wrote {rel(path)}")
    if failed:
        return 1
    if stale:
        print("These files do not match the LaTeX sources; run  python tex2tei.py")
        for path in stale:
            print(f"  {rel(path)}")
        return 1
    if args.check:
        print("The TEI files are up to date with the LaTeX sources.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
