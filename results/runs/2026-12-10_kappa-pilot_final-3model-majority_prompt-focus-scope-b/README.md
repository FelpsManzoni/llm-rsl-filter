# 2026-12-10 - Kappa pilot, filter 1, final pipeline: 3 models, 2-of-3 majority, prompt `focus` + scope clarification (variant B, adopted)

Confirmation run of the final pipeline as code (Experiment 6, variant B). Same setup as
`../2026-12-10_kappa-pilot_final-3model-majority_prompt-focus` (variant A), with the focus block of the commit that
follows `821180e` on `feat/three-model-majority`: the "if unsure, choose SE-for-AI" sentence removed, and surveys
judged by topic with EC6 (no empirical validation) still applying. H200 GPU 1, about 9 minutes for three models.
30/30 rows per model, no LLM errors, no invalid rule IDs. Models disagree on one paper (S1206: Gemma includes).

Final (majority) vs reviewers' consensus: Include recall 5/6 (missed S0112), Exclude recall 23/24, kappa 0.79,
forwarded 6. vs "any reviewer included": 6/9, 21/21, kappa 0.74. S1230 and S1490 are now classified SE-for-AI by
all three models and excluded with EC6 (surveys/proposals without empirical validation).
