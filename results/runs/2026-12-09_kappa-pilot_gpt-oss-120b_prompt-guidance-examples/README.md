# 2026-12-09 - Kappa pilot, filter 1, single model `openai/gpt-oss-120b`, prompt `guidance`, worked examples: yes

Part of the worked-examples experiment; comparison in `../../evaluations/2026-12-09_worked-examples.md`.
Base config `configs/kappa_pilot.env` with: `MODEL_1=openai/gpt-oss-120b` (single model), `PROMPT_VARIANT=guidance`,
`WORKED_EXAMPLES=data/worked_examples/candidates.csv` (9 labelled papers), `VLLM_MAX_MODEL_LEN=16384`,
`VLLM_EXTRA_ARGS=--reasoning-parser openai_gptoss`, `LLM_EXTRA_BODY={"reasoning_effort": "medium"}`. H200 GPU 1, vLLM 0.34.0, temperature 0,
title + abstract + keywords only. Code: branch `feat/worked-examples` (prompt identical to `2af2e84`).
30/30 rows, no LLM errors, no invalid rule IDs.
