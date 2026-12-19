from __future__ import annotations

from .models import Decision, FinalDecision, ModelDecision


def combine_decisions(*decisions: Decision) -> Decision:
    if 2 * decisions.count("exclude") >= len(decisions):
        return "exclude"
    if 2 * decisions.count("include") > len(decisions):
        return "include"
    return "manual review"


def build_final_decisions(
    *model_rows: list[ModelDecision],
) -> list[FinalDecision]:
    by_model = [{row.paper_id: row for row in rows} for rows in model_rows]
    all_ids = sorted({paper_id for rows in by_model for paper_id in rows})
    final_rows: list[FinalDecision] = []

    for paper_id in all_ids:
        rows = [by_id.get(paper_id) for by_id in by_model]
        decisions: list[Decision] = [row.decision if row else "manual review" for row in rows]
        title = next(row.title for row in rows if row is not None)

        final_rows.append(
            FinalDecision(
                paper_id=paper_id,
                title=title,
                model_decisions=decisions,
                final_decision=combine_decisions(*decisions),
            )
        )

    return final_rows
