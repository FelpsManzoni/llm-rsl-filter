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
