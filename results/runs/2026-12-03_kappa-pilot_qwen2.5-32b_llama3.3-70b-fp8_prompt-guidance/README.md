# 2026-12-03 - Kappa pilot, filter 1, prompt variant `guidance`

Same setup as `../2026-12-03_kappa-pilot_qwen2.5-32b_llama3.3-70b-fp8` (models, GPU 0 on the H200, vLLM 0.34.0,
temperature 0, title + abstract + keywords only), but run with `PROMPT_VARIANT=guidance`.
Code: branch `feat/prompt-variants`, commit `4239efc`. No LLM errors, no invalid rule IDs, no invalid primary_focus.
Comparison with the baseline and the other variants: `../../evaluations/2026-12-03_prompt-variants.md`.
