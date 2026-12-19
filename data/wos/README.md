# Web of Science corpus (filter 1, full run)

Source: three Web of Science Excel exports of December 2026 (WoS limits one export to 1,000 records), searched
in **All Databases**, not only the Core Collection. 2,282 records in total:

| File | Records | sha256 |
|---|---|---|
| `Web-of-Science_1_1000_Dec.xls` | 997 | `47e86e2e38cff553ca59bac929fe5ab65385e4444526a73f3ff4aca5708e1a00` |
| `Web-of-Science_1001_2000_Dec.xls` | 992 | `bf1c84939de8e1c205a29b5852909390f3562574b02984dfbed6fa9206c87787` |
| `Web-of-Science_2001_full_Dec.xls` | 293 | `871e6764b6f4987a3aa613fc9f09e278e1af5f693187af43e09569016be8f1b7` |

Each .xls was saved as UTF-8 CSV with LibreOffice, then converted and deduplicated against the databases already
screened:

```bash
soffice --headless --convert-to 'csv:Text - txt - csv (StarCalc):44,34,76' --outdir wos_csv Web-of-Science_*_Dec.xls
python -m scripts.convert_wos_csv --input-csv wos_csv/Web-of-Science_1_1000_Dec-savedrecs.csv \
  wos_csv/Web-of-Science_1001_2000_Dec-savedrecs.csv wos_csv/Web-of-Science_2001_full_Dec-savedrecs.csv \
  --output-dir data/wos --id-prefix WS --against data/scopus data/acm data/ieee data/ev \
  --titles-csv data/wos/crossref_titles.csv
```

- `crossref_titles.csv`: 345 records (IDs `RC:...`, mostly small regional journals) were exported without a title.
  The 344 with a DOI got their title from Crossref by DOI (all found, 2026-12-11, decided with the author). One
  record (WS00769, no DOI, French abstract) is screened on its abstract with the title "[No title available]"
  (the pipeline needs a title; the first launch stopped on it before screening anything).
- `papers.csv`: pipeline input, 552 papers (`WS00001`...), title + abstract + author keywords.
- `metadata.csv`: WoS unique ID (`source_id`), DOI (without the `https://doi.org/` prefix), year, document type,
  source title, publisher. Patents have no document type in the export and are labelled "Patent".
- `duplicates.csv`: 1,436 rows dropped: 894 same DOI and 211 same title as Scopus, 25 same DOI and 168 same title
  as Engineering Village, 10 same DOI and 19 same title as ACM, 3 same DOI and 2 same title as IEEE, and 104
  within Web of Science (100 same title and abstract, 4 same DOI).
- `no_abstract.csv`: 118 records without an abstract (100 dissertations, 10 articles, 8 others).
- `not_publication.csv`: 176 records that are not publications, set aside before screening (decision
  2026-12-11): 87 data sets, 54 awarded grants, 21 patents, 13 software, 1 data study.
- Document types screened: 457 articles, 43 preprints (screened like any paper), 17 research articles,
  13 proceedings papers, 11 reviews, 7 early-access articles, 2 editorials, 2 MEDLINE journal articles.
  Dissertations ("Dissertation/Thesis") are EC9 by document type; none are left to screen here.
