# 2026-12-05 - Model comparison on the kappa pilot (30 papers, prompt variant `both`)

Question: do stronger models that fit on one H200 GPU agree better with the human screening than the
Qwen2.5-32B + Llama-3.3-70B-FP8 pair?

Setup: same 30 papers, human labels in `data/kappa_pilot/human_reviewer_manzoni.csv` (Include 6 / Exclude 24),
`PROMPT_VARIANT=both`, temperature 0, title + abstract + keywords only. The new models ran one at a time (single-model
runs, one GPU each); Qwen2.5-32B and Llama-3.3-70B come from `../runs/2026-12-03_..._prompt-both`. Pairs are scored
offline with the pipeline's consensus rule (any exclude wins). Kappa mapping as agreed: AI `manual review` -> Exclude
(no model produced a manual review here). No run had LLM errors, invalid rule IDs or invalid primary_focus.

## Single models

| model | agree | kappa | AI includes | FP | FN | include recall | wall time* |
|---|---|---|---|---|---|---|---|
| **openai/gpt-oss-120b** (reasoning medium) | **28/30** | **0.792** | 6 | 1 | 1 | 5/6 | ~4 min |
| google/gemma-4-31B-it (thinking off) | 27/30 | 0.706 | 7 | 2 | 1 | 5/6 | ~3 min |
| Qwen/Qwen3.8-27B (thinking off) | 27/30 | 0.706 | 7 | 2 | 1 | 5/6 | ~3 min |
| Qwen/Qwen3.8-27B (thinking on) | 27/30 | 0.706 | 7 | 2 | 1 | 5/6 | ~15 min |
| RedHatAI/Llama-3.3-70B-Instruct-FP8-dynamic | 24/30 | 0.500 | 10 | 5 | 1 | 5/6 | - |
| Qwen/Qwen2.5-32B-Instruct | 20/30 | 0.306 | 14 | 9 | 1 | 5/6 | - |

\* container start to exit on one H200, including model load.

## Pairs (any exclude wins)

| pair | agree | kappa | FP | FN |
|---|---|---|---|---|
| gpt-oss-120b + any other model above | 28/30 | 0.792 | 1 | 1 |
| any two of gemma-4-31b / qwen3.8-27b / qwen3.8-27b-think, or one of them + qwen2.5 or llama3.3 | 27/30 | 0.706 | 2 | 1 |
| qwen2.5-32b + llama3.3-70b (current pair) | 25/30 | 0.561 | 4 | 1 |

Pairing adds nothing on this batch: every newer model's errors are a subset of the older models' errors,
so the stricter model alone decides the pair.

## Which papers are still wrong

| paper | human | gpt-oss | gemma-4 | qwen3.8 (both modes) | note |
|---|---|---|---|---|---|
| S0112 CodeSense (static analysis for code smells) | Include (IC1) | Exclude | Exclude | Exclude | wrong in every run so far; likely a human inconsistency (compare S0571) |
| S0678 TensorFlow documentation case study | Exclude (EC1) | Include | Include | Include | wrong in every run so far; the model reads "documentation practice for an ML library" as SE-for-AI |
| S1230 Formal verification of DNN robustness (survey) | Exclude | correct | Include | Include | model reads verification as an SE practice applied to ML |

S1206 and S1490, which the old pair always included, are now excluded by all four new models.

## Conclusion

- The model is a bigger lever than the prompt. With the same prompt, kappa goes from 0.561 (old pair) to 0.706
  (any of the ~30B newer models) and 0.792 (gpt-oss-120b).
- **Recommended:** gpt-oss-120b. Use it alone, or keep a second model for the "two reviewers" design, since the second
  model does not change the result here. If a pair is wanted for the paper, gpt-oss-120b + gemma-4-31B-it is two
  different vendors with the same score.
- Qwen3.8 thinking mode costs about 5x the time for no change, so leave it off.
- Caveats: only 30 papers (one paper is about 0.1 kappa). The `both` prompt was tuned on these same papers, so scores
  are optimistic. Confirm on a held-out set before fixing the choice.

## Operational notes for these models (vLLM 0.34.0)

- Gemma-4 and Qwen3.8 are multimodal checkpoints; vLLM needs their processor configs even for text-only use
  (`docker/prefetch_models.py` now downloads them).
- Qwen3.8 is a hybrid (Mamba) model: it needs `--max-num-seqs 64` (or another value well below the default of 1024),
  or the Mamba cache does not fit at `VLLM_GPU_MEMORY_UTILIZATION=0.70`.
- gpt-oss-120b: `--reasoning-parser openai_gptoss`, `LLM_EXTRA_BODY={"reasoning_effort": "medium"}`, timeout 600 s.
