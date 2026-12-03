# Results

Tracked outputs of pipeline runs. One folder per run under `runs/`:

`runs/<YYYY-MM-DD>_<dataset>_<model1>_<model2>/`

Each run folder holds the pipeline CSVs (`results_model_1.csv`, `results_model_2.csv`, `results_final.csv`),
the env file used (`run_config.env`) and a `README.md` with what actually ran (host, GPU, code commit, summary).
Cross-run comparisons go in `evaluations/`. `output/` stays the scratch location the pipeline writes to; copy a finished run here to keep it.
