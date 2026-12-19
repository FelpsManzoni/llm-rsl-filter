"""Convert an Engineering Village (Compendex) CSV export into the pipeline CSV.

Run as: python -m scripts.convert_ev_csv --input-csv export.csv --output-dir data/ev --id-prefix EV \
            --against data/scopus data/acm data/ieee
Keywords come from "Uncontrolled terms" (the export has no author-keyword column). The document type
loses its code suffix ("Book chapter (CH)" -> "Book chapter").
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

from scripts.convert_bibtex import clean
from scripts.corpus import DUPLICATE_COLUMNS, NO_ABSTRACT_COLUMNS, PAPER_COLUMNS, build_corpus, write_csv

csv.field_size_limit(sys.maxsize)
METADATA_COLUMNS = ["doi", "year", "document_type", "language", "source_title", "publisher"]


def convert_ev_csv(input_csv: Path, output_dir: Path, id_prefix: str,
                   against: list[Path] | None = None) -> tuple[int, int, int, int]:
    with input_csv.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    records = [{
        "title": clean(r["Title"]), "abstract": clean(r["Abstract"]),
        "keywords": "; ".join(t.strip() for t in clean(r.get("Uncontrolled terms") or "").split(" - ") if t.strip()),
        "source_id": (r.get("Accession number") or "").strip(),
        "doi": (r.get("DOI") or "").strip(), "year": (r.get("Publication year") or "").strip(),
        "document_type": re.sub(r"\s*\([A-Z]{2}\)$", "", (r.get("Document type") or "").strip()),
        "language": (r.get("Language") or "").strip(), "source_title": (r.get("Source") or "").strip(),
        "publisher": (r.get("Publisher/Repository") or "").strip(),
    } for r in rows]
    papers, metadata, duplicates, no_abstract = build_corpus(records, id_prefix, against=against)
    write_csv(output_dir / "papers.csv", PAPER_COLUMNS, papers)
    write_csv(output_dir / "metadata.csv", ["paper_id", "source_id", *METADATA_COLUMNS], metadata)
    write_csv(output_dir / "duplicates.csv", DUPLICATE_COLUMNS, duplicates)
    write_csv(output_dir / "no_abstract.csv", NO_ABSTRACT_COLUMNS, no_abstract)
    return len(rows), len(duplicates), len(no_abstract), len(papers)


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert an Engineering Village CSV export into pipeline-ready CSV files.")
    parser.add_argument("--input-csv", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--id-prefix", required=True)
    parser.add_argument("--against", nargs="*", default=[])
    args = parser.parse_args()
    read, dups, no_abs, written = convert_ev_csv(Path(args.input_csv), Path(args.output_dir), args.id_prefix,
                                                 [Path(p) for p in args.against])
    print(f"Engineering Village conversion completed.\n- Rows read: {read}\n- Duplicates dropped: {dups}\n"
          f"- Excluded, no abstract: {no_abs}\n- Papers to screen: {written}")


if __name__ == "__main__":
    main()
