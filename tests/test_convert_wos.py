import csv

from scripts.convert_wos_csv import convert_wos_csv
from scripts.finalize_full_run import finalize

COLS = ["Publication Type", "Article Title", "Abstract", "Author Keywords", "DOI", "Publication Year",
        "Document Type", "Source Title", "Publisher", "UT (Unique ID)"]


def _write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(COLS)
        w.writerows(rows)


def test_merges_files_sets_aside_non_publications_and_finalizes(tmp_path):
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    _write(a, [["J", "Paper", "Abs", "k", "https://doi.org/10.1/X", "2024", "Article", "S", "P", "WOS:1"],
               ["J", "Data", "Abs", "", "0", "2024", "Data set", "S", "P", "DRCI:1"]])
    _write(b, [["P", "Patent", "Abs", "", "", "2024", "", "S", "P", "DIID:1"],
               ["J", "Paper", "Abs", "k", "10.1/x", "2024", "Article", "S", "P", "WOS:2"],
               ["J", "", "Abs", "", "10.1/T", "2024", "Article", "S", "P", "RC:1"],
               ["J", "Thesis", "Abs", "", "", "2024", "Dissertation/Thesis", "S", "P", "PQDT:1"]])
    out = tmp_path / "wos"
    titles = tmp_path / "titles.csv"
    titles.write_text("doi,title\n10.1/t,Fetched title\n")
    assert convert_wos_csv([a, b], out, "WS", titles_csv=titles) == (6, 1, 0, 2, 3)
    with (out / "papers.csv").open(encoding="utf-8") as handle:
        assert [r["title"] for r in csv.DictReader(handle)] == ["Paper", "Fetched title", "Thesis"]
    with (out / "not_publication.csv").open(encoding="utf-8") as handle:
        assert [r["document_type"] for r in csv.DictReader(handle)] == ["Data set", "Patent"]

    run = tmp_path / "run"
    run.mkdir()
    (run / "results_final.csv").write_text(
        "paper_id,title,model_1_decision,model_2_decision,model_3_decision,final_decision\n"
        "WS00001,Paper,include,include,include,include\nWS00004,Fetched title,exclude,exclude,exclude,exclude\nWS00005,Thesis,include,include,include,include\n")
    reasons = {r["paper_id"]: r["final_reason"] for r in finalize(out, run)}
    assert reasons == {"WS00001": "model consensus", "WS00004": "model consensus", "WS00002": "not a publication (Data set, not screened)",
                       "WS00003": "not a publication (Patent, not screened)",
                       "WS00005": "EC9 by document type (Dissertation/Thesis)"}
