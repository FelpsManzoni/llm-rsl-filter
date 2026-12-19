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

## Error analysis (human vs final, Include/Exclude only)

| | Human Include | Human Exclude |
|---|---|---|
| **AI include** | 5 | **10** |
| **AI exclude** | 1 (S0112) | 14 |

Agreement 19/30. Every miss but one is a paper the human excluded and **both** models included, so the
"any exclude wins" consensus did not cause it - no model fired an exclusion rule on those papers.

### Why the models were more permissive

1. **AI-for-SE (EC7) read as SE-for-AI (IC1)** - 6 of 10: S0406 (ML defect prediction), S0800 (ensemble defect
   severity), S0964 (continual learning for test prioritization), S1138 (LSTM fault detection), S1707 (ML code-size
   prediction), S0136 (RF vulnerability detection in AI-generated code). "ML applied to a software task" was matched
   as "SE applied to an ML system". Llama caught EC7 on S0382, S0409, S0465, S0571, S1318, all missed by Qwen; Qwen
   almost never applies EC7 correctly and alone would be more permissive.
2. **IC1 read too broadly** - 4 of 10: S1206 (chatbot architecture: AI application, not SE of AI), S1230 (survey on
   formal verification of adversarial robustness: algorithmic, arguably EC5), S0678 (TensorFlow documentation case
   study), S1490 (formal methods + SE for DL). S0678 and S1490 are borderline and may deserve a second human look.
3. **EC1 cannot fire** - "does not meet any inclusion criterion" only triggers when the model decides no IC matched;
   with loose IC1 matching it never does. EC1 is the human's main reason (17/24 exclusions).

### Other observations

- **S0112** (CodeSense, code smells): both models said EC7; the human said Include with a conditional note. Close to
  S0571 (feature envy via AutoML), which the human excluded as EC7.
- Right outcome, wrong reason: S1484 Qwen claimed EC2 ("in Serbian") from an English abstract; S0189 models cited EC9
  while the human code was EC7.
- Qwen cited a non-existent `IC7` on S1318; validation caught it and forced manual review, as designed.

### Proposed fixes (tested in follow-up experiments)

1. Operational definitions in the prompt (rules.json unchanged): the deciding question "is the AI/ML system the object
   being engineered (in scope) or a tool applied to an SE task (EC7)?"; IC1 needs the AI/ML system to be the thing
   developed/studied; an AI application alone is not enough.
2. A `primary_focus` output field (SE-for-AI / AI-for-SE / AI-application / other), mapped in code to rules.
3. Worked examples, taken from outside the 30 pilot papers so they do not leak into the agreement measurement.

30 papers is a small sample: treat these patterns as strong hints, not firm proof.
