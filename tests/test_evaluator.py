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
