from pathlib import Path

import pytest

from src.io_csv import append_model_results, read_model_results
from src.main import _run_one_model
from src.models import ModelDecision, Paper, Rule

RULES = [Rule("IC1", "inclusion", "inc"), Rule("EC1", "exclusion", "exc")]
PAPERS = [Paper(f"P{i}", f"T{i}", "abs", "kw") for i in range(1, 6)]


class FakeClient:
    """Stateless fake: includes every paper; can fail or crash on chosen IDs."""

    def __init__(self, fail_ids=(), crash_on=None):
        self.fail_ids = set(fail_ids)
        self.crash_on = crash_on
        self.calls: list[str] = []

    def evaluate(self, model_name, system_prompt, user_prompt):
        pid = user_prompt.split("paper_id: ")[1].split("\n")[0]
        self.calls.append(pid)
        if pid == self.crash_on:
            raise KeyboardInterrupt  # simulates a hard crash (not caught by the pipeline)
        if pid in self.fail_ids:
            raise RuntimeError("boom")
        return {
            "matched_inclusion_rule_ids": ["IC1"],
            "matched_exclusion_rule_ids": [],
            "insufficient_information": False,
            "rationale": "ok",
        }


def _run(client, out: Path, resume: bool):
    return _run_one_model("m1", PAPERS, RULES, client, out, resume=resume, batch_size=2)


def test_crash_keeps_completed_batches(tmp_path: Path) -> None:
    out = tmp_path / "results_model_1.csv"
    with pytest.raises(KeyboardInterrupt):
        _run(FakeClient(crash_on="P3"), out, resume=False)

    saved = {r.paper_id for r in read_model_results(out)}
    assert saved == {"P1", "P2"}  # first batch of 2 was checkpointed

    client = FakeClient()
    rows = _run(client, out, resume=True)
    assert client.calls == ["P3", "P4", "P5"]  # only the unfinished papers re-run
    assert [r.paper_id for r in rows] == ["P1", "P2", "P3", "P4", "P5"]


def test_resume_retries_llm_error_rows(tmp_path: Path) -> None:
    out = tmp_path / "results_model_1.csv"
    rows = _run(FakeClient(fail_ids={"P2"}), out, resume=False)
    assert next(r for r in rows if r.paper_id == "P2").rationale.startswith("LLM error")

    client = FakeClient()
    rows = _run(client, out, resume=True)
    assert client.calls == ["P2"]
    by_id = {r.paper_id: r for r in rows}
    assert by_id["P2"].decision == "include"
    assert len(read_model_results(out)) == 5  # no duplicates


def test_fresh_run_discards_old_results(tmp_path: Path) -> None:
    out = tmp_path / "results_model_1.csv"
    _run(FakeClient(), out, resume=False)
    client = FakeClient()
    _run(client, out, resume=False)
    assert len(client.calls) == 5
    assert len(read_model_results(out)) == 5


def test_read_tolerates_truncated_last_row(tmp_path: Path) -> None:
    out = tmp_path / "r.csv"
    append_model_results(
        out,
        [ModelDecision("P1", "T1", "m", "include", ["IC1"], ["IC1"], [], "ok")],
    )
    with out.open("a", encoding="utf-8") as f:
        f.write('P2,"Half written title')  # torn write, no closing quote/newline
    rows = read_model_results(out)
    assert [r.paper_id for r in rows] == ["P1"]
