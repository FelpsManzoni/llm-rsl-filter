import csv

from scripts.convert_springer_csv import convert_springer_csv
from scripts.fetch_springer_meta import text

COLS = ["Item Title", "Publication Title", "Item DOI", "Publication Year", "URL", "Content Type"]


def test_merges_exports_and_fills_abstracts(tmp_path):
    eng, ai = tmp_path / "eng.csv", tmp_path / "ai.csv"
    for path, rows in [(eng, [["SE for ML", "V", "10.1/A", "2024", "u1", "Article"]]),
                       (ai, [["SE for ML", "V", "10.1/a", "2024", "u1", "Article"],
                             ["ML &amp; tests", "V", "10.1/b", "2025", "u2", "Chapter"],
                             ["No abstract", "V", "10.1/c", "2025", "u3", "Article"]])]:
        with path.open("w", newline="", encoding="utf-8-sig") as handle:
            w = csv.writer(handle)
            w.writerow(COLS)
            w.writerows(rows)
    meta = tmp_path / "meta.csv"
    meta.write_text("doi,abstract,keywords\n10.1/a,Abs A,k1; k2\n10.1/b,Abs B,\n10.1/c,,\n")
    assert convert_springer_csv([eng, ai], meta, tmp_path / "sp", "SP") == (4, 1, 1, 2)
    with (tmp_path / "sp" / "papers.csv").open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert [(r["title"], r["abstract"], r["keywords"]) for r in rows] == [
        ("SE for ML", "Abs A", "k1; k2"), ("ML & tests", "Abs B", "")]


def test_abstract_text_from_nested_api_objects():
    assert text({"h1": "Abstract", "p": ["One.", "Two."]}) == "One. Two."
    assert text("Plain") == "Plain"
