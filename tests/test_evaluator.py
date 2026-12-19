from src.evaluator import derive_decision
from src.models import LLMRawDecision


def test_derive_decision_exclusion_overrides() -> None:
    raw = LLMRawDecision(
        matched_inclusion_rule_ids=["I1"],
        matched_exclusion_rule_ids=["E1"],
        insufficient_information=False,
        rationale="",
    )
    assert derive_decision(raw) == "exclude"


def test_derive_decision_manual_when_insufficient_information() -> None:
    raw = LLMRawDecision(
        matched_inclusion_rule_ids=["I1"],
        matched_exclusion_rule_ids=[],
        insufficient_information=True,
        rationale="",
    )
    assert derive_decision(raw) == "manual review"


def test_derive_decision_include_when_only_inclusion() -> None:
    raw = LLMRawDecision(
        matched_inclusion_rule_ids=["I1", "I2"],
        matched_exclusion_rule_ids=[],
        insufficient_information=False,
        rationale="",
    )
    assert derive_decision(raw) == "include"


def test_derive_decision_manual_when_no_matches() -> None:
    raw = LLMRawDecision(
        matched_inclusion_rule_ids=[],
        matched_exclusion_rule_ids=[],
        insufficient_information=False,
        rationale="",
    )
    assert derive_decision(raw) == "manual review"


from src.evaluator import _parse_raw_decision
from src.models import Rule

_RULES = [
    Rule("IC1", "inclusion", "inc"),
    Rule("EC1", "exclusion", "exc"),
]


def test_parse_keeps_valid_ids_and_normalizes_case() -> None:
    raw = _parse_raw_decision(
        {"matched_inclusion_rule_ids": ["ic1", "IC1"], "matched_exclusion_rule_ids": []},
        _RULES,
    )
    assert raw.matched_inclusion_rule_ids == ["IC1"]
    assert raw.invalid_rule_ids == []


def test_parse_flags_unknown_id_and_forces_manual_review() -> None:
    raw = _parse_raw_decision(
        {"matched_inclusion_rule_ids": ["IC1", "IC9"], "matched_exclusion_rule_ids": []},
        _RULES,
    )
    assert raw.matched_inclusion_rule_ids == ["IC1"]
    assert raw.invalid_rule_ids == ["IC9"]
    assert "IC9" in raw.rationale
    assert derive_decision(raw) == "manual review"


def test_parse_flags_wrong_type_id() -> None:
    raw = _parse_raw_decision(
        {"matched_inclusion_rule_ids": [], "matched_exclusion_rule_ids": ["IC1"]},
        _RULES,
    )
    assert raw.matched_exclusion_rule_ids == []
    assert raw.invalid_rule_ids == ["IC1"]
    assert derive_decision(raw) == "manual review"


def test_valid_exclusion_still_excludes_despite_invalid_id() -> None:
    raw = _parse_raw_decision(
        {"matched_inclusion_rule_ids": ["XX"], "matched_exclusion_rule_ids": ["EC1"]},
        _RULES,
    )
    assert derive_decision(raw) == "exclude"


def _rules():
    from src.models import Rule

    return [Rule("IC1", "inclusion", "x"), Rule("EC1", "exclusion", "x"), Rule("EC7", "exclusion", "x")]


def test_primary_focus_ai_for_se_adds_ec7_and_excludes() -> None:
    from src.evaluator import apply_primary_focus

    raw = LLMRawDecision(["IC1"], [], False, "why")
    out = apply_primary_focus(raw, "ai-for-se", _rules())
    assert out.matched_exclusion_rule_ids == ["EC7"]
    assert out.rationale.startswith("[primary_focus: AI-for-SE -> EC7 added]")
    assert derive_decision(out) == "exclude"


def test_primary_focus_se_for_ai_or_invalid_adds_nothing() -> None:
    from src.evaluator import apply_primary_focus

    raw = LLMRawDecision(["IC1"], [], False, "why")
    assert derive_decision(apply_primary_focus(raw, "SE-for-AI", _rules())) == "include"
    for junk in ("banana", None, ["AI-for-SE"]):
        bad = apply_primary_focus(raw, junk, _rules())
        assert bad.matched_exclusion_rule_ids == [] and "invalid" in bad.rationale
        assert derive_decision(bad) == "manual review"  # never a silent include
    # a mapped rule missing from rules.json (EC5 here) is not invented
    assert apply_primary_focus(raw, "AI-algorithm", _rules()).matched_exclusion_rule_ids == []


def test_prompt_variants(monkeypatch) -> None:
    from src.models import Paper
    from src.prompts import GUIDANCE_BLOCK, FOCUS_BLOCK, build_user_prompt, prompt_variant, system_prompt

    p = Paper("P1", "t", "a", "k")
    base = build_user_prompt(p, _rules())
    assert GUIDANCE_BLOCK not in base and FOCUS_BLOCK not in base
    both = build_user_prompt(p, _rules(), "both")
    assert GUIDANCE_BLOCK in both and FOCUS_BLOCK in both
    assert "primary_focus" in system_prompt("focus") and "primary_focus" not in system_prompt("guidance")
    monkeypatch.setenv("PROMPT_VARIANT", "nope")
    import pytest

    with pytest.raises(ValueError):
        prompt_variant()


def test_primary_focus_rule_match_is_case_insensitive() -> None:
    from src.evaluator import apply_primary_focus
    from src.models import Rule

    rules = [Rule("IC1", "inclusion", "x"), Rule("ec7", "exclusion", "x")]
    out = apply_primary_focus(LLMRawDecision(["IC1"], [], False, ""), "AI-for-SE", rules)
    assert out.matched_exclusion_rule_ids == ["ec7"]


def test_baseline_prompt_is_pinned() -> None:
    """The baseline is the experiment control: any change to it must be deliberate (update the hash)."""
    import hashlib

    from src.models import Paper
    from src.prompts import build_user_prompt, system_prompt

    text = system_prompt("baseline") + "\n" + build_user_prompt(Paper("P1", "t", "a", "k"), _rules())
    assert hashlib.sha256(text.encode()).hexdigest() == BASELINE_SHA256


def test_resume_refuses_other_variant(tmp_path) -> None:
    import pytest

    from src.main import _check_variant_marker

    _check_variant_marker(tmp_path, "focus", resume=False)
    _check_variant_marker(tmp_path, "focus", resume=True)
    with pytest.raises(SystemExit):
        _check_variant_marker(tmp_path, "baseline", resume=True)
BASELINE_SHA256 = "1c377f575df00b5bdd898b25130cc9785d326b68e6308d357c85d60b84cc4adb"


def test_safe_load_json_strips_think_block() -> None:
    from src.llm_client import _safe_load_json

    out = _safe_load_json('<think>maybe {"x": 1} is it?</think>\n{"matched_inclusion_rule_ids": ["IC1"]}')
    assert out == {"matched_inclusion_rule_ids": ["IC1"]}


def test_worked_examples_block(monkeypatch, tmp_path) -> None:
    import json

    import pytest

    from src.models import Paper
    from src.prompts import build_user_prompt, worked_examples

    monkeypatch.delenv("WORKED_EXAMPLES", raising=False)
    assert worked_examples(_rules()) == []
    f = tmp_path / "ex.csv"
    f.write_text(
        "paper_id,suggested_focus,title,abstract,keywords,human_decision,human_rule_codes,human_explanation\n"
        "X1,SE-for-AI (boundary),T1,A1,K1,Include,ic1,why one\n"
        "X2,AI-for-SE,T2,A2,K2,,,\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("WORKED_EXAMPLES", str(f))
    ex = worked_examples(_rules())
    assert [r["paper_id"] for r in ex] == ["X1"]  # unlabelled rows are skipped
    p = Paper("P1", "t", "a", "k")
    expected = {"matched_inclusion_rule_ids": ["IC1"], "matched_exclusion_rule_ids": [],
                "insufficient_information": False, "rationale": "why one"}
    assert json.dumps(expected) in build_user_prompt(p, _rules(), "guidance", ex)
    focus = dict(expected, primary_focus="SE-for-AI")
    focus = {k: focus[k] for k in ["matched_inclusion_rule_ids", "matched_exclusion_rule_ids", "primary_focus",
                                   "insufficient_information", "rationale"]}
    assert json.dumps(focus) in build_user_prompt(p, _rules(), "both", ex)
    assert "Worked examples" not in build_user_prompt(p, _rules(), "both")
    header = "suggested_focus,title,abstract,keywords,human_decision,human_rule_codes,human_explanation\n"
    for bad in ["paper_id,human_decision\nX9,Include\n",  # missing columns
                header + "SE-for-AI,T,A,K,Include,IC99,why\n",  # unknown rule
                header + "SE-for-AI,T,A,K,Include,EC1x,why\n",
                header + "ML-for-SE,T,A,K,Include,IC1,why\n",  # focus not allowed
                header + "SE-for-AI,T,A,K,,,\n"]:  # nothing labelled
        f.write_text(bad, encoding="utf-8")
        with pytest.raises(ValueError):
            worked_examples(_rules())
