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
    bad = apply_primary_focus(raw, "banana", _rules())
    assert bad.matched_exclusion_rule_ids == [] and "invalid 'banana'" in bad.rationale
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
