"""Convert Web of Science exports (All Databases, Excel saved as CSV) into the pipeline CSV.

WoS exports at most 1,000 records per file, so several files are read in order. Convert each .xls first:
  soffice --headless --convert-to 'csv:Text - txt - csv (StarCalc):44,34,76' --outdir <dir> <file>.xls
Run as: python -m scripts.convert_wos_csv --input-csv a.csv b.csv c.csv --output-dir data/wos --id-prefix WS \
            --against data/scopus data/acm data/ieee data/ev
Some records come without a title; --titles-csv (doi,title, looked up in Crossref) fills those by DOI.
Records that are not publications (data sets, software, grants, patents) are set aside before screening in
not_publication.csv (decision 2026-12-11).
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from scripts.convert_bibtex import clean
from scripts.corpus import DUPLICATE_COLUMNS, NO_ABSTRACT_COLUMNS, PAPER_COLUMNS, build_corpus, write_csv

csv.field_size_limit(sys.maxsize)
METADATA_COLUMNS = ["doi", "year", "document_type", "source_title", "publisher"]
NO_TITLE = "[No title available]"
NOT_PUBLICATION_TYPES = {"data set", "data study", "software", "awarded grant", "patent"}


def _record(r: dict[str, str], titles: dict[str, str]) -> dict[str, str]:
    doi = (r.get("DOI") or "").strip().lower().removeprefix("https://doi.org/")
    doi = "" if doi == "0" else doi
    dtype = (r.get("Document Type") or "").strip() or ("Patent" if r.get("Publication Type") == "P" else "")
    # The pipeline needs a title; a record still without one is screened on its abstract (decision 2026-12-11).
    return {"title": clean(r["Article Title"]) or clean(titles.get(doi, "")) or NO_TITLE, "abstract": clean(r["Abstract"]),
            "keywords": clean(r.get("Author Keywords") or ""), "source_id": (r.get("UT (Unique ID)") or "").strip(),
            "doi": doi, "year": (r.get("Publication Year") or "").strip(),
            "document_type": dtype, "source_title": (r.get("Source Title") or "").strip(),
            "publisher": (r.get("Publisher") or "").strip()}


def convert_wos_csv(input_csvs: list[Path], output_dir: Path, id_prefix: str,
                    against: list[Path] | None = None, titles_csv: Path | None = None) -> tuple[int, int, int, int, int]:
    titles = {}
    if titles_csv:
        with titles_csv.open(encoding="utf-8", newline="") as handle:
            titles = {r["doi"].lower(): r["title"] for r in csv.DictReader(handle)}
    rows = []
    for path in input_csvs:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            rows += list(csv.DictReader(handle))
    papers, metadata, duplicates, no_abstract = build_corpus([_record(r, titles) for r in rows], id_prefix, against=against)
    dtype = {m["paper_id"]: m["document_type"] for m in metadata}
    not_pub = [p for p in papers if dtype[p["paper_id"]].lower() in NOT_PUBLICATION_TYPES]
    papers = [p for p in papers if dtype[p["paper_id"]].lower() not in NOT_PUBLICATION_TYPES]
    meta = {m["paper_id"]: m for m in metadata}
    write_csv(output_dir / "papers.csv", PAPER_COLUMNS, papers)
    write_csv(output_dir / "metadata.csv", ["paper_id", "source_id", *METADATA_COLUMNS], metadata)
    write_csv(output_dir / "duplicates.csv", DUPLICATE_COLUMNS, duplicates)
    write_csv(output_dir / "no_abstract.csv", NO_ABSTRACT_COLUMNS, no_abstract)
    write_csv(output_dir / "not_publication.csv", NO_ABSTRACT_COLUMNS,
              [{c: meta[p["paper_id"]].get(c, p.get(c, "")) for c in NO_ABSTRACT_COLUMNS} for p in not_pub])
    return len(rows), len(duplicates), len(no_abstract), len(not_pub), len(papers)


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert Web of Science CSV exports into pipeline-ready CSV files.")
    parser.add_argument("--input-csv", required=True, nargs="+")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--id-prefix", required=True)
    parser.add_argument("--against", nargs="*", default=[])
    parser.add_argument("--titles-csv", help="doi,title lookup for records exported without a title")
    args = parser.parse_args()
    read, dups, no_abs, not_pub, written = convert_wos_csv(
        [Path(p) for p in args.input_csv], Path(args.output_dir), args.id_prefix, [Path(p) for p in args.against],
        Path(args.titles_csv) if args.titles_csv else None)
    print(f"Web of Science conversion completed.\n- Rows read: {read}\n- Duplicates dropped: {dups}\n"
          f"- Excluded, no abstract: {no_abs}\n- Excluded, not a publication: {not_pub}\n- Papers to screen: {written}")


if __name__ == "__main__":
    main()
