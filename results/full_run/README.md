# Full run, filter 1 (one folder per database)

Final pipeline (`configs/full_run.env`): gpt-oss-120b, Gemma-4-31B, Qwen3.8-27B (thinking off), prompt `focus`
with the adopted scope clarification (variant B), no worked examples, 2-of-3 majority. Each run used one H200
GPU, with the input overridden to `data/<database>/papers.csv` (H200 script `~/run_full.sh`, `CORPUS=<database>`).

Each folder holds the raw run output (`results_model_N.csv`, `results_final.csv`, `prompt_variant.txt`) and
`final_screening.csv` from

```bash
python -m scripts.finalize_full_run --corpus data/<database> --run-dir results/full_run/<database> \
  --output results/full_run/<database>/final_screening.csv
```

The final decision is, in order: no abstract -> exclude (not screened); book, book chapter, PhD or master's
thesis -> exclude (EC9 by document type, decided 2026-12-10); otherwise the model consensus.

## ACM (2026-12-10, H200 GPU 5, about 20 minutes)

439 entries exported, 331 already in Scopus (318 same DOI, 13 same title), 19 without an abstract, 89 screened.
Prompt hash `fc41d7ee41dd`. No LLM errors, no invalid rule IDs.

| | Count |
|---|---|
| Not screened, no abstract | 19 |
| EC9 by document type (17 PhD theses, 1 master's thesis, 1 book) | 19 |
| Model consensus: include | 19 |
| Model consensus: exclude | 51 (most cited: EC1 29, EC7 18, EC6 4) |
| Model consensus: manual review | 0 |
| **Final: include / exclude** | **19 / 89** |

- The three models agree on 62 of the 70 papers decided by consensus; 8 are 2-to-1 votes.
- Per model on the 89 screened papers: gpt-oss-120b 31 include, Gemma-4-31B 30, Qwen3.8-27B 27.
- EC9 by document type overrode 10 papers the models would have included (all theses).

## IEEE Xplore (2026-12-10, H200 GPU 5, about 10 minutes)

533 rows exported, 497 already in Scopus or ACM (469 same DOI as Scopus, 27 same title as Scopus, 1 same title
as ACM), no rows without an abstract, 36 screened. Prompt hash `fc41d7ee41dd`. No LLM errors, no invalid rule IDs.

| | Count |
|---|---|
| Not screened, no abstract | 0 |
| EC9 by document type | 0 (no books or theses) |
| Model consensus: include | 4 |
| Model consensus: exclude | 32 (most cited: EC1 17, EC7 11, EC6 4) |
| Model consensus: manual review | 0 |
| **Final: include / exclude** | **4 / 32** |

- The three models agree on 34 of 36 papers (2-to-1 votes: IE00005, IE00030); the 4 includes are unanimous.
- Per model: gpt-oss-120b 5 include, Gemma-4-31B 5, Qwen3.8-27B 4.
