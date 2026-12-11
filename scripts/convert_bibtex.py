"""Convert a BibTeX export (e.g. ACM Digital Library) into the pipeline CSV.

Run as: python -m scripts.convert_bibtex --input-bib export.bib --output-dir data/acm --id-prefix AC \
            --against data/scopus
"""
from __future__ import annotations

import argparse
import html
import re
import unicodedata
from pathlib import Path

from scripts.corpus import DUPLICATE_COLUMNS, NO_ABSTRACT_COLUMNS, PAPER_COLUMNS, build_corpus, write_csv

METADATA_COLUMNS = ["source_id", "doi", "year", "document_type", "source_title", "publisher"]
_ACCENTS = {'"': "̈", "'": "́", "`": "̀", "^": "̂", "~": "̃", "=": "̄",
            ".": "̇", "c": "̧", "r": "̊", "v": "̌", "u": "̆", "H": "̋"}
_SYMBOLS = {r"\i": "ı", r"\ss": "ß", r"\texttimes": "×", r"\&": "&", r"\%": "%", r"\_": "_", r"\$": "$"}


def parse_bibtex(text: str) -> list[dict[str, str]]:
    """Entries as dicts with ENTRYTYPE, ID and lower-case field names. Values keep their raw text."""
    entries = []
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        entry = {"ENTRYTYPE": match.group(1).lower(), "ID": match.group(2)}
        pos = match.end()
        while True:
            field = re.compile(r"\s*(\w+)\s*=\s*").match(text, pos)
            if not field:
                break
            pos = field.end()
            if text[pos] == "{":
                depth, start = 0, pos
                while True:
                    depth += {"{": 1, "}": -1}.get(text[pos], 0)
                    pos += 1
                    if depth == 0:
                        break
                value = text[start + 1 : pos - 1]
            elif text[pos] == '"':
                end = text.index('"', pos + 1)
                value, pos = text[pos + 1 : end], end + 1
            else:
                bare = re.compile(r"[^,}\s]+").match(text, pos)
                value, pos = bare.group(), bare.end()
            entry[field.group(1).lower()] = value
            comma = re.compile(r"\s*,").match(text, pos)
            if not comma:
                break
            pos = comma.end()
        entries.append(entry)
    return entries


def clean(value: str) -> str:
    """LaTeX accents/symbols and HTML entities/tags to plain Unicode text."""
    value = re.sub(
        r"\{?\\([\"'`^~=.]|[cruvH](?=[\s{]))\s*\{?(\\i|[A-Za-z])\}?\}?",
        lambda m: ("ı" if m.group(2) == r"\i" else m.group(2)) + _ACCENTS[m.group(1)],
        value,
    )
    for latex, char in _SYMBOLS.items():
        value = re.sub(re.escape(latex) + r"(?![A-Za-z])", char, value)
    value = html.unescape(value.replace("{", "").replace("}", ""))
    value = re.sub(r"<[^>]+>", "", value)
    return unicodedata.normalize("NFC", re.sub(r"\s+", " ", value)).strip()


def convert_bibtex(
    input_bib: Path, output_dir: Path, id_prefix: str, against: list[Path] | None = None
) -> tuple[int, int]:
    entries = parse_bibtex(input_bib.read_text(encoding="utf-8"))
    records = [
        {
            "title": clean(e.get("title", "")),
            "abstract": clean(e.get("abstract", "")),
            "keywords": clean(e.get("keywords", "")),
            "source_id": e["ID"],
            "doi": clean(e.get("doi", "")),
            "year": clean(e.get("year", "")),
            "document_type": e["ENTRYTYPE"],
            "source_title": clean(e.get("booktitle") or e.get("journal") or e.get("school", "")),
            "publisher": clean(e.get("publisher", "")),
        }
        for e in entries
    ]
    papers, metadata, duplicates, no_abstract = build_corpus(records, id_prefix, against=against)
    write_csv(output_dir / "papers.csv", PAPER_COLUMNS, papers)
    write_csv(output_dir / "metadata.csv", ["paper_id", *METADATA_COLUMNS], metadata)
    write_csv(output_dir / "duplicates.csv", DUPLICATE_COLUMNS, duplicates)
    write_csv(output_dir / "no_abstract.csv", NO_ABSTRACT_COLUMNS, no_abstract)
    return len(entries), len(duplicates), len(no_abstract), len(papers)


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert a BibTeX export into pipeline-ready CSV files.")
    parser.add_argument("--input-bib", required=True)
    parser.add_argument("--output-dir", required=True, help="Writes papers.csv, metadata.csv, duplicates.csv.")
    parser.add_argument("--id-prefix", required=True, help="Paper ID prefix for this database, e.g. AC.")
    parser.add_argument("--against", nargs="*", default=[],
                        help="Corpus folders of databases already screened; their papers are dropped here.")
    args = parser.parse_args()
    read, dups, no_abs, written = convert_bibtex(Path(args.input_bib), Path(args.output_dir), args.id_prefix,
                                   [Path(p) for p in args.against])
    print(f"BibTeX conversion completed.\n- Entries read: {read}\n"
          f"- Duplicates dropped: {dups} (see {args.output_dir}/duplicates.csv)\n"
          f"- Excluded, no abstract: {no_abs} (see {args.output_dir}/no_abstract.csv)\n"
          f"- Papers to screen: {written}")


if __name__ == "__main__":
    main()
