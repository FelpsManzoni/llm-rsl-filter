# 2026-12-09 - Worked examples on the kappa pilot (30 papers)

Question: do the 9 reviewer-labelled worked examples (`data/worked_examples/candidates.csv`, 4 Include / 5 Exclude,
none of them in the pilot) improve agreement, and do they replace the guidance / primary_focus techniques or need
them?

Setup: gpt-oss-120b, Gemma-4-31B-it and Qwen3.8-27B (thinking off), one model per GPU, single-model runs, temperature
0, title + abstract + keywords only. Each model ran the 4 prompt variants with and without the examples
(`WORKED_EXAMPLES`); the `both` runs without examples are the 2026-12-05 runs. Scores as before: Cohen's kappa with AI
`manual review` counted as Exclude. All 24 runs: 30/30 rows, no LLM errors, no invalid rule IDs.

## Kappa (agreement out of 30) per model and prompt

| prompt | examples | gpt-oss-120b | Gemma-4-31B | Qwen3.8-27B |
|---|---|---|---|---|
| baseline | no | 0.583 (26) | 0.706 (27) | 0.706 (27) |
| guidance | no | 0.667 (27) | 0.706 (27) | 0.706 (27) |
| focus | no | 0.706 (27) | 0.706 (27) | **0.792 (28)** |
| both | no | **0.792 (28)** | 0.706 (27) | 0.706 (27) |
| baseline | yes | 0.561 (25) | **0.889 (29)** | 0.630 (26) |
| guidance | yes | 0.561 (25) | 0.706 (27) | 0.630 (26) |
| focus | yes | 0.630 (26) | **0.889 (29)** | 0.706 (27) |
| both | yes | 0.630 (26) | 0.630 (26) | 0.630 (26) |
| mean without / with examples | | 0.687 / 0.596 | 0.706 / 0.779 | 0.728 / 0.649 |

Wrong papers per run are in the run folders (`../runs/2026-12-09_*`); the recurring ones:

- **S0112** (code-smell tool, human Include) is a false exclude in all 24 runs (probable labelling inconsistency with
  S0571, see the 2026-12-03 analysis).
- **S0678** (TensorFlow documentation), **S1230** (formal verification of DNN robustness) and **S1490** (formal methods
  and SE for deep learning) are the false includes. With examples they become *more* frequent for gpt-oss and Qwen.
- Without examples, gpt-oss `baseline`/`guidance` also gave 1-2 `manual review` rows (S0916, a human Include), which
  count as Exclude.

## Pairs (any exclude wins)

The best pairs reach 0.889 (29/30): gpt-oss-120b (`both`, no examples) + Gemma-4 (`baseline` or `focus` with examples),
and with one prompt for both models, gpt-oss-120b + Gemma-4 on `focus` + examples or `baseline` + examples. Every 0.889
pair includes a Gemma-with-examples run and scores exactly what that Gemma run scores alone: Gemma is the stricter model
and decides the pair. With the current `both` prompt and no examples, gpt-oss + Gemma or gpt-oss + Qwen give 0.792.

## What the examples do

1. **They make gpt-oss and Qwen more permissive.** Includes go from 5-7 to 7-9, mostly the
   verification / formal-methods papers S1230 and S1490 (S1206 and S0136/S0465 appear once or twice). The rationales call verification "a software engineering
   activity applied to AI/ML systems", which is the reasoning of worked example P01408 (survey of testing techniques
   for autonomous driving software, labelled Include, "when in doubt, include"). The examples and the pilot labels
   disagree on this class of paper: P01408 (testing of AI-based software) is Include, S1230/S1490 (verification of
   neural networks) are Exclude.
2. **They help Gemma, but not reliably.** Gemma reaches 0.889 with `baseline` and `focus`, stays at 0.706 with
   `guidance` and falls to 0.630 with `both`. A one-paper difference (S0678) separates 0.792 from 0.889, so this is
   within the noise of a 30-paper pilot.
3. **Examples and guidance conflict.** The guidance says "if no inclusion rule clearly applies, match EC1. Do not
   include by default"; the boundary examples say "when in doubt, include". Runs with guidance + examples are never
   better than either alone.

## Conclusion

- **The examples are not a reliable improvement on this pilot.** They raise the mean kappa for Gemma (+0.07) and lower
  it for gpt-oss (-0.09) and Qwen (-0.08). They do not replace guidance/focus, and combined with guidance they conflict.
- **Recommended setup for the full run, pending one decision:** gpt-oss-120b with `both` and no examples as the main
  model (0.792 alone, the most stable), paired with Gemma-4-31B. With Gemma on `both` too, the pair scores 0.792; with
  Gemma on `focus` + examples it scores 0.889, but that needs a per-model prompt setting and rests on one paper.
- **Decision needed from the reviewer:** whether verification / formal-methods / testing papers about AI models
  (S1230, S1490, and P01408 among the examples) are in scope. That one rule explains most of the remaining
  disagreement. If they are in scope, the pilot labels of S1230/S1490 should be revisited; if not, P01408's explanation
  should be changed and the guidance should say so explicitly.
- Caveats as before: 30 papers (one paper moves kappa by about 0.05-0.1), one reviewer, prompts designed on the same
  pilot. Confirm the final setup on a new labelled sample.
