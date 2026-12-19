# IEEE Xplore corpus (filter 1, full run)

Source: IEEE Xplore CSV export of December 2026 (`IEEE_Export_dec.csv`, 533 rows, sha256
`a6ff1496d87f07e53225f778f1bde7dcc886aacc43ae8d328593cd4d61fb1547`). Converted, deduplicated against the
databases already screened (Scopus, then ACM), with:

```bash
python -m scripts.convert_ieee_csv --input-csv IEEE_Export_dec.csv --output-dir data/ieee \
  --id-prefix IE --against data/scopus data/acm
```

- `papers.csv`: pipeline input, 36 papers (`IE00001`...), title + abstract + author keywords.
- `metadata.csv`: PDF link (`source_id`), DOI, year, document identifier (IEEE Conferences/Journals...),
  publication title, publisher.
- `duplicates.csv`: 497 rows dropped: 469 same DOI as Scopus, 27 same title as Scopus, 1 same title as ACM.
  None were duplicated within IEEE.
- `no_abstract.csv`: empty, every IEEE row has an abstract.
- Document types screened: 35 IEEE Conferences, 1 Additional Conference Content. No books or theses, so EC9 by
  document type removes nothing here.
