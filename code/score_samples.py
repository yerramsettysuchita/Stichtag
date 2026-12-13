"""Score the rules pipeline against the 37 official worked samples, our hand-derived gold set and the
independent gold set (a separate subagent that never saw our rules or code).

Allocations, unallocated_budget_usd and every field of every decision_metrics_json row present in the
expected answer must match (numbers compared numerically). Prints the scores (official, gold, gold blind
only, independent, combined), per-field accuracy, per-template accuracy and every disagreement.
Exit code 1 only if an official sample fails (the gold sets are held-out reports).
Run from the repository root:  python code/score_samples.py
"""
import collections
import csv
import json
import sys
import tempfile
from pathlib import Path

from stichtag.core.ledger import DATASET
from stichtag.core.output import check_file, write_rows
from stichtag.core.pipeline import plan_case

GOLD = Path(__file__).resolve().parent / "gold"
FIELDS = ["allocations", "unallocated", "metric values", "statuses", "meets_limit", "other metric fields"]
GROUP = {"spend_usd": "metric values", "qualifying_outcomes": "metric values", "value": "metric values",
         "status": "statuses", "meets_limit": "meets_limit"}


def same(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < 1e-9
    return a == b


def compare(path, expected, got, tally=None):
    """Every field present in the expected object must match in ours; tally counts per field group."""
    diffs = []
    for key, value in expected.items():
        mine = got.get(key, "<missing>") if isinstance(got, dict) else "<missing>"
        if isinstance(value, dict):
            diffs += compare(f"{path}.{key}", value, mine, tally)
            continue
        ok = same(value, mine)
        if tally is not None and key not in ("ad_variant_id", "scope_id"):
            tally[GROUP.get(key, "other metric fields")].append(ok)
        if not ok:
            diffs.append(f"{path}.{key}: expected {value!r}, got {mine!r}")
    return diffs


def as_list(x):
    return json.loads(x) if isinstance(x, str) else x


def diff_case(expected, row, tally=None):
    tally = tally if tally is not None else collections.defaultdict(list)
    diffs = []
    key = lambda a: (a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"])
    want, have = sorted(map(key, as_list(expected["allocations_json"]))), sorted(map(key, row["allocations_json"]))
    tally["allocations"].append(want == have)
    if want != have:
        diffs.append(f"allocations: expected {want}, got {have}")
    ok = same(float(expected["unallocated_budget_usd"]), row["unallocated_budget_usd"])
    tally["unallocated"].append(ok)
    if not ok:
        diffs.append(f"unallocated: expected {expected['unallocated_budget_usd']}, got {row['unallocated_budget_usd']}")
    pair = lambda m: (m["ad_variant_id"], m["scope"]["scope_id"])
    exp_rows = {pair(m): m for m in as_list(expected["decision_metrics_json"])}
    our_rows = {pair(m): m for m in row["decision_metrics_json"]}
    for k in sorted(set(exp_rows) ^ set(our_rows)):
        diffs.append(f"metric row {k}: {'missing' if k in exp_rows else 'unexpected'}")
        tally["metric values"].append(False)
    for k in sorted(set(exp_rows) & set(our_rows)):
        diffs += compare(f"metric {k[0]}/{k[1]}", exp_rows[k], our_rows[k], tally)
    return diffs


def test_extras(gold_case, row):
    """Hand-derived proposed-test fields (F27) against ours."""
    want = gold_case["extras"].get("test")
    if not want:
        return []
    mine = next((c for c in row["comparisons_json"] if c["status"] == "proposed"), {})
    return [f"test.{k}: expected {v!r}, got {mine.get(k, '<missing>')!r}" for k, v in want.items()
            if k != "slot" and not same(v, mine.get(k))]


def score(label, cases):
    """cases: list of (case_id, template, expected, row). Prints accuracy tables, returns pass flags."""
    tally, passed = collections.defaultdict(list), {}
    for cid, template, expected, row in cases:
        passed[cid] = not diff_case(expected, row, tally)
    n = len(cases)
    print(f"\n== {label}: {sum(passed.values())}/{n} cases fully correct")
    for field in FIELDS:
        checks = tally[field]
        if checks:
            print(f"   {field:20} {sum(checks):4}/{len(checks):<4} {100 * sum(checks) / len(checks):6.1f}%")
    return passed


def independent():
    """The subagent's answers (code/gold/independent_gold.json), reshaped like the gold set."""
    data = json.loads((GOLD / "independent_gold.json").read_text(encoding="utf-8"))
    scoped = lambda m: dict({k: v for k, v in m.items() if k != "scope_id"}, scope={"scope_id": m["scope_id"]})
    return [{"case_id": c["case_id"], "allocations_json": [scoped(a) for a in c["allocations"]],
             "unallocated_budget_usd": c["unallocated_budget_usd"],
             "decision_metrics_json": [scoped(m) for m in c["decision_metrics"]]} for c in data["cases"]]


def main():
    with open(DATASET / "sample_output.csv", encoding="utf-8", newline="") as f:
        samples = list(csv.DictReader(f))
    sample_template = json.loads((GOLD / "sample_templates.json").read_text(encoding="utf-8"))["templates"]
    gold = json.loads((GOLD / "extra_gold.json").read_text(encoding="utf-8"))["cases"]

    official, rows = [], []
    for expected in samples:
        row = plan_case(expected["case_id"])[0]
        rows.append(row)
        official.append((expected["case_id"], sample_template.get(expected["case_id"], "?"), expected, row))
        diffs = diff_case(expected, row)
        print(f"{'PASS' if not diffs else 'FAIL'} {expected['case_id']}" + "".join(f"\n    {d}" for d in diffs))
    held_out = [(g["case_id"], g["template"], g, plan_case(g["case_id"])[0]) for g in gold]
    indep = [(i["case_id"], *(lambda r: (r[1].template, i, r[0]))(plan_case(i["case_id"]))) for i in independent()]

    passed_official = score("OFFICIAL SAMPLES", official)
    passed_gold = score("HAND-DERIVED GOLD SET", held_out)
    score("HAND-DERIVED GOLD SET, BLIND CASES ONLY", [c for c in held_out if c[2]["blind"]])
    passed_indep = score("INDEPENDENT GOLD (separate subagent, blind to our rules)", indep)
    score("COMBINED (official + hand-derived gold)", official + held_out)

    print("\n== PER-TEMPLATE (fully correct cases)")
    print(f"   {'template':32} {'official':>9} {'gold':>9} {'indep':>7}")
    templates = sorted({t for _, t, _, _ in official + held_out + indep})
    for t in templates:
        cell = lambda cases, passed: (lambda ids: f"{sum(passed[i] for i in ids)}/{len(ids)}" if ids else "-")(
            [cid for cid, tt, _, _ in cases if tt == t])
        print(f"   {t:32} {cell(official, passed_official):>9} {cell(held_out, passed_gold):>9} {cell(indep, passed_indep):>7}")

    print("\n== INDEPENDENT GOLD DISAGREEMENTS (subagent vs engine; see GOLD_DERIVATIONS.md for both derivations)")
    for cid, template, i, row in indep:
        for d in diff_case(i, row):
            print(f"{cid} [{template}] {d}")

    print("\n== GOLD DISAGREEMENTS (hand derivation vs engine)")
    for cid, template, g, row in held_out:
        diffs = diff_case(g, row) + test_extras(g, row)
        if diffs:
            print(f"{cid} [{template}] blind={g['blind']} note: {g['note'] or '-'}")
            print("    hand  :", [(a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in g["allocations_json"]],
                  "unallocated", g["unallocated_budget_usd"])
            print("    engine:", [(a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in row["allocations_json"]],
                  "unallocated", row["unallocated_budget_usd"])
            for d in diffs:
                print("      -", d)
            if "compliant_ads" in g["extras"]:  # diagnostic: supply the hand-made creative judgment
                again = plan_case(cid, spec_overrides={"compliant_ads": g["extras"]["compliant_ads"]})[0]
                rest = diff_case(g, again)
                print("    engine + hand-supplied compliant_ads:", "MATCHES the hand derivation" if not rest else rest)

    out = Path(tempfile.gettempdir()) / "stichtag_samples.csv"
    write_rows(out, rows)
    problems = check_file(out, [s["case_id"] for s in samples])
    print("\noutput contract check (official sample rows):", "OK" if not problems else problems)
    return 1 if not all(passed_official.values()) or problems else 0


if __name__ == "__main__":
    sys.exit(main())
