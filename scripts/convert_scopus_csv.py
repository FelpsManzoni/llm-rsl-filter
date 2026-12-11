"""Convert a Scopus CSV export into the pipeline CSV (run as: python -m scripts.convert_scopus_csv ...)."""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from scripts.corpus import DUPLICATE_COLUMNS, NO_ABSTRACT_COLUMNS, PAPER_COLUMNS, build_corpus, write_csv

# Scopus exports carry very long fields (References, Funding Texts).
csv.field_size_limit(sys.maxsize)

REQUIRED_COLUMNS = ["Title", "Abstract", "Author Keywords"]
METADATA_COLUMNS = {
    "source_id": "EID",
    "doi": "DOI",
    "year": "Year",
    "document_type": "Document Type",
    "language": "Language of Original Document",
    "source_title": "Source title",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert Scopus CSV into pipeline-ready CSV format.")
    parser.add_argument("--input-csv", required=True, help="Path to Scopus CSV file.")
    parser.add_argument("--output-csv", required=True, help="Output CSV (paper_id,title,abstract,keywords).")
    parser.add_argument("--id-prefix", default="P", help="Prefix used for generated paper IDs. Default: P")
    parser.add_argument("--id-width", type=int, default=5, help="Zero-padding width for IDs. Default: 5")
    parser.add_argument("--start-id", type=int, default=1, help="Starting integer for IDs. Default: 1")
    parser.add_argument("--metadata-csv", help="Optional output: paper_id with EID, DOI, year, type, language, source.")
    parser.add_argument(
        "--duplicates-csv",
        help="Drop exact duplicates (same DOI, or same title and abstract) and list them here. "
        "Without it every row is kept.",
    )
    parser.add_argument(
        "--against", nargs="*", default=[],
        help="Corpus folders (papers.csv + metadata.csv) of databases already screened; "
        "papers found there are dropped as duplicates. Needs --duplicates-csv.",
    )
    return parser.parse_args()


def _normalize(value: str | None) -> str:
    return "" if value is None else str(value).strip()


def convert_scopus_csv(
    input_csv: Path,
    output_csv: Path,
    id_prefix: str,
    id_width: int,
    start_id: int,
    metadata_csv: Path | None = None,
    duplicates_csv: Path | None = None,
    against: list[Path] | None = None,
) -> tuple[int, int]:
    if not input_csv.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")
    with input_csv.open("r", newline="", encoding="utf-8-sig") as infile:
        reader = csv.DictReader(infile)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("Missing required Scopus columns: " + ", ".join(missing))
        rows = list(reader)

    records = [
        {
            "title": _normalize(row.get("Title")),
            "abstract": _normalize(row.get("Abstract")),
            "keywords": _normalize(row.get("Author Keywords")),
        }
        | {out: _normalize(row.get(col)) for out, col in METADATA_COLUMNS.items()}
        for row in rows
    ]
    papers, metadata, duplicates, no_abstract = build_corpus(
        records, id_prefix, id_width, start_id, drop_duplicates=duplicates_csv is not None, against=against
    )
    write_csv(output_csv, PAPER_COLUMNS, papers)
    if metadata_csv is not None:
        write_csv(metadata_csv, ["paper_id", *METADATA_COLUMNS], metadata)
    if duplicates_csv is not None:
        write_csv(duplicates_csv, DUPLICATE_COLUMNS, duplicates)
    write_csv(output_csv.with_name("no_abstract.csv"), NO_ABSTRACT_COLUMNS, no_abstract)
    return len(rows), len(papers)


def main() -> None:
    args = parse_args()
    rows_read, rows_written = convert_scopus_csv(
        input_csv=Path(args.input_csv),
        output_csv=Path(args.output_csv),
        id_prefix=args.id_prefix,
        id_width=args.id_width,
        start_id=args.start_id,
        metadata_csv=Path(args.metadata_csv) if args.metadata_csv else None,
        duplicates_csv=Path(args.duplicates_csv) if args.duplicates_csv else None,
        against=[Path(p) for p in args.against],
    )
    print("Scopus conversion completed.")
    print(f"- Rows read: {rows_read}")
    print(f"- Rows written: {rows_written}")
    if args.duplicates_csv:
        print(f"- Duplicates dropped: {sum(1 for _ in open(args.duplicates_csv)) - 1} (see {args.duplicates_csv})")
    print(f"- Excluded, no abstract: {sum(1 for _ in open(Path(args.output_csv).with_name('no_abstract.csv'))) - 1}")
    print(f"- Output: {args.output_csv}")


if __name__ == "__main__":
    main()
