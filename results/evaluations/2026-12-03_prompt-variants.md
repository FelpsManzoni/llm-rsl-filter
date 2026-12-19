# 2026-12-03 - Prompt variants on the Kappa pilot (30 papers, filter 1)

Question: the baseline run included 15 papers where the human included 6. Which prompt change brings the
pipeline closest to the human reviewer?

Setup: same 30 papers, rules, models (`Qwen/Qwen2.5-32B-Instruct` = model 1, `RedHatAI/Llama-3.3-70B-Instruct-FP8-dynamic`
= model 2), H200 GPU 0, temperature 0. Only `PROMPT_VARIANT` changes:

- `baseline` - original prompt.
- `guidance` - operational definitions of the rules (SE-for-AI vs AI-for-SE deciding question, strict IC1, EC1 default).
- `focus` - model also returns `primary_focus` (SE-for-AI / AI-for-SE / AI-application / AI-algorithm / other);
  code adds EC7 / EC1 / EC5 / EC1 respectively.
- `both` - guidance + focus.

Scoring: human Include/Exclude vs AI, with the agreed mapping (AI `manual review` counts as Exclude). Kappa = Cohen's
kappa; "include recall" = human includes the AI also included. FP = AI include, human exclude. FN = AI exclude,
human include. All runs: 30 rows per file, 0 LLM errors, 0 invalid rule IDs, 0 invalid primary_focus.

## Results

| run | decider | agree | kappa | AI includes | TP | FP | FN | include recall | manual review |
|---|---|---|---|---|---|---|---|---|---|
| baseline | model 1 | 15/30 | 0.138 | 19 | 5 | 14 | 1 | 5/6 | 1 |
| baseline | model 2 | 17/30 | 0.198 | 17 | 5 | 12 | 1 | 5/6 | 0 |
| baseline | final | 19/30 | 0.267 | 15 | 5 | 10 | 1 | 5/6 | 0 |
| both | model 1 | 20/30 | 0.306 | 14 | 5 | 9 | 1 | 5/6 | 0 |
| both | model 2 | 24/30 | 0.5 | 10 | 5 | 5 | 1 | 5/6 | 0 |
| both | final | 25/30 | 0.561 | 9 | 5 | 4 | 1 | 5/6 | 0 |
| focus | model 1 | 19/30 | 0.267 | 15 | 5 | 10 | 1 | 5/6 | 0 |
| focus | model 2 | 23/30 | 0.444 | 11 | 5 | 6 | 1 | 5/6 | 0 |
| focus | final | 23/30 | 0.444 | 11 | 5 | 6 | 1 | 5/6 | 0 |
| guidance | model 1 | 18/30 | 0.231 | 16 | 5 | 11 | 1 | 5/6 | 0 |
| guidance | model 2 | 25/30 | 0.561 | 9 | 5 | 4 | 1 | 5/6 | 0 |
| guidance | final | 25/30 | 0.561 | 9 | 5 | 4 | 1 | 5/6 | 0 |

## Per-paper disagreements (final decision; per model Qwen/Llama in brackets; I/E/M = include/exclude/manual)

| paper | human | baseline | guidance | focus | both |
|---|---|---|---|---|---|
| S0112 | I | E(EE) | E(EE) | E(EE) | E(EE) |
| S0136 | E | I(II) | E(IE) | I(II) | E(IE) |
| S0406 | E | I(II) | E(EE) | E(EE) | E(EE) |
| S0678 | E | I(II) | I(II) | I(II) | I(II) |
| S0800 | E | I(II) | E(IE) | E(IE) | E(EE) |
| S0964 | E | I(II) | E(IE) | I(II) | E(IE) |
| S1138 | E | I(II) | E(IE) | E(IE) | E(IE) |
| S1206 | E | I(II) | I(II) | I(II) | I(II) |
| S1230 | E | I(II) | I(II) | I(II) | I(II) |
| S1490 | E | I(II) | I(II) | I(II) | I(II) |
| S1707 | E | I(II) | E(EE) | E(EE) | E(EE) |

All other 19 papers agree in every run.

## What worked

1. **Guidance (option 1) is the main fix.** Final kappa 0.267 -> 0.561, false includes 10 -> 4, include recall
   unchanged (5/6). It fixes the whole AI-for-SE (EC7) group: S0136, S0406, S0800, S0964, S1138, S1707.
2. **Focus alone (option 2) helps less** (0.444): without the definitions, Qwen still labels most AI-for-SE papers
   SE-for-AI, and S0136/S0964 stay included.
3. **Both (option 1 + 2) ties guidance on the final decision** (0.561, same 4 FP + 1 FN) but makes model 1 better
   (Qwen kappa 0.231 -> 0.306) at a small cost for Llama (0.561 -> 0.500). Fewer final decisions rest on a single model,
   and every row carries an auditable `primary_focus` label.
4. **Llama does most of the work.** In guidance and both, Qwen still calls S0136, S0964, S1138 SE-for-AI; Llama's EC7
   is what excludes them. Model 1 is the weak link.

**Recommendation: `both`** as the default for the next runs - same final agreement as `guidance`, more robust per model,
and the focus label makes errors easy to diagnose. `guidance` is an equally good choice if a simpler output schema
is preferred.

## What no variant fixed

- **4 false includes, identical in every run: S0678, S1206, S1230, S1490.** Both models label them SE-for-AI. They are
  the "boundary" group: TensorFlow documentation (S0678), chatbot architecture (S1206), survey on verifying neural
  network robustness (S1230), formal methods + SE for deep learning (S1490). S0678 and S1490 are arguably SE-for-AI
  from the abstract alone; a second human look is worth it. Worked examples (suggestion 3) target this group.
- **1 false exclude: S0112** (CodeSense, ML code-smell detection). Both models say AI-for-SE / EC7 in every run. The
  human Include carries a conditional note, and the similar S0571 was excluded by the human as EC7 - likely a human
  labelling inconsistency rather than a model error.

## Caveats

- The guidance text was written after reading the baseline errors on these same 30 papers (examples in it are generic,
  not pilot papers, but the definitions target the observed error types). Scores here are therefore optimistic; confirm
  on papers not used to design the prompt (e.g. a second labelled batch from `data/papers.csv`).
- 30 papers, 6 human includes: one paper changes kappa by roughly 0.05-0.1. Differences under that are noise.
- Kappa 0.561 is "moderate" agreement (Landis & Koch); the remaining gap is the boundary group above.
