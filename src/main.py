from __future__ import annotations

import hashlib
from pathlib import Path

from .config import parse_args
from .consensus import build_final_decisions
from .evaluator import LLM_ERROR_PREFIX, evaluate_model
from .io_csv import (
    load_papers,
    load_rules,
    append_model_results,
    read_model_results,
    write_final_results,
    write_model_results,
)
from .llm_client import LLMClient, LLMClientConfig
from .models import ModelDecision, Paper
from .prompts import examples_block, prompt_variant, worked_examples


def _result_path(output_dir: Path, model_index: int) -> Path:
    return output_dir / f"results_model_{model_index}.csv"


def main() -> None:
    config = parse_args()

    config.output_dir.mkdir(parents=True, exist_ok=True)

    model_1_path = _result_path(config.output_dir, 1)
    model_2_path = _result_path(config.output_dir, 2)

    if config.run_mode == "merge-only":
        model_1_rows = read_model_results(model_1_path)
        model_2_rows = read_model_results(model_2_path)
        _write_final_results(config.output_dir, model_1_rows, model_2_rows)
        print(f"Model 1 CSV: {model_1_path}")
        print(f"Model 2 CSV: {model_2_path}")
        print(f"Final CSV: {config.output_dir / 'results_final.csv'}")
        return

    variant = prompt_variant()  # fail fast on a bad PROMPT_VARIANT, before touching checkpoints
    papers = load_papers(config.input_csv, max_papers=config.max_papers)
    rules = load_rules(config.rules_json)
    examples = worked_examples(rules)  # loaded and validated once; every model round gets the same rows
    if examples:  # marker carries a hash of the rendered examples, so an edited CSV can't be mixed on resume
        digest = hashlib.sha256(examples_block(examples, variant).encode()).hexdigest()[:12]
        variant += f"+examples({len(examples)},{digest})"

    batches = (len(papers) + max(1, config.batch_size) - 1) // max(1, config.batch_size)

    print("Input validation complete.")
    print(f"- Papers: {len(papers)}")
    print(f"- Rules: {len(rules)}")
    print(f"- Batch size: {max(1, config.batch_size)}")
    print(f"- Total batches/model: {batches}")
    print("- Execution mode: sequential (model 1 round, then model 2 round)")
    print(f"- Run mode: {config.run_mode}")
    print(f"- Prompt variant: {variant}")

    if config.dry_run:
        print("Dry run completed. No model calls were made.")
        return

    _check_variant_marker(config.output_dir, variant, config.resume)

    client = LLMClient(
        LLMClientConfig(
            base_url=config.base_url,
            api_key=config.api_key,
            timeout_seconds=config.timeout_seconds,
            max_retries=config.max_retries,
        )
    )

    model_1_rows: list[ModelDecision] | None = None
    model_2_rows: list[ModelDecision] | None = None

    if config.run_mode in {"full", "model1"}:
        print("Starting round 1/2 with model 1.")
        model_1_rows = _run_one_model(
            model_name=config.model_1,
            papers=papers,
            rules=rules,
            client=client,
            output_path=model_1_path,
            resume=config.resume,
            batch_size=config.batch_size,
            examples=examples,
        )

    if config.run_mode in {"full", "model2"}:
        print("Starting round 2/2 with model 2.")
        model_2_rows = _run_one_model(
            model_name=config.model_2,
            papers=papers,
            rules=rules,
            client=client,
            output_path=model_2_path,
            resume=config.resume,
            batch_size=config.batch_size,
            examples=examples,
        )

    if config.run_mode == "full":
        model_1_rows = model_1_rows if model_1_rows is not None else read_model_results(model_1_path)
        model_2_rows = model_2_rows if model_2_rows is not None else read_model_results(model_2_path)
        _write_final_results(config.output_dir, model_1_rows, model_2_rows)

    print(f"Model 1 CSV: {model_1_path}")
    print(f"Model 2 CSV: {model_2_path}")
    if config.run_mode in {"full", "merge-only"}:
        print(f"Final CSV: {config.output_dir / 'results_final.csv'}")


def _write_final_results(
    output_dir: Path,
    model_1_rows: list[ModelDecision],
    model_2_rows: list[ModelDecision],
) -> None:
    final_rows = build_final_decisions(model_1_rows, model_2_rows)
    final_path = output_dir / "results_final.csv"
    write_final_results(final_path, final_rows, model_count=2)


def _check_variant_marker(output_dir: Path, variant: str, resume: bool) -> None:
    """Keep one prompt variant per output dir: a resume must not mix rows from different variants."""
    marker = output_dir / "prompt_variant.txt"
    previous = marker.read_text(encoding="utf-8").strip() if marker.exists() else None
    if resume and previous is not None and previous != variant:
        raise SystemExit(
            f"{output_dir} holds results from PROMPT_VARIANT={previous}; refusing to resume with {variant}."
        )
    marker.write_text(variant + "\n", encoding="utf-8")


def _run_one_model(
    model_name: str,
    papers: list[Paper],
    rules,
    client: LLMClient,
    output_path: Path,
    resume: bool,
    batch_size: int,
    examples: list[dict] | None = None,
) -> list[ModelDecision]:
    existing_rows = read_model_results(output_path) if resume else []

    # Papers that previously failed with an LLM/parsing error are retried on resume.
    good_rows = [r for r in existing_rows if not r.rationale.startswith(LLM_ERROR_PREFIX)]
    retried = len(existing_rows) - len(good_rows)
    done_ids = {row.paper_id for row in good_rows}

    if done_ids:
        print(f"[{model_name}] Resume mode: skipping {len(done_ids)} already processed paper(s).")
    if retried:
        print(f"[{model_name}] Resume mode: retrying {retried} paper(s) that previously failed.")

    # Start the checkpoint file from a clean state: empty on a fresh run, or
    # containing only the good rows on resume (drops error rows and torn writes).
    write_model_results(output_path, good_rows)

    pending_papers = [paper for paper in papers if paper.paper_id not in done_ids]

    new_rows: list[ModelDecision] = []
    if pending_papers:
        new_rows = evaluate_model(
            papers=pending_papers,
            rules=rules,
            client=client,
            model_name=model_name,
            batch_size=batch_size,
            on_batch_complete=lambda rows: append_model_results(output_path, rows),
            examples=examples,
        )

    merged = _merge_rows(good_rows, new_rows)
    write_model_results(output_path, merged)  # final pass: sorted, atomic
    return merged


def _merge_rows(existing: list[ModelDecision], new_rows: list[ModelDecision]) -> list[ModelDecision]:
    by_id = {row.paper_id: row for row in existing}
    for row in new_rows:
        by_id[row.paper_id] = row
    return [by_id[paper_id] for paper_id in sorted(by_id)]


if __name__ == "__main__":
    main()
