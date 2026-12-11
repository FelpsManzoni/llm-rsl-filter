# ACM Digital Library corpus (filter 1, full run)

Source: ACM DL BibTeX export of December 2026 (`acm_export_dec.bib`, 439 entries, sha256
`a44a70ab9ddad38e6b37683b57195085be1e9a9420d17ce564f3b6e78da182a1`). ACM exports only BibTeX, so the raw file is converted with:

```bash
python -m scripts.convert_bibtex --input-bib acm_export_dec.bib --output-dir data/acm \
  --id-prefix AC --against data/scopus
```

LaTeX accents and HTML entities/tags in the export are turned into plain text.

- `papers.csv`: pipeline input, 89 papers (`AC00001`...), title + abstract + keywords.
- `metadata.csv`: BibTeX key (`source_id`), DOI, year, entry type, journal/proceedings, publisher.
- `duplicates.csv`: 331 entries dropped because Scopus already has them (318 same DOI, 13 same title with
  a year at most one apart), with the Scopus `paper_id` in `duplicate_of`. None were duplicated within ACM.
- `no_abstract.csv`: 19 papers excluded before screening because the export has no abstract for them
  (18 Elsevier journal articles indexed by ACM and one proceedings volume). They keep their `AC` ID and
  metadata so the count can be reported; they are not sent to the models.
- Entry types screened: 41 inproceedings, 28 article, 17 phdthesis, 1 mastersthesis, 1 book, 1 proceedings.
