"""Score the kappa-pilot runs in results/runs against the three human reviewers.
Usage: python3 scripts/score_pilot.py > results/evaluations/<date>_<name>.md
Metrics: Include recall (true Includes kept), Exclude recall (true Excludes removed), kappa,
papers forwarded to filter 2, manual-review count, missed Includes.
AI label: include -> Include; exclude / manual review -> Exclude (agreed kappa mapping).
PAIR = two models, any exclude wins. MAJ3 = three models, same rule as src/consensus.py:
>= 2 excludes -> exclude, >= 2 includes -> include, otherwise manual review."""
import csv
import itertools
from pathlib import Path

repo = Path(__file__).resolve().parent.parent
pilot = repo / "data/kappa_pilot"


def load(path, col="decision"):
    with open(path, newline="") as f:
        return {r["paper_id"]: r[col].strip() for r in csv.DictReader(f)}


def kappa(a, b):
    ids = list(a)
    n = len(ids)
    po = sum(a[i] == b[i] for i in ids) / n
    pa = sum(a[i] == "Include" for i in ids) / n
    pb = sum(b[i] == "Include" for i in ids) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


humans = {
    "Manzoni": load(pilot / "human_reviewer_manzoni.csv"),
    "Reviewer1": load(pilot / "human_reviewer_1.csv"),
    "Reviewer2": load(pilot / "human_reviewer_2.csv"),
}
ids = sorted(humans["Manzoni"])
assert all(sorted(h) == ids for h in humans.values()), "reviewer paper sets differ"
votes = {p: sum(h[p] == "Include" for h in humans.values()) for p in ids}
refs = dict(humans)
refs["Majority"] = {p: "Include" if votes[p] >= 2 else "Exclude" for p in ids}
refs["AnyHuman"] = {p: "Include" if votes[p] >= 1 else "Exclude" for p in ids}

print("## Reviewers\n")
for x, y in itertools.combinations(humans, 2):
    agree = sum(humans[x][p] == humans[y][p] for p in ids)
    print(f"- {x} vs {y}: kappa {kappa(humans[x], humans[y]):.3f}, agreement {agree}/30")
print("\nIncludes per reviewer:", {k: sum(v == "Include" for v in h.values()) for k, h in humans.items()})
print("\nPapers with any Include vote:")
for p in ids:
    if votes[p]:
        print(f"- {p}: " + ", ".join(f"{k}={h[p]}" for k, h in humans.items()))


def metrics(ai, ref, mr):
    tp = sum(ref[p] == "Include" and ai[p] == "Include" for p in ids)
    fn = sum(ref[p] == "Include" and ai[p] != "Include" for p in ids)
    tn = sum(ref[p] == "Exclude" and ai[p] == "Exclude" for p in ids)
    fp = sum(ref[p] == "Exclude" and ai[p] == "Include" for p in ids)
    return dict(inc_recall=f"{tp}/{tp + fn}", exc_recall=f"{tn}/{tn + fp}",
                kappa=round(kappa(ref, ai), 2), fwd=tp + fp, mr=mr,
                missed=",".join(p for p in ids if ref[p] == "Include" and ai[p] != "Include"))


runs = {}
for d in sorted((repo / "results/runs").glob("2026-12-0[59]_kappa-pilot_*")):
    name = d.name.split("kappa-pilot_")[1]
    if "think" in name:
        continue
    name = name.replace("_prompt-", ":")
    raw = load(d / "results_model_1.csv")
    runs[name] = raw

configs = {}
for name, raw in runs.items():
    configs[name] = ({p: "Include" if raw[p] == "include" else "Exclude" for p in ids},
                     sum(raw[p] == "manual review" for p in ids))
variants = sorted({n.split(":")[1] for n in runs})
models = sorted({n.split(":")[0] for n in runs})
for v in variants:
    for a, b in itertools.combinations(models, 2):
        ra, rb = runs[f"{a}:{v}"], runs[f"{b}:{v}"]
        ai = {p: "Include" if ra[p] == rb[p] == "include" else "Exclude" for p in ids}
        mr = sum("manual review" in (ra[p], rb[p]) and "exclude" not in (ra[p], rb[p]) for p in ids)
        configs[f"PAIR {a}+{b}:{v}"] = (ai, mr)
    rs = [runs[f"{m}:{v}"] for m in models]
    maj = {p: "exclude" if sum(r[p] == "exclude" for r in rs) >= 2
           else "include" if sum(r[p] == "include" for r in rs) >= 2 else "manual review" for p in ids}
    configs[f"MAJ3:{v}"] = ({p: "Include" if maj[p] == "include" else "Exclude" for p in ids},
                            sum(maj[p] == "manual review" for p in ids))

for refname in ["Manzoni", "Majority", "AnyHuman"]:
    ref = refs[refname]
    print(f"\n## Reference: {refname} ({sum(v == 'Include' for v in ref.values())} Include)\n")
    print("| config | Include recall | Exclude recall | kappa | forwarded | manual | missed |")
    print("|---|---|---|---|---|---|---|")
    rows = [(n, metrics(ai, ref, mr)) for n, (ai, mr) in configs.items()]
    rows.sort(key=lambda r: (-int(r[1]["inc_recall"].split("/")[0]), -r[1]["kappa"]))
    for n, m in rows:
        print(f"| {n} | {m['inc_recall']} | {m['exc_recall']} | {m['kappa']} | {m['fwd']} | {m['mr']} | {m['missed']} |")
