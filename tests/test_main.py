import csv
import sys
from pathlib import Path

import pytest

from src.io_csv import write_model_results
from src.main import main
from src.models import Decision, ModelDecision


@pytest.mark.parametrize(
    ("decisions", "expected"),
    [(("include", "exclude"), "exclude"), (("include", "exclude", "include"), "include")],
)
def test_merge_only_writes_configured_model_columns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, decisions: tuple[Decision, ...], expected: Decision
) -> None:
    monkeypatch.setenv("MODEL_3", "")
    args = ["main", "--run-mode", "merge-only", "--output-dir", str(tmp_path)]
    if len(decisions) == 3:
        args.extend(["--model-3", "m3"])
    monkeypatch.setattr(sys, "argv", args)

    for index, decision in enumerate(decisions, start=1):
        row = ModelDecision("P1", "Paper 1", f"m{index}", decision, [], [], [], "")
        write_model_results(tmp_path / f"results_model_{index}.csv", [row])

    main()

    fields = ["paper_id", "title", "model_1_decision", "model_2_decision"]
    if len(decisions) == 3:
        fields.append("model_3_decision")
    with (tmp_path / "results_final.csv").open(newline="", encoding="utf-8") as csv_file:
        assert list(csv.reader(csv_file)) == [
            [*fields, "final_decision"],
            ["P1", "Paper 1", *decisions, expected],
        ]


def test_merge_only_requires_results_for_configured_third_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("MODEL_3", "m3")
    monkeypatch.setattr(sys, "argv", ["main", "--run-mode", "merge-only", "--output-dir", str(tmp_path)])

    with pytest.raises(SystemExit, match="results_model_3.csv"):
        main()

    assert not (tmp_path / "results_final.csv").exists()


def test_merge_only_refuses_a_missing_earlier_round(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MODEL_3", "m3")
    monkeypatch.setattr(sys, "argv", ["main", "--run-mode", "merge-only", "--output-dir", str(tmp_path)])
    for index in (1, 3):
        row = ModelDecision("P1", "Paper 1", f"m{index}", "include", [], [], [], "")
        write_model_results(tmp_path / f"results_model_{index}.csv", [row])

    with pytest.raises(SystemExit, match="results_model_2.csv"):
        main()


def test_resume_refused_after_rules_change(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import json

    papers = tmp_path / "papers.csv"
    papers.write_text("paper_id,title,abstract,keywords\nP1,T,A,K\n", encoding="utf-8")
    rules = tmp_path / "rules.json"

    def run(rule_text: str, resume: bool) -> None:
        rules.write_text(json.dumps({"rules": [{"rule_id": "IC1", "type": "inclusion", "text": "a"},
                                               {"rule_id": "EC1", "type": "exclusion", "text": rule_text}]}))
        argv = ["main", "--run-mode", "model1", "--input-csv", str(papers), "--rules-json", str(rules),
                "--output-dir", str(tmp_path / "out"), "--model-1", "m1", "--max-retries", "0",
                "--timeout-seconds", "0.01", "--base-url", "http://127.0.0.1:9/v1"]
        monkeypatch.setattr(sys, "argv", argv + (["--resume"] if resume else []))
        main()

    monkeypatch.setenv("PROMPT_VARIANT", "focus")
    monkeypatch.setenv("EVAL_PROGRESS", "false")
    run("b", resume=False)  # unreachable server: the paper ends as an LLM error row, which is fine here
    with pytest.raises(SystemExit, match="refusing to resume"):
        run("changed", resume=True)
