import csv

from scripts.convert_ieee_csv import convert_ieee_csv

COLS = ["Document Title", "Abstract", "Author Keywords", "DOI", "Publication Year", "Document Identifier",
        "Publication Title", "Publisher", "PDF Link"]


def test_converts_and_drops_papers_of_earlier_databases(tmp_path):
    src = tmp_path / "ieee.csv"
    with src.open("w", newline="", encoding="utf-8-sig") as handle:
        w = csv.writer(handle)
        w.writerow(COLS)
        w.writerow(["New &amp; paper", "Abs", "k1;k2", "10.1/new", "2024", "IEEE Conferences", "C", "IEEE", "l1"])
        w.writerow(["Old", "Abs", "", "10.1/OLD", "2024", "IEEE Journals", "J", "IEEE", "l2"])
        w.writerow(["No abstract", "", "", "", "2024", "IEEE Journals", "J", "IEEE", "l3"])
    earlier = tmp_path / "scopus"
    earlier.mkdir()
    (earlier / "papers.csv").write_text("paper_id,title,abstract,keywords\nSC00001,Old,a,k\n")
    (earlier / "metadata.csv").write_text("paper_id,doi,year\nSC00001,10.1/old,2024\n")

    assert convert_ieee_csv(src, tmp_path / "ieee", "IE", [earlier]) == (3, 1, 1, 1)
    with (tmp_path / "ieee" / "papers.csv").open(encoding="utf-8") as handle:
        assert list(csv.DictReader(handle))[0]["title"] == "New & paper"
