from __future__ import annotations

import os
from collections.abc import Callable, Iterable, Iterator
from typing import TypeVar

from .llm_client import LLMClient
from .models import Decision, LLMRawDecision, ModelDecision, Paper, Rule
from .prompts import (
    FOCUS_TO_EXCLUSION,
    FOCUS_VALUES,
    build_user_prompt,
    prompt_variant,
    worked_examples,
    system_prompt,
    uses_focus,
)

try:
    from tqdm.auto import tqdm
except ImportError:  # pragma: no cover - dependency is optional for library use.
    tqdm = None

T = TypeVar("T")

LLM_ERROR_PREFIX = "LLM error: "


def evaluate_model(
    papers: list[Paper],
    rules: list[Rule],
    client: LLMClient,
    model_name: str,
    batch_size: int = 20,
    on_batch_complete: Callable[[list[ModelDecision]], None] | None = None,
) -> list[ModelDecision]:
    """Evaluate papers one stateless LLM call each (no context shared between papers).

    Papers are processed in batches; after each batch, `on_batch_complete` receives
    that batch's decisions so the caller can checkpoint them to disk.
    """
    out: list[ModelDecision] = []
    progress_enabled = os.getenv("EVAL_PROGRESS", "true").lower() == "true"
    normalized_batch_size = max(1, batch_size)
    total_batches = (len(papers) + normalized_batch_size - 1) // normalized_batch_size
    variant = prompt_variant()
    examples = worked_examples()

    for batch_start in range(0, len(papers), normalized_batch_size):
        batch = papers[batch_start : batch_start + normalized_batch_size]
        batch_number = batch_start // normalized_batch_size + 1
        _progress_log(
            f"[{model_name}] Batch {batch_number}/{total_batches}: "
            f"{len(batch)} paper(s)."
        )

        batch_rows: list[ModelDecision] = []
        for paper in _progress_iter(
            batch,
            enabled=progress_enabled,
            desc=f"{model_name} batch {batch_number}/{total_batches}",
            unit="paper",
        ):
            user_prompt = build_user_prompt(paper, rules, variant, examples)
            try:
                response = client.evaluate(
                    model_name=model_name,
                    system_prompt=system_prompt(variant),
                    user_prompt=user_prompt,
                )
                raw = _parse_raw_decision(response, rules)
                if uses_focus(variant):
                    raw = apply_primary_focus(raw, response.get("primary_focus"), rules)
                decision = derive_decision(raw)
                batch_rows.append(_to_model_decision(paper, model_name, raw, decision))
            except Exception as exc:
                # Parsing/API failures should not break the full run; mark for human validation.
                batch_rows.append(
                    ModelDecision(
                        paper_id=paper.paper_id,
                        title=paper.title,
                        model_name=model_name,
                        decision="manual review",
                        matched_rule_ids=[],
                        matched_inclusion_rule_ids=[],
                        matched_exclusion_rule_ids=[],
                        rationale=f"{LLM_ERROR_PREFIX}{exc}",
                    )
                )

        out.extend(batch_rows)
        if on_batch_complete is not None:
            on_batch_complete(batch_rows)

    return out


def _progress_iter(
    values: Iterable[T],
    enabled: bool,
    desc: str,
    unit: str,
) -> Iterator[T]:
    if enabled and tqdm is not None:
        yield from tqdm(values, desc=desc, unit=unit, leave=False)
        return
    yield from values


def _progress_log(message: str) -> None:
    if tqdm is not None:
        tqdm.write(message)
    else:
        print(message)


def derive_decision(raw: LLMRawDecision) -> Decision:
    if raw.matched_exclusion_rule_ids:
        return "exclude"
    if raw.invalid_rule_ids:
        # The model cited rule IDs that are not valid for this run, so its
        # answer cannot be trusted to support an include; send it to a human.
        return "manual review"
    if raw.insufficient_information:
        return "manual review"
    if raw.matched_inclusion_rule_ids:
        return "include"
    return "manual review"


def apply_primary_focus(
    raw: LLMRawDecision, focus: object, rules: list[Rule]
) -> LLMRawDecision:
    """Record the model's primary_focus and add the exclusion rule it implies (e.g. AI-for-SE -> EC7).

    A missing or unknown focus counts like an invalid rule ID: the answer cannot support an include,
    so derive_decision sends it to manual review unless a valid exclusion matched.
    """
    by_lower = {value.lower(): value for value in FOCUS_VALUES}
    canonical = by_lower.get(focus.strip().lower()) if isinstance(focus, str) else None
    exclusion = list(raw.matched_exclusion_rule_ids)
    invalid = list(raw.invalid_rule_ids)
    if canonical is None:
        invalid.append(f"primary_focus={focus!r}")
        note = f"[primary_focus: invalid {focus!r}]"
    else:
        note = f"[primary_focus: {canonical}"
        target = FOCUS_TO_EXCLUSION.get(canonical, "").lower()
        rule = next((r for r in rules if r.rule_type == "exclusion" and r.rule_id.lower() == target), None)
        if rule is not None and rule.rule_id not in exclusion:
            exclusion.append(rule.rule_id)
            note += f" -> {rule.rule_id} added"
        note += "]"
    return LLMRawDecision(
        matched_inclusion_rule_ids=raw.matched_inclusion_rule_ids,
        matched_exclusion_rule_ids=exclusion,
        insufficient_information=raw.insufficient_information,
        rationale=f"{note} {raw.rationale}".strip(),
        invalid_rule_ids=invalid,
    )


def _parse_raw_decision(payload: dict, rules: list[Rule] | None = None) -> LLMRawDecision:
    inclusion = _as_string_list(payload.get("matched_inclusion_rule_ids", []))
    exclusion = _as_string_list(payload.get("matched_exclusion_rule_ids", []))
    insufficient_information = bool(payload.get("insufficient_information", False))
    rationale = str(payload.get("rationale", "")).strip()
    invalid: list[str] = []

    if rules is not None:
        inclusion, bad_inclusion = _validate_rule_ids(inclusion, rules, "inclusion")
        exclusion, bad_exclusion = _validate_rule_ids(exclusion, rules, "exclusion")
        invalid = bad_inclusion + bad_exclusion
        if invalid:
            rationale = f"[Invalid rule IDs ignored: {', '.join(invalid)}] {rationale}".strip()

    return LLMRawDecision(
        matched_inclusion_rule_ids=inclusion,
        matched_exclusion_rule_ids=exclusion,
        insufficient_information=insufficient_information,
        rationale=rationale,
        invalid_rule_ids=invalid,
    )


def _validate_rule_ids(
    rule_ids: list[str],
    rules: list[Rule],
    expected_type: str,
) -> tuple[list[str], list[str]]:
    """Split model-returned IDs into (valid, invalid).

    An ID is valid only if it exists in the provided rules AND has the expected
    type (an inclusion ID listed under exclusion, or vice versa, is invalid).
    Matching is case-insensitive and returns the canonical rule ID.
    """
    canonical = {
        rule.rule_id.lower(): rule for rule in rules
    }
    valid: list[str] = []
    invalid: list[str] = []
    for raw_id in rule_ids:
        rule = canonical.get(raw_id.strip().lower())
        if rule is not None and rule.rule_type == expected_type:
            if rule.rule_id not in valid:
                valid.append(rule.rule_id)
        elif raw_id not in invalid:
            invalid.append(raw_id)
    return valid, invalid


def _as_string_list(value: object) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def _to_model_decision(
    paper: Paper,
    model_name: str,
    raw: LLMRawDecision,
    decision: Decision,
) -> ModelDecision:
    matched_rule_ids = []
    seen: set[str] = set()
    for rule_id in raw.matched_inclusion_rule_ids + raw.matched_exclusion_rule_ids:
        if rule_id not in seen:
            seen.add(rule_id)
            matched_rule_ids.append(rule_id)

    return ModelDecision(
        paper_id=paper.paper_id,
        title=paper.title,
        model_name=model_name,
        decision=decision,
        matched_rule_ids=matched_rule_ids,
        matched_inclusion_rule_ids=raw.matched_inclusion_rule_ids,
        matched_exclusion_rule_ids=raw.matched_exclusion_rule_ids,
        rationale=raw.rationale,
    )
