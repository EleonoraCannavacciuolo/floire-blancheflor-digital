#!/usr/bin/env python3
"""Regenerate the HTML editions in docs/ from the TEI files in files_xml/.

Usage
    python build.py            rebuild every page in docs/
    python build.py --check    rebuild in a temporary folder and report any
                               page in docs/ that is out of date (exit code 1)

Requirements
    Python 3.9+ and Saxon:  pip install "saxonche~=13.1"
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEI = ROOT / "files_xml"
XSL = ROOT / "transformation_scripts"
DOCS = ROOT / "docs"

# manuscript sigla and the folder of docs/ their pages go to
MANUSCRIPTS = {"A": "xii", "B": "xii", "V": "xii", "D": "xiii"}

# (TEI file suffix, stylesheet, HTML file suffix, manuscripts it applies to)
TRANSFORMS = [
    ("diplomatic", "diplomatic-to-html.xsl", "diplomatic", "ABVD"),
    ("normalised", "normalised-to-html.xsl", "normalised", "ABVD"),
    # text-only fragments are loaded by the synoptic view (XIIe version only)
    ("normalised", "normalised-text-only-to-html.xsl", "text-only", "ABV"),
]


def jobs():
    """Yield (source TEI, stylesheet, output path relative to docs/)."""
    for tei_suffix, xsl, html_suffix, sigla in TRANSFORMS:
        for ms in sigla:
            src = TEI / f"{ms}_{tei_suffix}.xml"
            out = Path(MANUSCRIPTS[ms]) / f"{ms}_{html_suffix}.html"
            yield src, XSL / xsl, out


def build(target: Path) -> list[Path]:
    try:
        from saxonche import PySaxonProcessor
    except ImportError:
        sys.exit("Saxon is missing: run  pip install \"saxonche~=13.1\"")

    written = []
    with PySaxonProcessor(license=False) as proc:
        xslt = proc.new_xslt30_processor()
        compiled = {}
        for src, xsl, out in jobs():
            if xsl not in compiled:
                compiled[xsl] = xslt.compile_stylesheet(stylesheet_file=str(xsl))
            dest = target / out
            dest.parent.mkdir(parents=True, exist_ok=True)
            compiled[xsl].transform_to_file(source_file=str(src), output_file=str(dest))
            if not dest.exists():
                sys.exit(f"Transformation failed: {src.name} with {xsl.name}")
            written.append(out)
    return written


def same(a: Path, b: Path) -> bool:
    # ignore line-ending differences (Windows checkouts use CRLF)
    return a.exists() and b.exists() and \
        a.read_bytes().replace(b"\r\n", b"\n") == b.read_bytes().replace(b"\r\n", b"\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true",
                        help="do not write to docs/, only report out-of-date pages")
    args = parser.parse_args()

    if not args.check:
        for out in build(DOCS):
            print(f"built docs/{out.as_posix()}")
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        stale = [out for out in build(Path(tmp)) if not same(Path(tmp) / out, DOCS / out)]
    if stale:
        print("These pages in docs/ do not match the TEI sources; run  python build.py")
        for out in stale:
            print(f"  docs/{out.as_posix()}")
        return 1
    print("All generated pages in docs/ are up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
