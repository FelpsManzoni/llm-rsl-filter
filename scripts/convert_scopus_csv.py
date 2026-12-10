from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

# Scopus exports carry very long fields (References, Funding Texts).
csv.field_size_limit(sys.maxsize)


REQUIRED_COLUMNS = ["Title", "Abstract", "Author Keywords"]
OUTPUT_COLUMNS = ["paper_id", "title", "abstract", "keywords"]
METADATA_COLUMNS = {
    "eid": "EID",
    "doi": "DOI",
    "year": "Year",
    "document_type": "Document Type",
    "language": "Language of Original Document",
    "source_title": "Source title",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert Scopus CSV into pipeline-ready CSV format."
    )
    parser.add_argument("--input-csv", required=True, help="Path to Scopus CSV file.")
    parser.add_argument(
        "--output-csv",
        required=True,
        help="Path to output CSV file (paper_id,title,abstract,keywords).",
    )
    parser.add_argument(
        "--id-prefix",
        default="P",
        help="Prefix used for generated paper IDs. Default: P",
    )
    parser.add_argument(
        "--id-width",
        type=int,
        default=5,
        help="Zero-padding width for generated IDs. Default: 5",
    )
    parser.add_argument(
        "--start-id",
        type=int,
        default=1,
        help="Starting integer for generated IDs. Default: 1",
    )
    parser.add_argument(
        "--metadata-csv",
        help="Optional output with paper_id plus EID, DOI, year, document type, language and source.",
    )
    parser.add_argument(
        "--duplicates-csv",
        help=(
            "Drop exact duplicates (same DOI, or same title and abstract) and list them here "
            "with the paper_id they duplicate. Without it every row is kept."
        ),
    )
    return parser.parse_args()


def _normalize(value: str | None) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _key(value: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (value or "").lower())


def _validate_columns(fieldnames: list[str] | None) -> None:
    if not fieldnames:
        raise ValueError("Input CSV does not have a header row.")

    missing = [column for column in REQUIRED_COLUMNS if column not in fieldnames]
    if missing:
        raise ValueError(
            "Missing required Scopus columns: " + ", ".join(missing)
        )


def convert_scopus_csv(
    input_csv: Path,
    output_csv: Path,
    id_prefix: str,
    id_width: int,
    start_id: int,
    metadata_csv: Path | None = None,
    duplicates_csv: Path | None = None,
) -> tuple[int, int]:
    if not input_csv.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")

    output_csv.parent.mkdir(parents=True, exist_ok=True)

    with input_csv.open("r", newline="", encoding="utf-8-sig") as infile:
        reader = csv.DictReader(infile)
        _validate_columns(reader.fieldnames)
        rows = list(reader)

    papers: list[dict[str, str]] = []
    metadata: list[dict[str, str]] = []
    duplicates: list[dict[str, str]] = []
    seen: dict[str, str] = {}

    for row in rows:
        title = _normalize(row.get("Title"))
        abstract = _normalize(row.get("Abstract"))
        keys = [f"title+abstract:{_key(title)}|{_key(abstract)}"]
        if _normalize(row.get("DOI")):
            keys.append(f"doi:{_normalize(row.get('DOI')).lower()}")
        if duplicates_csv is not None:
            match = next((k for k in keys if k in seen), None)
            if match is not None:
                duplicates.append(
                    {
                        "duplicate_of": seen[match],
                        "matched_on": match.split(":", 1)[0],
                        "eid": _normalize(row.get("EID")),
                        "doi": _normalize(row.get("DOI")),
                        "year": _normalize(row.get("Year")),
                        "title": title,
                    }
                )
                continue

        paper_id = f"{id_prefix}{start_id + len(papers):0{id_width}d}"
        for k in keys:
            seen[k] = paper_id
        papers.append(
            {
                "paper_id": paper_id,
                "title": title,
                "abstract": abstract,
                "keywords": _normalize(row.get("Author Keywords")),
            }
        )
        metadata.append(
            {"paper_id": paper_id}
            | {out: _normalize(row.get(col)) for out, col in METADATA_COLUMNS.items()}
        )

    _write(output_csv, OUTPUT_COLUMNS, papers)
    if metadata_csv is not None:
        _write(metadata_csv, ["paper_id", *METADATA_COLUMNS], metadata)
    if duplicates_csv is not None:
        _write(
            duplicates_csv,
            ["duplicate_of", "matched_on", "eid", "doi", "year", "title"],
            duplicates,
        )

    return len(rows), len(papers)


def _write(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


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
    )

    print("Scopus conversion completed.")
    print(f"- Rows read: {rows_read}")
    print(f"- Rows written: {rows_written}")
    if args.duplicates_csv:
        print(f"- Exact duplicates dropped: {rows_read - rows_written} (see {args.duplicates_csv})")
    print(f"- Output: {args.output_csv}")


if __name__ == "__main__":
    main()
