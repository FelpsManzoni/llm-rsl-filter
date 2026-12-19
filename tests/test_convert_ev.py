import csv

from scripts.convert_ev_csv import convert_ev_csv

COLS = ["Title", "Accession number", "Publication year", "DOI", "Document type", "Abstract", "Uncontrolled terms",
        "Language", "Source", "Publisher/Repository"]


def test_converts_and_drops_papers_of_earlier_databases(tmp_path):
    src = tmp_path / "ev.csv"
    with src.open("w", newline="", encoding="utf-8-sig") as handle:
        w = csv.writer(handle)
        w.writerow(COLS)
        w.writerow(["New", "1", "2024", "10.1/new", "Book chapter (CH)", "Abs", "k1 - k2", "English", "S", "P"])
        w.writerow(["Old", "2", "2024", "10.1/OLD", "Journal article (JA)", "Abs", "", "English", "S", "P"])
        w.writerow(["No abstract", "3", "2024", "", "Dissertation (DS)", "", "", "English", "S", "P"])
    earlier = tmp_path / "scopus"
    earlier.mkdir()
    (earlier / "papers.csv").write_text("paper_id,title,abstract,keywords\nSC00001,Old,a,k\n")
    (earlier / "metadata.csv").write_text("paper_id,doi,year\nSC00001,10.1/old,2024\n")

    assert convert_ev_csv(src, tmp_path / "ev", "EV", [earlier]) == (3, 1, 1, 1)
    with (tmp_path / "ev" / "papers.csv").open(encoding="utf-8") as handle:
        assert list(csv.DictReader(handle))[0]["keywords"] == "k1; k2"
    with (tmp_path / "ev" / "metadata.csv").open(encoding="utf-8") as handle:
        assert list(csv.DictReader(handle))[0]["document_type"] == "Book chapter"
