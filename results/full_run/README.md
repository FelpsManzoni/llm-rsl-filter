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

## Scopus (2026-12-10, H200 GPU 1, about 5 h 45 min)

2,186 rows exported, 40 exact duplicates within Scopus, 1 without an abstract (SC01203, an editorial), 2,145
screened. Scopus is the first database, so nothing was dropped against other databases. Prompt hash
`fc41d7ee41dd`. No LLM errors, no invalid rule IDs. The run started before SC01203 was moved to
`no_abstract.csv`, so the models also voted on it (2,146 rows per model); its votes are ignored and its final
reason is "no abstract (not screened)".

| | Count |
|---|---|
| Not screened, no abstract | 1 |
| EC9 by document type (106 book chapters, 39 books) | 145 |
| Model consensus: include | 365 |
| Model consensus: exclude | 1,634 (papers where an excluding model cited: EC1 1,561, EC7 888, EC5 463, EC9 294, EC6 292, EC8 22) |
| Model consensus: manual review | 1 (SC01236: gpt-oss manual review, Gemma include, Qwen exclude) |
| **Final: include / exclude / manual review** | **365 / 1,780 / 1** |

- The three models agree on 1,775 of the 2,000 papers decided by consensus; 225 are split votes.
- Per model on the 2,145 screened papers: gpt-oss-120b 390 include (4 manual review), Gemma-4-31B 417,
  Qwen3.8-27B 311.
- EC9 by document type overrode 5 book or book-chapter papers the models would have included.
- Included by document type: 245 conference papers, 113 articles, 7 reviews.

## Engineering Village / Compendex (2026-12-11, H200 GPU 5, about 1 hour)

2,030 records exported, 1,692 duplicates (1,688 already in Scopus, ACM or IEEE; 4 within Engineering Village),
none without an abstract, 338 screened. Preprints are screened like any paper (decision 2026-12-11).
Prompt hash `fc41d7ee41dd`. No LLM errors, no invalid rule IDs.

| | Count |
|---|---|
| Not screened, no abstract | 0 |
| EC9 by document type (74 dissertations, 4 book chapters) | 78 |
| Model consensus: include | 72 |
| Model consensus: exclude | 187 (papers where an excluding model cited: EC1 169, EC7 118, EC5 45, EC6 44, EC9 9, EC8 1) |
| Model consensus: manual review | 1 (EV00275) |
| **Final: include / exclude / manual review** | **72 / 265 / 1** |

- The three models agree on 218 of the 260 papers decided by consensus; 42 are split votes.
- Per model on the 338 screened papers: gpt-oss-120b 97 include (1 manual review), Gemma-4-31B 94, Qwen3.8-27B 77.
- EC9 by document type overrode 12 dissertations or book chapters the models would have included.
- Included by document type: 65 preprints, 4 conference articles, 3 journal articles.

## Web of Science (2026-12-11, H200 GPU 5, about 1.5 hours)

2,282 records in three Excel exports (All Databases), 1,436 duplicates (1,332 already in an earlier database,
104 within Web of Science), 118 without an abstract, 176 not publications (data sets, grants, patents, software;
decision 2026-12-11), 552 screened. 344 titles came from Crossref (see `data/wos/README.md`). The first launch
stopped before screening because WS00769 had no title; it got a placeholder title and the run was restarted.
Prompt hash `fc41d7ee41dd`. No LLM errors, no invalid rule IDs.

| | Count |
|---|---|
| Not screened, no abstract | 118 |
| Not screened, not a publication (87 data sets, 54 grants, 21 patents, 13 software, 1 data study) | 176 |
| EC9 by document type | 0 (no theses or books left to screen) |
| Model consensus: include | 64 |
| Model consensus: exclude | 488 (papers where an excluding model cited: EC1 474, EC7 205, EC5 159, EC6 120, EC2 16, EC8 5, EC9 3) |
| Model consensus: manual review | 0 |
| **Final: include / exclude** | **64 / 782** |

- The three models agree on 490 of 552 papers; 62 are split votes.
- Per model: gpt-oss-120b 59 include, Gemma-4-31B 85, Qwen3.8-27B 52.
- Included by document type: 48 articles, 7 preprints, 4 proceedings papers, 2 research articles, 2 early-access
  articles, 1 review. 42 of the 64 are records whose title came from Crossref.
- WS00769 (no title, French abstract) was excluded (EC6).

## Springer Nature Link (2026-12-11, H200 GPUs 0, 1 and 6 in parallel, about 3.5 hours)

4,040 rows in five exports (two title searches, see `docs/springer_search_notes.md` and `data/springer/README.md`),
3,984 unique DOIs, 208 duplicates (48 within Springer, 160 already in an earlier database), 53 without an abstract,
3,779 screened. Abstracts and keywords come from the Springer Nature Meta API. To finish in one afternoon the
corpus was split into three parts (`data/springer_p1..p3` on the server: 1,260, 1,260 and 1,259 papers, the same
models, prompt and settings) run on three GPUs at once; the part results were concatenated here (each part checked
to hold exactly its papers, together exactly `data/springer/papers.csv`). Prompt hash `fc41d7ee41dd`. No LLM
errors, no invalid rule IDs.

| | Count |
|---|---|
| Not screened, no abstract | 53 |
| EC9 by document type (149 chapters, 1 reference work entry) | 150 (consensus was exclude for 149, include for SP00362) |
| Model consensus: include | 237 |
| Model consensus: exclude | 3,388 (papers where an excluding model cited: EC1 3,311, EC5 2,353, EC6 1,155, EC7 494, EC8 17, EC9 16, EC2 2) |
| Model consensus: manual review | 4 (SP01764, SP02156, SP02701, SP03237) |
| **Final: include / exclude / manual review** | **237 / 3,591 / 4** |

- The three models agree on 3,416 of the 3,629 papers that reached consensus; 213 are split votes.
- Per model (all 3,779 screened): gpt-oss-120b 246 include, 14 manual review; Gemma-4-31B 303 include;
  Qwen3.8-27B 208 include.
- The 4 manual-review papers are one include, one exclude and one manual review (gpt-oss-120b) each.
- Included by document type: 140 conference papers, 97 articles. Only 6.3% of the screened papers are included,
  against 11-21% in the other databases, as expected from a title search with a broad AI/ML block.
