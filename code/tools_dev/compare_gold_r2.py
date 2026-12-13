"""Independent gold round 2 (DECISIONS D63): merge the three fresh subagents' answers into
code/gold/independent_gold_r2.json and compare them with each other and with the engine.
Engine = the rules plan; in a creative-judgment case, the rules plan given the development compliance label (this is
an offline comparison, never runtime). Decision = allocations and unallocated budget; metrics are compared per row.
Also tallies the status votes (step 10): majority of three per metric part, against the engine.
Run from the repository root:  python -X utf8 code/tools_dev/compare_gold_r2.py <folder with agent_A/B/C.json>
"""
import collections
import json
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
from stichtag.agent.manifest import entry  # noqa: E402
from stichtag.core.pipeline import plan_case  # noqa: E402

LABELS = json.loads((CODE / "gold" / "compliance_dev_labels.json").read_text(encoding="utf-8"))["cases"]


def label_of(case_id):
    lab = LABELS.get(case_id) if isinstance(LABELS, dict) else next((x for x in LABELS if x["case_id"] == case_id), None)
    return lab


def engine_row(case_id):
    e, over = entry(case_id), {}
    lab = label_of(case_id)
    if e is not None and lab is not None:
        value = lab.get("label", lab.get("compliant_ads")) if isinstance(lab, dict) else lab
        over = {"zero_requirement_metric": value} if isinstance(value, str) else {"compliant_ads": value}
    return plan_case(case_id, spec_overrides=over or None)[0]


def decision(row):
    allocs = sorted((a["ad_variant_id"], a["scope"]["scope_id"], round(float(a["allocation_usd"]), 2)) for a in row["allocations_json"])
    return allocs, round(float(row["unallocated_budget_usd"]), 2)


def metrics(row):
    out = {}
    for m in row.get("decision_metrics_json") or []:
        key = (m["ad_variant_id"], m["scope"]["scope_id"])
        p, s = m.get("primary") or {}, m.get("secondary") or {}
        out[key] = (p.get("value"), p.get("status"), s.get("value"), s.get("status"), s.get("meets_limit"))
    return out


def main(folder):
    agents = {a: json.loads((Path(folder) / f"agent_{a}.json").read_text(encoding="utf-8")) for a in "ABC"}
    by_case = collections.defaultdict(dict)
    for a, data in agents.items():
        for c in data["cases"]:
            by_case[c["case_id"]][a] = c
    bug, ambiguous, agree_engine, metric_notes = [], [], [], []
    for case_id, answers in sorted(by_case.items(), key=lambda x: int(x[0].split("_")[1])):
        eng = engine_row(case_id)
        (x, ax), (y, ay) = list(answers.items())[:2]
        same = decision(ax) == decision(ay)
        if not same:
            ambiguous.append((case_id, {x: decision(ax), y: decision(ay)}, decision(eng)))
        elif decision(ax) != decision(eng):
            bug.append((case_id, decision(ax), decision(eng), [ax.get("notes"), ay.get("notes")]))
        else:
            agree_engine.append(case_id)
        em, mx, my = metrics(eng), metrics(ax), metrics(ay)
        for key in sorted(set(em) | set(mx) | set(my)):
            if mx.get(key) == my.get(key) and mx.get(key) != em.get(key) and key in mx:
                metric_notes.append((case_id, key, mx.get(key), em.get(key)))
    votes = collections.defaultdict(list)
    for data in agents.values():
        for v in data["status_votes"]:
            votes[(v["case_id"], v["ad_variant_id"], v["scope_id"], v["part"])].append(v["status"])
    status_diff = []
    for (case_id, ad, scope, part), vs in sorted(votes.items()):
        top, n = collections.Counter(vs).most_common(1)[0]
        m = next(m for m in plan_case(case_id)[0]["decision_metrics_json"] if (m["ad_variant_id"], m["scope"]["scope_id"]) == (ad, scope))
        if n >= 2 and top != m[part]["status"]:
            status_diff.append((case_id, ad, scope, part, vs, m[part]["status"]))
    gold = {"marking": "independent gold round 2: three fresh subagents, each case solved by two; development use only",
            "cases": [{"case_id": c, "answers": a} for c, a in sorted(by_case.items())],
            "status_votes": [{"case_id": k[0], "ad_variant_id": k[1], "scope_id": k[2], "part": k[3], "votes": v} for k, v in votes.items()]}
    (CODE / "gold" / "independent_gold_r2.json").write_text(json.dumps(gold, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"cases: {len(by_case)}; both agents agree with the engine: {len(agree_engine)}; "
          f"agents agree with each other but not the engine: {len(bug)}; agents disagree with each other: {len(ambiguous)}")
    for c, d, e, notes in bug:
        print(f"  BUG? {c}: agents {d} | engine {e}\n        notes: {notes}")
    for c, ds, e in ambiguous:
        print(f"  AMBIGUOUS {c}: {ds} | engine {e}")
    print(f"metric rows where both agents agree but the engine differs: {len(metric_notes)}")
    for n in metric_notes[:30]:
        print("  METRIC", n)
    print(f"status rows voted: {len(votes)}; majority differs from the engine: {len(status_diff)}")
    for d in status_diff:
        print("  STATUS", d)


if __name__ == "__main__":
    main(sys.argv[1])
