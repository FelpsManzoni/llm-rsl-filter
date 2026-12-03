# 2026-12-03 - Kappa pilot, filter 1

- Dataset: `data/kappa_pilot/papers.csv` (30 papers), rules `data/rules.json` (IC1-IC4, EC1-EC9)
- Input to the models: title + abstract + keywords only (EC9 option A: no document type)
- Model 1: `Qwen/Qwen2.5-32B-Instruct` (bf16)
- Model 2: `RedHatAI/Llama-3.3-70B-Instruct-FP8-dynamic`
- Host: H200 server (`ssh h200`), GPU 0, vLLM 0.34.0, `gpu_memory_utilization=0.70`, max_model_len 8192, temperature 0
  (`run_config.env` says `CUDA_VISIBLE_DEVICES=1`; the GPU-wait launcher overrode it to the free GPU, 0)
- Code: commit `f5d025f` (branch `chore/kappa-pilot-handoff`)
- Run: 2026-12-03 16:27-16:33 (UTC-4), exit 0

## Summary

| File | Rows | include | exclude | manual review | LLM errors | invalid rule IDs |
|---|---|---|---|---|---|---|
| results_model_1.csv | 30 | 19 | 10 | 1 | 0 | 1 |
| results_model_2.csv | 30 | 17 | 13 | 0 | 0 | 0 |
| results_final.csv   | 30 | 15 | 15 | - | - | - |

Human reviewer (`data/kappa_pilot/human_reviewer_manzoni.csv`): Include 6 / Exclude 24. Kappa not computed yet.
