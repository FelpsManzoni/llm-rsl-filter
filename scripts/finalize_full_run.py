"""Final filter-1 decision for one database: model consensus plus the deterministic exclusions.

    python -m scripts.finalize_full_run --corpus data/acm --run-dir output/acm_full \
        --output results/full_run/acm/final_screening.csv

Order of reasons (first that applies):
1. no abstract in the export -> exclude (listed in <corpus>/no_abstract.csv, never screened)
2. EC9 by document type: book, book chapter, PhD or master's thesis -> exclude, whatever the models said
3. otherwise the 2-of-3 model consensus (include / exclude / manual review)
"""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path

from scripts.corpus import write_csv

EC9_DOCUMENT_TYPES = {"book", "book chapter", "phdthesis", "mastersthesis", "dissertation", "dissertation/thesis",
                      "chapter", "reference work entry", "living reference work entry", "collection"}
COLUMNS = ["paper_id", "title", "document_type", "model_1_decision", "model_2_decision",
           "model_3_decision", "consensus_decision", "final_decision", "final_reason"]


def _read(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def finalize(corpus: Path, run_dir: Path) -> list[dict[str, str]]:
    doc_type = {r["paper_id"]: r.get("document_type", "") for r in _read(corpus / "metadata.csv")}
    no_abstract = {r["paper_id"]: r for r in _read(corpus / "no_abstract.csv")}
    not_publication = {r["paper_id"]: r for r in _read(corpus / "not_publication.csv")}
    results = {r["paper_id"]: r for r in _read(run_dir / "results_final.csv")}
    screened = [r["paper_id"] for r in _read(corpus / "papers.csv")]
    missing = [p for p in screened if p not in results]
    if missing:
        raise SystemExit(f"{len(missing)} screened papers have no result in {run_dir}, e.g. {missing[:3]}")

    rows = []
    for paper_id in sorted(set(screened) | set(no_abstract) | set(not_publication)):
        res = results.get(paper_id, {})
        dtype = doc_type.get(paper_id, "")
        if paper_id in no_abstract:
            final, reason = "exclude", "no abstract (not screened)"
        elif paper_id in not_publication:
            final, reason = "exclude", f"not a publication ({dtype}, not screened)"
        elif dtype.lower() in EC9_DOCUMENT_TYPES:
            final, reason = "exclude", f"EC9 by document type ({dtype})"
        else:
            final, reason = res["final_decision"], "model consensus"
        rows.append({
            "paper_id": paper_id,
            "title": res.get("title") or (no_abstract.get(paper_id) or not_publication.get(paper_id, {})).get("title", ""),
            "document_type": dtype,
            **{f"model_{n}_decision": res.get(f"model_{n}_decision", "") for n in (1, 2, 3)},
            "consensus_decision": res.get("final_decision", ""),
            "final_decision": final,
            "final_reason": reason,
        })
    return rows


def summary(rows: list[dict[str, str]], run_dir: Path) -> str:
    lines = [f"Papers: {len(rows)}"]
    lines += [f"- {reason}: {n}" for reason, n in Counter(r["final_reason"] for r in rows).most_common()]
    lines.append("Final decision: " + ", ".join(f"{d} {n}" for d, n in Counter(r["final_decision"] for r in rows).most_common()))
    consensus = [r for r in rows if r["final_reason"] == "model consensus"]
    lines.append("Consensus (screened, not EC9 by type): " + ", ".join(
        f"{d} {n}" for d, n in Counter(r["consensus_decision"] for r in consensus).most_common()))
    unanimous = sum(1 for r in consensus if len({r[f"model_{n}_decision"] for n in (1, 2, 3)}) == 1)
    lines.append(f"Unanimous among those: {unanimous}/{len(consensus)}")
    for n in (1, 2, 3):
        model_rows = _read(run_dir / f"results_model_{n}.csv")
        if model_rows:
            errors = sum(1 for r in model_rows if r["rationale"].startswith("LLM error"))
            invalid = sum(1 for r in model_rows if "[Invalid rule IDs ignored" in r["rationale"])
            decisions = Counter(r["decision"] for r in model_rows)
            lines.append(f"Model {n} ({model_rows[0]['model_name']}): " + ", ".join(
                f"{d} {c}" for d, c in decisions.most_common()) + f"; LLM errors {errors}; invalid rule IDs {invalid}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    rows = finalize(Path(args.corpus), Path(args.run_dir))
    write_csv(Path(args.output), COLUMNS, rows)
    print(summary(rows, Path(args.run_dir)))


if __name__ == "__main__":
    main()
