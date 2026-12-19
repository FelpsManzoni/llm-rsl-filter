"""Convert Springer Link CSV exports into the pipeline CSV, with abstracts and keywords from the Meta API.

The export has no abstract, so --meta-csv (doi,abstract,keywords from scripts/fetch_springer_meta.py) fills them.
Several exports (both title searches, split by year to stay under Springer's 1,000-row export limit) are read in
order; a DOI already read is a duplicate inside Springer.
Run as: python -m scripts.convert_springer_csv --input-csv eng.csv ai-26.csv ... --meta-csv springer_meta.csv \
            --output-dir data/springer --id-prefix SP --against data/scopus data/acm data/ieee data/ev data/wos
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from scripts.convert_bibtex import clean
from scripts.corpus import DUPLICATE_COLUMNS, NO_ABSTRACT_COLUMNS, PAPER_COLUMNS, build_corpus, write_csv

csv.field_size_limit(sys.maxsize)
METADATA_COLUMNS = ["doi", "year", "document_type", "source_title", "export_file"]


def convert_springer_csv(input_csvs: list[Path], meta_csv: Path, output_dir: Path, id_prefix: str,
                         against: list[Path] | None = None) -> tuple[int, int, int, int]:
    with meta_csv.open(encoding="utf-8", newline="") as handle:
        meta = {r["doi"].lower(): r for r in csv.DictReader(handle)}
    records = []
    for path in input_csvs:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            for r in csv.DictReader(handle):
                doi = r["Item DOI"].strip().lower()
                found = meta.get(doi, {})
                records.append({
                    "title": clean(r["Item Title"]), "abstract": clean(found.get("abstract", "")),
                    "keywords": clean(found.get("keywords", "")), "source_id": r["URL"].strip(), "doi": doi,
                    "year": r["Publication Year"].strip(), "document_type": r["Content Type"].strip(),
                    "source_title": r["Publication Title"].strip(), "export_file": path.name})
    papers, metadata, duplicates, no_abstract = build_corpus(records, id_prefix, against=against)
    write_csv(output_dir / "papers.csv", PAPER_COLUMNS, papers)
    write_csv(output_dir / "metadata.csv", ["paper_id", "source_id", *METADATA_COLUMNS], metadata)
    write_csv(output_dir / "duplicates.csv", DUPLICATE_COLUMNS, duplicates)
    write_csv(output_dir / "no_abstract.csv", NO_ABSTRACT_COLUMNS, no_abstract)
    return len(records), len(duplicates), len(no_abstract), len(papers)


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Springer Link CSV exports into pipeline-ready CSV files.")
    parser.add_argument("--input-csv", required=True, nargs="+")
    parser.add_argument("--meta-csv", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--id-prefix", required=True)
    parser.add_argument("--against", nargs="*", default=[])
    args = parser.parse_args()
    read, dups, no_abs, written = convert_springer_csv([Path(p) for p in args.input_csv], Path(args.meta_csv),
                                                       Path(args.output_dir), args.id_prefix,
                                                       [Path(p) for p in args.against])
    print(f"Springer conversion completed.\n- Rows read: {read}\n- Duplicates dropped: {dups}\n"
          f"- Excluded, no abstract: {no_abs}\n- Papers to screen: {written}")


if __name__ == "__main__":
    main()
