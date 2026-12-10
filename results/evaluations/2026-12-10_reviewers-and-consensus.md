# Kappa pilot: three human reviewers and recall-oriented scoring (2026-12-10)

No new model runs. The 24 existing single-model runs (gpt-oss-120b, Gemma-4-31B, Qwen3.8-27B with thinking off;
prompts baseline / guidance / focus / both, each with and without worked examples) were scored again against
all three human reviewers of the kappa pilot, and combined into two-model pairs and a three-model majority.
Generated with `python3 scripts/score_pilot.py`; the full tables are below the summary.

## Why the metrics changed
Filter 1 follows "include when in doubt": a wrongly included paper costs one more full-text read at filter 2,
a wrongly excluded paper is lost. Kappa weighs both errors the same, so every configuration now also reports
**Include recall** (true Includes kept: the main metric), **Exclude recall** (true Excludes removed: the
workload reduction), papers **forwarded** to filter 2 and **manual review** count. Kappa stays for comparison.

## Reviewers
The 30 pilot papers were screened independently by three reviewers (Reviewer 1 and Reviewer 2, the supervisors, and Manzoni, Reviewer 3) to check that
the inclusion/exclusion criteria hold for the SLR questions.

| Pair | Kappa | Agreement |
|---|---|---|
| Manzoni vs Reviewer 2 | 0.79 | 28/30 |
| Manzoni vs Reviewer 1 | 0.71 | 27/30 |
| Reviewer 1 vs Reviewer 2 | 0.51 | 25/30 |

The reviewers' 2-of-3 majority is identical to Manzoni's labels on all 30 papers, so those labels are the
consensus reference. Nine papers have at least one Include vote: S0238, S1245, S1264, S1296 (3/3),
S0112, S0916 (2/3), S0678, S0800, S1206 (1/3 - genuinely borderline).

Protocol notes from the reviewer sheets:
- Reviewer 2 excluded S1230 and S1490 because they are surveys/literature reviews and suggested an exclusion
  rule for them. **Decision (Manzoni, 2026-12-10): surveys and reviews are not excluded for being reviews**;
  they are judged by topic like any other paper. No rule is added.
- Scope of testing/verification papers (decision 2026-12-10): in scope when they describe software
  engineering testing methods or processes for developing AI/ML models or systems with embedded AI/ML
  components; out of scope when the contribution is only an ML technique; include when in doubt.

## Results
- Models agree with the reviewer consensus at least as well as the reviewers agree with each other
  (0.71-0.89 for the best configurations vs 0.51-0.79 between humans).
- No configuration keeps all 6 consensus Includes: **S0112** (code-smell tool, 2/3 human Includes) is
  excluded by every run as AI-for-SE (EC7) or not SE4AI.
- Against "any reviewer included it" (9 papers), gpt-oss focus, Gemma focus and the three-model majority on
  focus forward 7 papers, all of which a reviewer included: no Exclude errors.
- S1230 and S1490 were excluded by all three reviewers; the runs that include them (worked examples, Gemma
  and Qwen on `both`) are wrong there.
- The three-model majority never beats the best single model on this pilot, and is never worse than the
  median one; it is the more robust choice for the unseen corpus.
- A third model as arbiter could not be evaluated: gpt-oss and Gemma disagree on 0-1 pilot papers per prompt.

## Decision (2026-12-10)
Full run: **three models (gpt-oss-120b, Gemma-4-31B, Qwen3.8-27B thinking off), 2-of-3 majority, prompt
`focus`, no worked examples**, with the scope clarification added to the focus block.

## Experiment 6: confirmation runs of the final pipeline (2026-12-10)
The final pipeline was run as code (one container, three model rounds, majority merge) on the pilot, twice:

| Focus-block scope clarification | Include recall | Exclude recall | Kappa | Forwarded | vs any reviewer |
|---|---|---|---|---|---|
| Before clarification (Experiment 5, offline majority) | 5/6 | 22/24 | 0.71 | 7 | 7/9, 21/21 |
| A: testing/verification of AI is SE-for-AI when presented as an SE method; "if unsure, SE-for-AI"; surveys not excluded for being reviews (`46c11bd`) | 5/6 | 21/24 | 0.63 | 8 | 6/9, 19/21 |
| B (adopted): same, without the "if unsure" tie-break, and EC6 still applies to surveys without empirical validation (`5c92e05`) | 5/6 | 23/24 | 0.79 | 6 | 6/9, 21/21 |

- A: all three models included S1230 and S1490 (all three reviewers excluded them), citing the new sentences.
- B: all three models classify S1230 and S1490 as SE-for-AI but exclude them with EC6, as Reviewer 1 did.
  Every paper B forwards was included by at least one reviewer. Missed: S0112 (2/3 human Includes), S0800 and
  S1206 (1/3 each; Gemma alone includes S1206 and is outvoted).
- 30/30 rows per model, no LLM errors, no invalid IDs; the three rounds took about 9-10 minutes on one H200 GPU.
- Open question for the protocol: whether EC6 should exclude surveys and position papers without empirical
  validation (B does this; it matches the pilot labels).

## Full tables
### Reviewers

- Manzoni vs Reviewer1: kappa 0.706, agreement 27/30
- Manzoni vs Reviewer2: kappa 0.792, agreement 28/30
- Reviewer1 vs Reviewer2: kappa 0.510, agreement 25/30

Includes per reviewer: {'Manzoni': 6, 'Reviewer1': 7, 'Reviewer2': 6}

Papers with any Include vote:
- S0112: Manzoni=Include, Reviewer1=Exclude, Reviewer2=Include
- S0238: Manzoni=Include, Reviewer1=Include, Reviewer2=Include
- S0678: Manzoni=Exclude, Reviewer1=Include, Reviewer2=Exclude
- S0800: Manzoni=Exclude, Reviewer1=Exclude, Reviewer2=Include
- S0916: Manzoni=Include, Reviewer1=Include, Reviewer2=Exclude
- S1206: Manzoni=Exclude, Reviewer1=Include, Reviewer2=Exclude
- S1245: Manzoni=Include, Reviewer1=Include, Reviewer2=Include
- S1264: Manzoni=Include, Reviewer1=Include, Reviewer2=Include
- S1296: Manzoni=Include, Reviewer1=Include, Reviewer2=Include

### Reference: Manzoni (6 Include)

| config | Include recall | Exclude recall | kappa | forwarded | manual | missed |
|---|---|---|---|---|---|---|
| gemma-4-31b:baseline-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| gemma-4-31b:focus-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:baseline-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:baseline-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:focus-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:focus-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| gpt-oss-120b:both | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| qwen3.8-27b:focus | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:baseline | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:both | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:both | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:focus | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:focus | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| gemma-4-31b:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:baseline | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:guidance-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gpt-oss-120b:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:baseline | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:focus-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:baseline | 5/6 | 22/24 | 0.71 | 7 | 1 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:baseline-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:baseline-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:focus-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:focus-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:guidance-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:guidance-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| gpt-oss-120b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| gpt-oss-120b:focus-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| qwen3.8-27b:baseline-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| qwen3.8-27b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| qwen3.8-27b:guidance-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| MAJ3:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:guidance-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| MAJ3:guidance-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| gpt-oss-120b:baseline-examples | 5/6 | 20/24 | 0.56 | 9 | 0 | S0112 |
| gpt-oss-120b:guidance-examples | 5/6 | 20/24 | 0.56 | 9 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:baseline | 4/6 | 24/24 | 0.76 | 4 | 1 | S0112,S0916 |
| gpt-oss-120b:guidance | 4/6 | 23/24 | 0.67 | 5 | 2 | S0112,S0916 |
| PAIR gpt-oss-120b+qwen3.8-27b:baseline | 4/6 | 23/24 | 0.67 | 5 | 0 | S0112,S0916 |
| PAIR gemma-4-31b+gpt-oss-120b:guidance | 4/6 | 23/24 | 0.67 | 5 | 0 | S0112,S0916 |
| PAIR gpt-oss-120b+qwen3.8-27b:guidance | 4/6 | 23/24 | 0.67 | 5 | 0 | S0112,S0916 |
| gpt-oss-120b:baseline | 4/6 | 22/24 | 0.58 | 6 | 1 | S0112,S0916 |

### Reference: Majority (6 Include)

| config | Include recall | Exclude recall | kappa | forwarded | manual | missed |
|---|---|---|---|---|---|---|
| gemma-4-31b:baseline-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| gemma-4-31b:focus-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:baseline-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:baseline-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:focus-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:focus-examples | 5/6 | 24/24 | 0.89 | 5 | 0 | S0112 |
| gpt-oss-120b:both | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| qwen3.8-27b:focus | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:baseline | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:both | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:both | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:focus | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:focus | 5/6 | 23/24 | 0.79 | 6 | 0 | S0112 |
| gemma-4-31b:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:baseline | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:guidance-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gpt-oss-120b:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:baseline | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:focus-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| qwen3.8-27b:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:baseline | 5/6 | 22/24 | 0.71 | 7 | 1 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:baseline-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:baseline-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:both | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:focus | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:focus-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:focus-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| MAJ3:guidance | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:guidance-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:guidance-examples | 5/6 | 22/24 | 0.71 | 7 | 0 | S0112 |
| gemma-4-31b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| gpt-oss-120b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| gpt-oss-120b:focus-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| qwen3.8-27b:baseline-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| qwen3.8-27b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| qwen3.8-27b:guidance-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gemma-4-31b+qwen3.8-27b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| MAJ3:both-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| PAIR gpt-oss-120b+qwen3.8-27b:guidance-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| MAJ3:guidance-examples | 5/6 | 21/24 | 0.63 | 8 | 0 | S0112 |
| gpt-oss-120b:baseline-examples | 5/6 | 20/24 | 0.56 | 9 | 0 | S0112 |
| gpt-oss-120b:guidance-examples | 5/6 | 20/24 | 0.56 | 9 | 0 | S0112 |
| PAIR gemma-4-31b+gpt-oss-120b:baseline | 4/6 | 24/24 | 0.76 | 4 | 1 | S0112,S0916 |
| gpt-oss-120b:guidance | 4/6 | 23/24 | 0.67 | 5 | 2 | S0112,S0916 |
| PAIR gpt-oss-120b+qwen3.8-27b:baseline | 4/6 | 23/24 | 0.67 | 5 | 0 | S0112,S0916 |
| PAIR gemma-4-31b+gpt-oss-120b:guidance | 4/6 | 23/24 | 0.67 | 5 | 0 | S0112,S0916 |
| PAIR gpt-oss-120b+qwen3.8-27b:guidance | 4/6 | 23/24 | 0.67 | 5 | 0 | S0112,S0916 |
| gpt-oss-120b:baseline | 4/6 | 22/24 | 0.58 | 6 | 1 | S0112,S0916 |

### Reference: AnyHuman (9 Include)

| config | Include recall | Exclude recall | kappa | forwarded | manual | missed |
|---|---|---|---|---|---|---|
| gemma-4-31b:baseline | 7/9 | 21/21 | 0.83 | 7 | 0 | S0112,S0800 |
| gemma-4-31b:focus | 7/9 | 21/21 | 0.83 | 7 | 0 | S0112,S0800 |
| gpt-oss-120b:focus | 7/9 | 21/21 | 0.83 | 7 | 0 | S0112,S0800 |
| PAIR gemma-4-31b+gpt-oss-120b:focus | 7/9 | 21/21 | 0.83 | 7 | 0 | S0112,S0800 |
| MAJ3:focus | 7/9 | 21/21 | 0.83 | 7 | 0 | S0112,S0800 |
| gpt-oss-120b:guidance-examples | 7/9 | 19/21 | 0.68 | 9 | 0 | S0112,S0800 |
| gpt-oss-120b:both | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:focus | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:baseline | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:both | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:both | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:focus | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:focus | 6/9 | 21/21 | 0.74 | 6 | 0 | S0112,S0800,S1206 |
| gemma-4-31b:both | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:both | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| gemma-4-31b:guidance | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| gemma-4-31b:guidance-examples | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:baseline | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:focus-examples | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:guidance | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| MAJ3:baseline | 6/9 | 20/21 | 0.66 | 7 | 1 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:both | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| MAJ3:both | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:focus-examples | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| MAJ3:focus-examples | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:guidance | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| MAJ3:guidance | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:guidance-examples | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:guidance-examples | 6/9 | 20/21 | 0.66 | 7 | 0 | S0112,S0800,S1206 |
| gemma-4-31b:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| gpt-oss-120b:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| gpt-oss-120b:focus-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:baseline-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| qwen3.8-27b:guidance-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| MAJ3:both-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:guidance-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| MAJ3:guidance-examples | 6/9 | 19/21 | 0.59 | 8 | 0 | S0112,S0800,S1206 |
| gpt-oss-120b:baseline-examples | 6/9 | 18/21 | 0.52 | 9 | 0 | S0112,S0678,S0800 |
| gemma-4-31b:baseline-examples | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0678,S0800,S1206 |
| gemma-4-31b:focus-examples | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0678,S0800,S1206 |
| gpt-oss-120b:guidance | 5/9 | 21/21 | 0.64 | 5 | 2 | S0112,S0800,S0916,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:baseline-examples | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0678,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:baseline-examples | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0678,S0800,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:focus-examples | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0678,S0800,S1206 |
| PAIR gemma-4-31b+qwen3.8-27b:focus-examples | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0678,S0800,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:guidance | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0800,S0916,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:guidance | 5/9 | 21/21 | 0.64 | 5 | 0 | S0112,S0800,S0916,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:baseline-examples | 5/9 | 19/21 | 0.49 | 7 | 0 | S0112,S0678,S0800,S1206 |
| MAJ3:baseline-examples | 5/9 | 19/21 | 0.49 | 7 | 0 | S0112,S0678,S0800,S1206 |
| PAIR gemma-4-31b+gpt-oss-120b:baseline | 4/9 | 21/21 | 0.53 | 4 | 1 | S0112,S0678,S0800,S0916,S1206 |
| PAIR gpt-oss-120b+qwen3.8-27b:baseline | 4/9 | 20/21 | 0.45 | 5 | 0 | S0112,S0678,S0800,S0916,S1206 |
| gpt-oss-120b:baseline | 4/9 | 19/21 | 0.39 | 6 | 1 | S0112,S0678,S0800,S0916,S1206 |
