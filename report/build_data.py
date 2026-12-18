"""Build the JSON data behind report/index.html from data/<db> and results/full_run/<db>.

papers.json: one array per record [db, id, title, year, doc_type, status, final, reason, v1, v2, v3,
excl_rules, dup_of, matched_on, doi]. status: S screened, D duplicate inside the database, X duplicate of an
earlier database, N no abstract, P not a publication. v1..v3: i/e/m per model (screened only).
detail_<db>.json: {id: [abstract, keywords, [rationale1, rationale2, rationale3]]}, loaded on demand.
pilot.json: the 30 pilot papers with the three human labels and the final pipeline's votes.

Run: python report/build_data.py
"""
import csv
import json
import os
import sys

csv.field_size_limit(sys.maxsize)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "report", "data")
DBS = ["scopus", "acm", "ieee", "ev", "wos", "springer"]
PREFIX = {"SC": "scopus", "AC": "acm", "IE": "ieee", "EV": "ev", "WS": "wos", "SP": "springer"}
V = {"include": "i", "exclude": "e", "manual review": "m", "": ""}


def rows(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    os.makedirs(OUT, exist_ok=True)
    recs = []
    for db in DBS:
        d, r = f"{ROOT}/data/{db}", f"{ROOT}/results/full_run/{db}"
        meta = {m["paper_id"]: m for m in rows(f"{d}/metadata.csv")}
        models = [{x["paper_id"]: x for x in rows(f"{r}/results_model_{i}.csv")} for i in (1, 2, 3)]
        papers = {p["paper_id"]: p for p in rows(f"{d}/papers.csv")}
        for f in rows(f"{r}/final_screening.csv"):
            pid = f["paper_id"]
            m = meta.get(pid, {})
            reason = f["final_reason"]
            status = "N" if reason.startswith("no abstract") else "P" if reason.startswith("not a publication") else "S"
            votes = [V[f[f"model_{i}_decision"]] for i in (1, 2, 3)] if status == "S" else ["", "", ""]
            excl = set()
            for mm in models:
                x = mm.get(pid)
                if status == "S" and x and x["decision"] == "exclude":
                    excl |= {e.strip() for e in x["matched_exclusion_rule_ids"].replace(",", ";").split(";") if e.strip()}
            recs.append([db, pid, f["title"], m.get("year", ""), f["document_type"], status, f["final_decision"],
                         reason, *votes, ";".join(sorted(excl)), "", "", m.get("doi", "")])
        for x in rows(f"{d}/duplicates.csv"):
            other = PREFIX.get(x["duplicate_of"][:2], "")
            st = "D" if other == db else "X"
            recs.append([db, "", x["title"], x["year"], "", st, "exclude", "duplicate", "", "", "", "",
                         x["duplicate_of"], x["matched_on"], x["doi"]])
        detail = {}
        for pid, p in papers.items():
            detail[pid] = [p["abstract"], p["keywords"], [mm.get(pid, {}).get("rationale", "") for mm in models]]
        json.dump(detail, open(f"{OUT}/detail_{db}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    with open(f"{OUT}/papers.json", "w", encoding="utf-8") as f:
        f.write("[\n" + ",\n".join(json.dumps(x, ensure_ascii=False) for x in recs) + "\n]\n")

    kp, run = f"{ROOT}/data/kappa_pilot", f"{ROOT}/results/runs/2026-12-10_kappa-pilot_final-3model-majority_prompt-focus-scope-b"
    hum = [{x["paper_id"]: x for x in rows(f"{kp}/{n}.csv")} for n in
           ("human_reviewer_1", "human_reviewer_2", "human_reviewer_manzoni")]
    fin = {x["paper_id"]: x for x in rows(f"{run}/results_final.csv")}
    pilot = []
    for p in rows(f"{kp}/papers.csv"):
        pid, fx = p["paper_id"], fin.get(p["paper_id"], {})
        pilot.append([pid, p["title"], *[h[pid]["decision"][0] for h in hum],
                      *[V.get(fx.get(k, ""), "") for k in ("model_1_decision", "model_2_decision", "model_3_decision", "final_decision")]])
    json.dump(pilot, open(f"{OUT}/pilot.json", "w"), ensure_ascii=False)
    print(len(recs), "records,", len(pilot), "pilot papers")


if __name__ == "__main__":
    main()
