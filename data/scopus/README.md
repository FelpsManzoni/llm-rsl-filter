# Scopus corpus (filter 1, full run)

Source: Scopus export of December 2026 (`Scopus_Export_Dec.csv`, 2,186 rows, sha256
`e60282c3a1676a56444a099df5beccb9991e5ad11e4dab42b94c6711ac2f9488`). The raw export (22 MB, with
references) is not committed.

Built with:

```bash
python -m scripts.convert_scopus_csv --input-csv Scopus_Export_Dec.csv \
  --output-csv data/scopus/papers.csv --metadata-csv data/scopus/metadata.csv \
  --duplicates-csv data/scopus/duplicates.csv --id-prefix SC
```

- `papers.csv`: pipeline input, 2,145 papers (`SC00001`...), title + abstract + author keywords only.
- `no_abstract.csv`: 1 paper excluded before screening because Scopus has no abstract for it (SC01203,
  an EMSE special-issue editorial, "[No abstract available]"). It keeps its ID and metadata. The Scopus
  run on the H200 had already started with it included, so its votes are dropped from the final results.
- `metadata.csv` (every ID, screened or not): `source_id` (Scopus EID), DOI, year, document type, language and source title for each `paper_id`.
- `duplicates.csv`: 40 rows dropped as exact duplicates (EC4) of an earlier row, with `duplicate_of`:
  37 with the same title and abstract (mostly repeated proceedings front-matter, "Conference review")
  and 3 with the same DOI. The first occurrence is kept: for DOI 10.1007/s10664-019-09769-8 that is the
  2022 book chapter (SC01056), and the 2020 journal article with the same abstract was dropped.
- Not removed: 14 groups with the same title but a different abstract (other venue or version, e.g.
  workshop and conference versions). Every one of them is screened; resolve them when deduplicating
  across databases.

Scopus is the first database, so it is deduplicated only within itself. Every later database is
converted with `--against data/scopus ...` so papers already here are dropped before that database is
screened (see `scripts/corpus.py`).
