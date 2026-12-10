from __future__ import annotations

import csv
import json
import os

from .models import Paper, Rule

# PROMPT_VARIANT selects the prompt experiment: baseline (original), guidance (operational rule
# definitions), focus (primary_focus field mapped to rules in code), both (guidance + focus).
PROMPT_VARIANTS = ("baseline", "guidance", "focus", "both")

# primary_focus value -> exclusion rule the code adds (SE-for-AI adds nothing).
FOCUS_TO_EXCLUSION = {
    "AI-for-SE": "EC7",
    "AI-application": "EC1",
    "AI-algorithm": "EC5",
    "other": "EC1",
}
FOCUS_VALUES = ("SE-for-AI", *FOCUS_TO_EXCLUSION)

GUIDANCE_BLOCK = (
    "How to apply the rules (scope: software engineering FOR AI/ML systems):\n"
    "- Deciding question: is an AI/ML system the object being engineered or studied (in scope), or is AI/ML "
    "a tool applied to a software engineering task such as defect or fault prediction, test generation or "
    "prioritization, code smell detection, effort or size estimation, vulnerability detection, code generation "
    "or program repair (EC7)?\n"
    "- IC1-IC3 match only when the contribution concerns how AI/ML systems or models are engineered: their "
    "requirements, design or architecture, development process, testing or verification, deployment or MLOps, "
    "quality, documentation or maintenance. Merely using ML, or building an ML-based tool, does not match.\n"
    "- A paper that builds or applies an AI/ML solution to a domain problem (e.g. a medical image classifier, an "
    "e-commerce recommender) without studying how it is engineered meets no inclusion rule (EC1).\n"
    "- A paper about model architectures, learning algorithms or training techniques themselves matches EC5.\n"
    "- Teaching or education papers that use AI tools, and software engineering papers where no AI/ML system "
    "is the object, meet no inclusion rule (EC1).\n"
    "- If no inclusion rule clearly applies, match EC1. Do not include by default.\n"
)

FOCUS_BLOCK = (
    "Also classify the paper's primary_focus as exactly one of:\n"
    "- SE-for-AI: the paper is about engineering AI/ML systems or models (process, requirements, design, "
    "testing, deployment, quality, maintenance of the AI/ML system).\n"
    "- AI-for-SE: AI/ML is used as a tool to support a software engineering task.\n"
    "- AI-application: the paper builds or applies an AI/ML solution to a domain problem, without studying "
    "how it is engineered.\n"
    "- AI-algorithm: the paper is about models, algorithms or learning techniques themselves.\n"
    "- other: none of the above.\n"
    "Testing, verification or validation of AI/ML models is SE-for-AI when the paper presents it as a software "
    "engineering method or process for developing AI/ML models or systems with embedded AI/ML components; when "
    "the contribution is only an ML technique (e.g. a new robustness or training algorithm), it is AI-algorithm.\n"
    "Surveys and literature reviews are classified by their topic like any other paper; being a review is not "
    "by itself a reason to exclude, but EC6 still applies to papers that only discuss or propose practices or "
    "methods without empirical validation.\n"
    "Decide primary_focus first, then match the rules consistently with it.\n"
)


def prompt_variant() -> str:
    variant = os.getenv("PROMPT_VARIANT", "baseline").strip().lower() or "baseline"
    if variant not in PROMPT_VARIANTS:
        raise ValueError(f"PROMPT_VARIANT must be one of {PROMPT_VARIANTS}, got {variant!r}.")
    return variant


EXAMPLE_COLUMNS = ("suggested_focus", "title", "abstract", "keywords", "human_decision", "human_rule_codes",
                   "human_explanation")


def _example_codes(ex: dict) -> list[str]:
    return [c.strip().upper() for c in ex["human_rule_codes"].replace(";", ",").split(",") if c.strip()]


def worked_examples(rules: list[Rule]) -> list[dict]:
    """Labelled papers from WORKED_EXAMPLES (CSV path; empty = off). Rows without human_decision are skipped.
    Every labelled row is validated so the prompt never shows an expected output the schema forbids."""
    path = os.getenv("WORKED_EXAMPLES", "").strip()
    if not path:
        return []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in EXAMPLE_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"WORKED_EXAMPLES={path} lacks columns {missing}.")
        rows = [r for r in reader if (r.get("human_decision") or "").strip()]
    if not rows:
        raise ValueError(f"WORKED_EXAMPLES={path} has no labelled rows.")
    kinds = {r.rule_id.upper(): r.rule_type for r in rules}
    for i, ex in enumerate(rows, 1):
        codes = _example_codes(ex)
        bad = [c for c in codes if kinds.get(c) != ("inclusion" if c.startswith("IC") else "exclusion")]
        focus = ex["suggested_focus"].split(" (")[0].strip()
        if not codes or bad or focus not in FOCUS_VALUES or not ex["human_explanation"].strip():
            raise ValueError(f"WORKED_EXAMPLES row {i}: invalid codes {bad or codes}, focus {focus!r} "
                             "or empty explanation.")
    return rows


def examples_block(examples: list[dict], variant: str) -> str:
    """Few-shot block: each example paper with the output the reviewer's labels imply."""
    parts = ["Worked examples screened by the human reviewer (title, abstract and keywords only), "
             "with the expected output:\n"]
    for i, ex in enumerate(examples, 1):
        codes = _example_codes(ex)
        out = {
            "matched_inclusion_rule_ids": [c for c in codes if c.startswith("IC")],
            "matched_exclusion_rule_ids": [c for c in codes if c.startswith("EC")],
        }
        if uses_focus(variant):
            out["primary_focus"] = ex["suggested_focus"].split(" (")[0].strip()
        out["insufficient_information"] = False
        out["rationale"] = ex["human_explanation"].strip()
        parts.append(
            f"Example {i} (reviewer decision: {ex['human_decision'].strip()}):\n"
            f"- title: {ex['title']}\n- abstract: {ex['abstract']}\n- keywords: {ex['keywords']}\n"
            f"Expected output: {json.dumps(out, ensure_ascii=False)}\n"
        )
    return "\n".join(parts)


def uses_focus(variant: str) -> bool:
    return variant in ("focus", "both")

SYSTEM_PROMPT = (
    "You are a strict SLR pre-evaluation assistant. "
    "You receive one paper and a list of inclusion/exclusion rules. "
    "Return only a JSON object with this exact schema: "
    '{"matched_inclusion_rule_ids": string[], "matched_exclusion_rule_ids": string[], '
    '"insufficient_information": boolean, "rationale": string}. '
    "Never include markdown and never add extra keys. "
    "Rule IDs must come only from the rules provided in the prompt."
)

SYSTEM_PROMPT_FOCUS = SYSTEM_PROMPT.replace(
    '"insufficient_information": boolean, "rationale": string}',
    '"primary_focus": string, "insufficient_information": boolean, "rationale": string}',
)


def system_prompt(variant: str) -> str:
    return SYSTEM_PROMPT_FOCUS if uses_focus(variant) else SYSTEM_PROMPT


def build_user_prompt(
    paper: Paper, rules: list[Rule], variant: str = "baseline", examples: list[dict] | None = None
) -> str:
    inclusion_lines = [
        f"- {rule.rule_id}: {rule.text}" for rule in rules if rule.rule_type == "inclusion"
    ]
    exclusion_lines = [
        f"- {rule.rule_id}: {rule.text}" for rule in rules if rule.rule_type == "exclusion"
    ]

    inclusion_block = "\n".join(inclusion_lines) if inclusion_lines else "- (none)"
    exclusion_block = "\n".join(exclusion_lines) if exclusion_lines else "- (none)"

    return (
        "Evaluate the following paper using the rules list.\n\n"
        "Paper:\n"
        f"- paper_id: {paper.paper_id}\n"
        f"- title: {paper.title}\n"
        f"- abstract: {paper.abstract}\n"
        f"- keywords: {paper.keywords}\n\n"
        "Inclusion Rules:\n"
        f"{inclusion_block}\n\n"
        "Exclusion Rules:\n"
        f"{exclusion_block}\n\n"
        + (GUIDANCE_BLOCK + "\n" if variant in ("guidance", "both") else "")
        + (FOCUS_BLOCK + "\n" if uses_focus(variant) else "")
        + (examples_block(examples, variant) + "\n" if examples else "")
        + "Decision semantics for matched rules:\n"
        "1) If any exclusion rule is matched, the paper is excluded.\n"
        "2) Otherwise, if one or more inclusion rules are matched, the paper is included.\n"
        "3) If information is insufficient to evaluate the rules, set insufficient_information=true.\n"
        "4) Do not output a final decision string; only output matched rule IDs and insufficient_information."
    )
