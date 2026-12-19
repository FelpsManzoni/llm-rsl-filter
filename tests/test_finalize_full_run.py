from scripts.finalize_full_run import finalize


def test_reasons_in_order(tmp_path):
    corpus, run = tmp_path / "c", tmp_path / "r"
    corpus.mkdir(), run.mkdir()
    (corpus / "papers.csv").write_text("paper_id,title,abstract,keywords\nA1,t1,a,k\nA2,t2,a,k\nA4,t4,a,k\n")
    (corpus / "no_abstract.csv").write_text("paper_id,source_id,doi,year,document_type,title\nA3,x,,2020,article,t3\nA4,x,,2020,article,t4\n")
    (corpus / "metadata.csv").write_text("paper_id,document_type\nA1,phdthesis\nA2,article\nA3,article\nA4,article\n")
    (run / "results_final.csv").write_text(
        "paper_id,title,model_1_decision,model_2_decision,model_3_decision,final_decision\n"
        "A1,t1,include,include,include,include\nA2,t2,include,exclude,include,include\n"
        "A4,t4,include,include,include,include\n")
    rows = {r["paper_id"]: (r["final_decision"], r["final_reason"]) for r in finalize(corpus, run)}
    assert rows == {
        "A1": ("exclude", "EC9 by document type (phdthesis)"),
        "A2": ("include", "model consensus"),
        "A3": ("exclude", "no abstract (not screened)"),
        "A4": ("exclude", "no abstract (not screened)"),
    }
