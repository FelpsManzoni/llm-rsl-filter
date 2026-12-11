import csv

from scripts.convert_bibtex import clean, convert_bibtex, parse_bibtex

BIB = r"""
@inproceedings{10.1/a,
author = {Louren{\c c}o, Carl and M{\"u}ller, Ann},
title = {Teaching {SE} for&nbsp;AI: {\"U}ber},
year = {2025},
doi = {10.1/A},
abstract = {Uses &lt;italic&gt;MLOps&lt;/italic&gt; {at} 9{\texttimes} scale.},
keywords = {SE4AI, MLOps},
booktitle = {Proc. X}
}

@article{10.1/b,
title = {Same DOI as Scopus},
year = {2024},
doi = {10.1/scopus},
abstract = {x}
}

@phdthesis{10.5555/c,
title = {A thesis already in Scopus},
year = 2023,
school = {Uni}
}
"""


def _rows(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def test_parse_and_clean():
    entries = parse_bibtex(BIB)
    assert [e["ENTRYTYPE"] for e in entries] == ["inproceedings", "article", "phdthesis"]
    assert entries[2]["year"] == "2023"
    assert clean(entries[0]["abstract"]) == "Uses MLOps at 9× scale."
    assert clean(entries[0]["author"]) == "Lourenço, Carl and Müller, Ann"
    assert clean(entries[0]["title"]) == "Teaching SE for AI: Über"


def test_drops_papers_already_in_an_earlier_database(tmp_path):
    scopus = tmp_path / "scopus"
    scopus.mkdir()
    (scopus / "papers.csv").write_text(
        "paper_id,title,abstract,keywords\nSC00001,X,a,k\nSC00002,A Thesis Already in Scopus!,b,k\n"
    )
    (scopus / "metadata.csv").write_text("paper_id,doi,year\nSC00001,10.1/Scopus,2024\nSC00002,,2024\n")
    bib = tmp_path / "acm.bib"
    bib.write_text(BIB, encoding="utf-8")

    assert convert_bibtex(bib, tmp_path / "acm", "AC", [scopus]) == (3, 2, 0, 1)
    assert _rows(tmp_path / "acm" / "papers.csv")[0]["paper_id"] == "AC00001"
    assert [(r["duplicate_of"], r["matched_on"]) for r in _rows(tmp_path / "acm" / "duplicates.csv")] == [
        ("SC00001", "doi (other database)"),
        ("SC00002", "title (other database)"),
    ]


def test_paper_without_abstract_keeps_its_id_but_is_not_screened(tmp_path):
    bib = tmp_path / "x.bib"
    bib.write_text("@article{a, title={One}, abstract={}}\n@article{b, title={Two}, abstract={Text}}\n"
                   "@article{c, title={Three}, abstract={[No abstract available]}}\n", encoding="utf-8")
    assert convert_bibtex(bib, tmp_path / "out", "AC") == (3, 0, 2, 1)
    assert [r["paper_id"] for r in _rows(tmp_path / "out" / "papers.csv")] == ["AC00002"]
    assert [r["paper_id"] for r in _rows(tmp_path / "out" / "no_abstract.csv")] == ["AC00001", "AC00003"]
    assert len(_rows(tmp_path / "out" / "metadata.csv")) == 3
