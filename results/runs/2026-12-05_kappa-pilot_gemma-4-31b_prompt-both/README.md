# 2026-12-05 - Kappa pilot, filter 1, single model `google/gemma-4-31B-it`, prompt variant `both`

Single-model run (`MODEL_2` empty, so there is no `results_final.csv`; pairs are scored offline in
`../../evaluations/2026-12-05_model-comparison.md`). Base config: `configs/kappa_pilot.env`, with these overrides:

- `MODEL_1=google/gemma-4-31B-it`, `PROMPT_VARIANT=both`, GPU 5 on the H200, vLLM 0.34.0, temperature 0, title + abstract + keywords only
- `VLLM_EXTRA_ARGS=(none)`
- `LLM_EXTRA_BODY={"chat_template_kwargs": {"enable_thinking": false}}`
- `LLM_TIMEOUT_SECONDS=90`

Code: branch `feat/model-options`, commit `3a8c02d`. Wall time (container start to exit, incl. model load): ~3 min.
30/30 rows, no LLM errors, no invalid rule IDs, no invalid primary_focus.
