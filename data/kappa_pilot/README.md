# Kappa pilot dataset (30 papers)

Manual screening pilot used to compare the human reviewer (Felipe Sonntag Manzoni, "Reviewer 3")
against the automated dual-LLM filter 1 run of this repo.

| File | Purpose |
| --- | --- |
| `papers.csv` | Pipeline input (`paper_id,title,abstract,keywords`). `paper_id` is the pilot `Study_ID` (S0071 ... S1707). |
| `human_reviewer_manzoni.csv` | Human labels: `decision` (Include/Exclude), `inclusion_codes`, `exclusion_codes` (`;`-separated, no trailing dot), `notes`. Joins to pipeline output on `paper_id`. |
| `pilot_metadata.csv` | Provenance per paper: Scopus EID, DOI, year, document type, language, source title. |

Provenance: titles/abstracts/keywords were taken from the Scopus export `export_Sep_18-2026.csv`
(matched by EID; all 30 EIDs matched exactly one row and abstracts are identical to the ones shown to the
human reviewer). Keywords are Scopus *Author Keywords*; S0189, S0323 and S1152 have none.

Human label distribution: 24 Exclude (EC1 x16, EC7 x7, and one with no code: S0395) and
6 Include (IC1 x3, IC2 x3).

## Known quirks
- **S0395**: human decision is `Exclude` but **no exclusion code** was recorded; the note says
  "book chapter but speaks directly about what I want". Probably deserves a re-check before computing kappa.
- The human reviewer's sheet also showed authors, year, document type, DOI and link. The pipeline only
  sees title, abstract and keywords.
- The human sheet allowed `Unclear`; no paper was labelled that way. The pipeline can output `manual review`.
  How to map that for kappa is **not decided yet**.
- The rules in the human sheet (`IN_EX_Criterias`) are the same IC1-IC4 / EC1-EC8 as `data/rules.json`
  (wording differs only slightly).
