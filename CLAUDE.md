# CLAUDE.md - project handoff

Read this first. It is the handoff from the Claude (Cowork) session that built and reviewed this repo, so the
work can continue in Claude Code (ideally running on / with SSH access to the remote H200 server).

## 1. What this project is

`llm-rsl-filter` (Claude Project name: **Auto-LLM_Kappa**) automates the pre-screening of a Systematic
Literature Review (SLR) on **software engineering for AI/ML systems (SE4AI)** using local LLMs, so humans only
review uncertain cases. The final goal is to measure agreement (Cohen's kappa) between the automated run and human
reviewers.

SLR process:
- **Filter 1 (implemented):** screen each paper by *title + abstract + keywords* against the inclusion/exclusion rules.
- **Filter 2 (NOT implemented):** apply the *same rules* to the filter-1 survivors, reading the *full paper*.
- The rules (`data/rules.json`: IC1-IC4, EC1-EC9) belong to the **whole SLR**, not just filter 1. Some rules
  (EC2 language, EC3 availability, EC4 duplicates, EC6/EC8 empirical validation) are hard to judge from an abstract;
  that is expected and will matter more at filter 2.
- **EC9 (books / book chapters are not valid inputs, only marked for reference)** was added after the pilot
  setup. NOTE: it depends on the Scopus *Document Type*, which the pipeline does NOT send to the LLM today (only
  title/abstract/keywords). `data/kappa_pilot/pilot_metadata.csv` has `document_type`. Decide with the user whether
  to pass `document_type` into the prompt (or pre-exclude Book/Book chapter deterministically in code).

## 2. How the pipeline works

1. `docker/entrypoint.sh` starts and stops a local vLLM server for each round in order, from `MODEL_1` and `MODEL_2`
   through optional `MODEL_3`. Leave `MODEL_2` and `MODEL_3` empty for a single-model run. Weights live in `./models`
   (prefetched as safetensors), and `LOCAL_ONLY=true` sets HF offline flags. Each round uses its own non-empty
   `MODEL_N_VLLM_EXTRA_ARGS`, `MODEL_N_LLM_EXTRA_BODY`, and `MODEL_N_TIMEOUT_SECONDS` in place of the corresponding
   global `VLLM_EXTRA_ARGS`, `LLM_EXTRA_BODY`, and `LLM_TIMEOUT_SECONDS`.
2. `src/main.py` (`--run-mode full|model1|model2|model3|merge-only`) loads papers and rules and writes `results_model_N.csv`
   for each evaluated model. Multi-model runs merge into `results_final.csv`. With `MODEL_3` set (or `--model-3` passed),
   `merge-only` requires `results_model_3.csv` and the final CSV includes `model_3_decision`.
3. `src/prompts.py` builds one prompt per paper with all rules. `src/llm_client.py` calls an OpenAI-compatible endpoint
   (vLLM) at temperature 0 with `response_format=json_object`. The model returns only
   `matched_inclusion_rule_ids`, `matched_exclusion_rule_ids`, `insufficient_information`, `rationale` - **never a decision**.
4. The decision is derived in code (`src/evaluator.py::derive_decision`):
   any valid exclusion match -> `exclude`; else invalid rule IDs cited -> `manual review`;
   else `insufficient_information` -> `manual review`; else any inclusion match -> `include`; else `manual review`.
   An API/parse error -> `manual review` with rationale `LLM error: ...`.
5. `src/consensus.py` assigns `exclude` if at least half the models vote to exclude, `include` if more than half
   vote to include, and `manual review` otherwise. A paper missing from a model counts as `manual review` for that model.

File map: `src/{config,models,prompts,io_csv,llm_client,evaluator,consensus,main}.py`, `scripts/convert_scopus_csv.py`
(Scopus export -> pipeline CSV), `docker/{entrypoint.sh,prefetch_models.py}`, `tests/`.

## 3. Design decisions already agreed with the user (do not revisit without asking)

- **Stateless per-paper calls.** Every paper is its own LLM call with no other papers in context. This is the
  "knowledge cleaning" the user wanted (no drift / context crowding). Do not batch several papers into one prompt.
- **"Batch of 20/10" is the checkpoint unit**, not a prompt batch. After each batch the rows are appended to
  `results_model_N.csv` and fsynced; a crash loses at most one batch. `--resume` skips finished papers, **retries
  papers that ended in `LLM error`**, ignores torn trailing rows; a run without `--resume` starts from an empty file.
- **Rule-ID validation:** IDs returned by the model are normalized (case-insensitive) and must exist in `rules.json`
  with the expected type (inclusion list vs exclusion list). Invalid IDs are dropped, noted in `rationale`
  (`[Invalid rule IDs ignored: ...]`), and force `manual review` unless a valid exclusion also matched.
- **No agreement/kappa analysis code yet** - the user explicitly deferred it. Do not build it unless asked.
- **Kappa mapping (decided):** human labels are Include/Exclude. When the AI says `manual review` (= unclear), it is
  counted as **Exclude** for kappa. AI label for kappa: `include` -> Include; `exclude`/`manual review` -> Exclude.
- Rules are shared by all filters; a future `--stage` option (abstract vs full text) should change input/prompt wording
  but reuse the same `rules.json`.

## 4. Current state (branches)

- `dev` contains everything (all older feature branches were already merged into it). `main` is still the initial commit.
- Work so far: three-model voting, vLLM orchestration in Docker, local-only model store, rule-ID validation,
  per-batch checkpoints, and the Kappa pilot dataset/config (this handoff).
- 30 tests pass (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest`). The repo's `.venv` is machine-specific; create your own.
- Git remote is `origin` (GitHub, SSH). Pushing must be done from a machine with credentials.

## 5. Kappa pilot - ready to run

Dataset in `data/kappa_pilot/` (see its `README.md`): 30 papers screened manually by the user ("Reviewer 3").

- `data/kappa_pilot/papers.csv` - pipeline input; `paper_id` = pilot `Study_ID` (S0071 ... S1707).
- `data/kappa_pilot/human_reviewer_manzoni.csv` - the human labels (Include 6 / Exclude 24), joinable on `paper_id`.
- `data/kappa_pilot/pilot_metadata.csv` - EID/DOI/year/doc type per paper.
- `configs/kappa_pilot.env` - env file for this run (`OUTPUT_DIR=output/kappa_pilot`, `BATCH_SIZE=10`).
- `configs/full_run.env` uses the same three models and `focus` prompt on `data/papers.csv`.

Run on the H200 host with Docker, the NVIDIA runtime, and enough disk for the three models.
Start the first pilot with these models using the default `RESUME=false` so earlier pilot votes are replaced.

```bash
# 0. sanity (no GPU / no model calls)
python3 -m src.main --input-csv data/kappa_pilot/papers.csv --rules-json data/rules.json --dry-run
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q

# run containers as your own user (shared server: GPU processes/outputs must not show up as root)
export HOST_UID=$(id -u) HOST_GID=$(id -g)

# 1. build + prefetch the three models into ./models (needs internet; set HF_TOKEN if a model is gated)
ENV_FILE=configs/kappa_pilot.env docker compose build --progress=plain
ENV_FILE=configs/kappa_pilot.env docker compose run --rm -e CONTAINER_TASK=prefetch -e LOCAL_ONLY=false llm-rsl-filter

# 2. run the three model rounds and merge (offline)
ENV_FILE=configs/kappa_pilot.env docker compose run --rm llm-rsl-filter

# 3. resume an interrupted run with the same model and prompt settings (retries LLM-error rows)
ENV_FILE=configs/kappa_pilot.env docker compose run --rm -e RESUME=true llm-rsl-filter
```

The pilot produces `results_model_1.csv`, `results_model_2.csv`, `results_model_3.csv`, and `results_final.csv` in `output/kappa_pilot/`
(30 rows each). Check after the run: 30 rows per file, how many rows have `rationale` starting `LLM error` or
`[Invalid rule IDs ignored`, and the decision distribution per model.

## 6. Caveats to keep in mind

- **S0395** is a book chapter. The user and advisors decided books and book chapters are not valid inputs (kept only for
  reference), so rule **EC9** was added to `data/rules.json` and S0395's human label is `Exclude / EC9`.
  Other Book/Book chapter pilot papers (S0189, S0323, S1152) keep their original human codes (EC7, EC1, EC1).
- Human decisions were based only on title, abstract and keywords (confirmed by the user) - same as the pipeline.
  But EC9 needs the document type, which is not in the prompt yet (see section 1).
- Kappa mapping is decided (section 3): AI `manual review` counts as Exclude.
- Three pilot papers have no author keywords (S0189, S0323, S1152) - empty `keywords` is valid input.
- `data/papers.csv` is the full filter-1 corpus (1,466 papers, IDs `P00001...`); the pilot uses its own IDs.
- README does not yet document the new resume/checkpoint behaviour - worth updating.

## 7. Suggested next steps

1. Run the pilot on the H200 as in section 5 and inspect the outputs (rationales, invalid-ID notes, error rows).
2. Discuss with the user whether to feed `document_type` to the model for EC9; then (only when asked) add the agreement analysis.
3. Design filter 2 (full-text stage) reusing `rules.json`.
4. Update README for resume/checkpoint behaviour and the pilot workflow.

Working style: the user (Manzoni, SiDi Manaus) writes in English, notes in Portuguese; prefer asking before big design
changes, keep commits small and descriptive.
