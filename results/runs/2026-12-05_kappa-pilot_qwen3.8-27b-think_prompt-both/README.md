# 2026-12-05 - Kappa pilot, filter 1, single model `Qwen/Qwen3.8-27B`, prompt variant `both`

Single-model run (`MODEL_2` empty, so there is no `results_final.csv`; pairs are scored offline in
`../../evaluations/2026-12-05_model-comparison.md`). Base config: `configs/kappa_pilot.env`, with these overrides:

- `MODEL_1=Qwen/Qwen3.8-27B`, `PROMPT_VARIANT=both`, GPU 4 on the H200, vLLM 0.34.0, temperature 0, title + abstract + keywords only
- `VLLM_EXTRA_ARGS=--max-num-seqs 64 --reasoning-parser qwen3`
- `LLM_EXTRA_BODY={"chat_template_kwargs": {"enable_thinking": true}}`
- `LLM_TIMEOUT_SECONDS=600`

Code: branch `feat/model-options`, commit `3a8c02d`. Wall time (container start to exit, incl. model load): ~15 min.
30/30 rows, no LLM errors, no invalid rule IDs, no invalid primary_focus.
