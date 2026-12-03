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

Human label distribution: 24 Exclude (EC1 x16, EC7 x7, EC9 x1) and 6 Include (IC1 x3, IC2 x3).

## Protocol decisions (confirmed by the user and advisors)
- **Books and book chapters are not valid inputs**; they are only marked for reference. This is rule **EC9**
  in `data/rules.json`. S0395 (book chapter) was relabelled `Exclude / EC9` for that reason. The other three
  Book / Book chapter papers in the pilot (S0189, S0323, S1152) keep the codes the reviewer originally gave
  (EC7, EC1, EC1); the decision (Exclude) is the same either way.
- Human decisions were based only on title, abstract and keywords, the same fields the pipeline sees.
  (Note: the document type, which EC9 depends on, is NOT currently sent to the LLM - see `CLAUDE.md`.)
- **Mapping for kappa:** the human labels are Include/Exclude. When the AI outputs `manual review`
  (= "unclear"), it is counted as **Exclude** for the kappa calculation. So the AI label is binary:
  `include` -> Include; `exclude` or `manual review` -> Exclude. No agreement code exists yet.
- The rules in the human sheet (`IN_EX_Criterias`) are the same IC1-IC4 / EC1-EC8 as `data/rules.json`
  (wording differs only slightly); `data/rules.json` additionally has EC9.
