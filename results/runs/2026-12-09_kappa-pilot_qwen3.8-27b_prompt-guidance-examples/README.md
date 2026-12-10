# 2026-12-09 - Kappa pilot, filter 1, single model `Qwen/Qwen3.8-27B`, prompt `guidance`, worked examples: yes

Part of the worked-examples experiment; comparison in `../../evaluations/2026-12-09_worked-examples.md`.
Base config `configs/kappa_pilot.env` with: `MODEL_1=Qwen/Qwen3.8-27B` (single model), `PROMPT_VARIANT=guidance`,
`WORKED_EXAMPLES=data/worked_examples/candidates.csv` (9 labelled papers), `VLLM_MAX_MODEL_LEN=16384`,
`VLLM_EXTRA_ARGS=--max-num-seqs 64`, `LLM_EXTRA_BODY={"chat_template_kwargs": {"enable_thinking": false}}`. H200 GPU 3, vLLM 0.34.0, temperature 0,
title + abstract + keywords only. Code: branch `feat/worked-examples` (prompt identical to `2af2e84`).
30/30 rows, no LLM errors, no invalid rule IDs.
