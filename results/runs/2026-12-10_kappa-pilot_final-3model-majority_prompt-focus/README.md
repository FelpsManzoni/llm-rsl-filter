# 2026-12-10 - Kappa pilot, filter 1, final pipeline: 3 models, 2-of-3 majority, prompt `focus` + scope clarification (variant A)

Confirmation run of the final pipeline as code (Experiment 6, variant A). Comparison in
`../../evaluations/2026-12-10_reviewers-and-consensus.md`.
Config `configs/kappa_pilot.env` as of commit `fed8857` (branch `feat/three-model-majority`): MODEL_1 gpt-oss-120b
(reasoning parser openai_gptoss, reasoning effort medium, timeout 600 s), MODEL_2 gemma-4-31B-it (thinking off),
MODEL_3 Qwen3.8-27B (thinking off, max-num-seqs 64), `PROMPT_VARIANT=focus`, no worked examples,
focus block with the scope clarification of commit `46c11bd` (testing/verification of AI = SE-for-AI when presented
as an SE method or process; "if unsure, choose SE-for-AI"; surveys judged by topic). H200 GPU 1, one container,
models one after another (about 10 minutes in total), temperature 0, title + abstract + keywords only.
30/30 rows per model, no LLM errors, no invalid rule IDs. Models disagree on one paper (S1206).

Final (majority) vs reviewers' consensus: Include recall 5/6, Exclude recall 21/24, kappa 0.63, forwarded 8.
vs "any reviewer included": 6/9, 19/21, kappa 0.59. All three models now include S1230 and S1490 (excluded by all
three reviewers), citing the clarification; before it (Experiment 5, focus) the majority forwarded 7 with kappa 0.71.
