# Engineering Village (Compendex) corpus (filter 1, full run)

Source: Engineering Village CSV export of December 2026 (`Engineering_Village_Dec.csv`, 2,030 records, Compendex,
sha256 `7dbcdf8e5ba1d68ef4df5905b4c32e184411806482eb6b55dbb6f9454094a43a`). Converted, deduplicated against the
databases already screened (Scopus, ACM, IEEE Xplore), with:

```bash
python -m scripts.convert_ev_csv --input-csv Engineering_Village_Dec.csv --output-dir data/ev \
  --id-prefix EV --against data/scopus data/acm data/ieee
```

- `papers.csv`: pipeline input, 338 papers (`EV00001`...), title + abstract + keywords. The export has no
  author-keyword column, so keywords are Compendex "Uncontrolled terms".
- `metadata.csv`: accession number (`source_id`), DOI, year, document type (code suffix removed), language,
  source, publisher.
- `duplicates.csv`: 1,692 rows dropped: 1,192 same DOI as Scopus, 481 same title as Scopus, 13 same title as ACM,
  1 same DOI as ACM, 1 same DOI as IEEE, 4 same title and abstract within Engineering Village.
  - 274 of the title matches are proceedings volumes ("Conference proceeding", front matter listing the papers)
    matched to Scopus "Conference review" records; generic titles such as "CEUR Workshop Proceedings" match
    several volumes to one Scopus record. They are not research papers, so this does not lose any study.
  - About 100 are preprints (arXiv DOI 10.48550, SSRN, TechRxiv) whose published version is already in Scopus.
    Preprints are screened like any paper (decision 2026-12-11, option A); a preprint is dropped only when the
    same paper is already in an earlier database.
- `no_abstract.csv`: empty. The one record without an abstract was already a duplicate.
- Document types screened: 215 preprints, 74 dissertations, 21 conference articles, 16 journal articles,
  8 conference proceedings, 4 book chapters. Dissertations and book chapters are excluded by EC9 by document type
  after the vote ("Dissertation" added to the EC9 types for this export).
