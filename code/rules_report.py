"""Run the rules-only pipeline on all 500 scored requests and report, by question template, how many
cases needed a spec field the rule-based extractor could not fill (the Phase 2 LLM workload).
Run from the repository root:  python code/rules_report.py [--out some/path.csv]
"""
import argparse
import collections
import csv
import json
from pathlib import Path

from stichtag.core.ledger import DATASET, build_ledger, check_sealed
from stichtag.core.output import check_file, write_rows
from stichtag.core.pipeline import plan_case


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", help="optional path for a rules-only CSV (never the submission output.csv)")
    args = parser.parse_args()
    with open(DATASET / "marketing_requests.csv", encoding="utf-8", newline="") as f:
        case_ids = [r["case_id"] for r in csv.DictReader(f)]

    rows, errors, unsealed = [], [], []
    stats = collections.defaultdict(lambda: {"cases": 0, "needing": 0, "fields": collections.Counter(), "examples": []})
    for cid in case_ids:
        if check_sealed(build_ledger(cid)):
            unsealed.append(cid)
        try:
            row, spec, _ = plan_case(cid)
        except Exception as exc:  # report, never hide, a crash
            errors.append(f"{cid}: {exc!r}")
            continue
        rows.append(row)
        s = stats[spec.template]
        s["cases"] += 1
        if spec.unfilled:
            s["needing"] += 1
            s["fields"].update(spec.unfilled)
            s["examples"] = (s["examples"] + [cid])[:2]

    print(f"{'template':34} {'cases':>5} {'need LLM':>8}  unfilled fields (examples)")
    for name in sorted(stats):
        s = stats[name]
        fields = ", ".join(f"{k} x{v}" for k, v in s["fields"].items()) or "-"
        print(f"{name:34} {s['cases']:5} {s['needing']:8}  {fields} {s['examples'] or ''}")
    needing = sum(s["needing"] for s in stats.values())
    print(f"\n{needing} of {len(case_ids)} cases need at least one field the rules could not fill.")

    gold_dir = Path(__file__).resolve().parent / "gold"
    sampled = set(json.loads((gold_dir / "sample_templates.json").read_text(encoding="utf-8"))["templates"].values())
    golden = {c["template"] for c in json.loads((gold_dir / "extra_gold.json").read_text(encoding="utf-8"))["cases"]}
    neither = {t: s["cases"] for t, s in stats.items() if t not in sampled | golden}
    strict = {t: s["cases"] for t, s in stats.items() if t not in golden}
    print(f"cases in templates with neither an official sample (semantic mapping) nor a gold case: "
          f"{sum(neither.values())} {sorted(neither) or ''}")
    print(f"strict view (samples share no template signature): cases in templates without a gold case: "
          f"{sum(strict.values())} across {len(strict)} templates")
    print(f"ran: {len(rows)}  crashed: {len(errors)}  unsealed ledgers: {len(unsealed)}")
    for e in errors:
        print("  ERROR", e)
    if args.out:
        write_rows(args.out, rows)
        print("rules-only CSV written to", args.out, "| contract check:", check_file(args.out, case_ids) or "OK")


if __name__ == "__main__":
    main()
