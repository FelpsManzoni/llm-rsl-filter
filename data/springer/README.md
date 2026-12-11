# Springer Nature Link corpus (filter 1, full run)

Search strategy, caveats and references: `docs/springer_search_notes.md`. Two title searches (2016-2026), exported
in files under Springer's 1,000-row export limit (2026-12-11):

| Export file | Search | Rows | sha256 |
|---|---|---|---|
| `Springer_Export_Dec_EngTitle.csv` | software engineering block in Title | 875 | `25d14f185617a1b23110a8ee2c42c6929ff910ee87411a613e144011f6abd9cf` |
| `Springer_Export_Dec_AITitle-26.csv` | AI/ML block in Title, 2026 | 718 | `44bb764ef99023e25239f39fda11c82136196bbb948760277570eca1460347d6` |
| `Springer_Export_Dec_AITitle-25.csv` | AI/ML block in Title, 2025 | 640 | `eb2b70b3394481ef45ede2e1f631af91aedefaa97c18f19bc2020c5c05dc2ac6` |
| `Springer_Export_Dec_AITitle-23-24.csv` | AI/ML block in Title, 2023-2024 | 848 | `3af0a14f46307711a2a544ff26178f9c1c8efdec8be8fbcfef5b5ce407b873b3` |
| `Springer_Export_Dec_AITitle-16-22.csv` | AI/ML block in Title, 2016-2022 | 959 | `b216514b806ea781b3b6f4f6b168b00b4c6a5b14d94d677ececf189a31173b6a` |

The export has no abstract or keywords. They were fetched from the Springer Nature Meta API by DOI (the key is kept
outside the repository) into `springer_meta.csv`: 3,984 DOIs, 3,964 found, 3,922 with an abstract, 3,617 with
keywords.

```bash
python -m scripts.fetch_springer_meta --input-csv <the five exports> --output-csv data/springer/springer_meta.csv
python -m scripts.convert_springer_csv --input-csv Springer_Export_Dec_EngTitle.csv Springer_Export_Dec_AITitle-26.csv \
  Springer_Export_Dec_AITitle-25.csv Springer_Export_Dec_AITitle-23-24.csv Springer_Export_Dec_AITitle-16-22.csv \
  --meta-csv data/springer/springer_meta.csv --output-dir data/springer --id-prefix SP \
  --against data/scopus data/acm data/ieee data/ev data/wos
```

- Overlap of the two searches (DOI): 56 records; 819 only in the software engineering search, 3,109 only in the
  AI/ML search; 3,984 unique Springer records. Every row has a DOI.
- `duplicates.csv`: 208 rows dropped: 48 inside Springer (38 the same record in both searches; 10 proceedings
  volumes with the same title and abstract but different DOIs), and 160 already in an earlier database
  (135 same DOI and 2 same title as Scopus, 11 same DOI as Web of Science, 6 same DOI as ACM, 4 same DOI and
  2 same title as Engineering Village). Some records in both searches were dropped as earlier-database duplicates,
  so the within-Springer count is below 56.
- `no_abstract.csv`: 53 records without an abstract in the Meta API (42 articles, 3 books, 3 collections,
  2 proceedings volumes, 2 conference papers, 1 reference work entry).
- `papers.csv`: 3,779 papers to screen (`SP00001`...): 1,971 articles, 1,658 conference papers, 149 chapters,
  1 reference work entry. Chapters, books, collections and reference work entries are EC9 by document type.
- Content types differ between the searches: the software engineering export includes chapters, books,
  collections, reference work entries and proceedings volumes; the AI/ML exports have only articles and
  conference papers.
