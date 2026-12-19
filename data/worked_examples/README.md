# Worked-example candidates (prompt suggestion 3)

`candidates.csv` lists papers from the filter-1 corpus (`data/papers.csv`) proposed as worked examples
(few-shot) for the screening prompt. None of them is one of the 30 Kappa pilot papers, so using them in the prompt
does not leak into the pilot agreement measurement.

- 5 `primary` papers, one per primary_focus category plus one boundary case; 4 `alternate` papers to swap in.
- `suggested_focus` / `why_candidate` are Claude's suggestions only, written before any human label.
- To fill (by the human reviewer, title + abstract + keywords only, like filter 1):
  `human_decision` (Include/Exclude), `human_rule_codes` (e.g. IC1, EC7), `human_explanation` (1-3 sentences on
  why - this text becomes the worked example shown to the model).

Methodology note for the paper: these examples were selected from the search results and labelled manually by the
reviewer; they must be reported as such and excluded from any agreement/kappa computation.
