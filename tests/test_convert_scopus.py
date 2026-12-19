import csv

from scripts.convert_scopus_csv import convert_scopus_csv

HEADER = ["﻿Authors", "Title", "Abstract", "Author Keywords", "DOI", "EID", "Year", "Document Type"]


def _rows(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_drops_exact_duplicates_and_keeps_proceedings_with_different_abstracts(tmp_path):
    src = tmp_path / "scopus.csv"
    with src.open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(HEADER)
        w.writerow(["a", "Paper A", "Abs A " + "x" * 200_000, "k", "10.1/A", "e1", "2024", "Article"])
        w.writerow(["a", "Paper A (venue 2)", "other", "k", "10.1/a", "e2", "2024", "Article"])  # same DOI
        w.writerow(["a", "paper a", "Abs A " + "x" * 200_000, "k", "", "e3", "2024", "Article"])  # same title+abstract
        w.writerow(["a", "Proc X", "Volume 1 papers", "", "", "e4", "2025", "Conference review"])
        w.writerow(["a", "Proc X", "Volume 2 papers", "", "", "e5", "2025", "Conference review"])

    out, meta, dups = tmp_path / "p.csv", tmp_path / "m.csv", tmp_path / "d.csv"
    read, written = convert_scopus_csv(src, out, "SC", 5, 1, meta, dups)

    assert (read, written) == (5, 3)
    assert [r["paper_id"] for r in _rows(out)] == ["SC00001", "SC00002", "SC00003"]
    assert [(r["source_id"], r["document_type"]) for r in _rows(meta)][0] == ("e1", "Article")
    assert [(r["duplicate_of"], r["matched_on"], r["source_id"]) for r in _rows(dups)] == [
        ("SC00001", "doi", "e2"),
        ("SC00001", "title+abstract", "e3"),
    ]


def test_without_duplicates_csv_keeps_every_row(tmp_path):
    src = tmp_path / "scopus.csv"
    with src.open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(["Title", "Abstract", "Author Keywords"])
        w.writerow(["T", "A", "K"])
        w.writerow(["T", "A", "K"])
    assert convert_scopus_csv(src, tmp_path / "p.csv", "P", 5, 1) == (2, 2)
