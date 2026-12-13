"""Run every invariant (stichtag/invariants.py) on the pipeline output for all 500 scored requests
and the 37 official samples; print each failure with its case_id and check, then totals.
With --official it also audits the published sample_output.csv rows themselves.
Run from the repository root:  python code/check_invariants.py [--official]
"""
import collections
import csv
import json
import sys

from stichtag.core.invariants import CHECKS, check_row
from stichtag.core.ledger import DATASET
from stichtag.core.pipeline import plan_case


def case_ids(name):
    with open(DATASET / name, encoding="utf-8", newline="") as f:
        return [r["case_id"] for r in csv.DictReader(f)]


def run(label, rows):
    counts, failed_cases = collections.Counter(), set()
    for row in rows:
        for check, detail in check_row(row):
            counts[check] += 1
            failed_cases.add(row["case_id"])
            print(f"  FAIL {row['case_id']} {check}: {detail}")
    print(f"{label}: {len(rows)} rows, {sum(counts.values())} invariant failures in {len(failed_cases)} cases")
    for check in CHECKS:
        print(f"    {check:34} {counts[check]}")
    return sum(counts.values())


def main():
    total = run("SCORED (500)", [plan_case(c)[0] for c in case_ids("marketing_requests.csv")])
    total += run("SAMPLES (37)", [plan_case(c)[0] for c in case_ids("sample_marketing_requests.csv")])
    if "--official" in sys.argv:  # audit the published worked plans with the same checks (informational)
        with open(DATASET / "sample_output.csv", encoding="utf-8", newline="") as f:
            official = [{**r, **{k: json.loads(r[k]) for k in r if k.endswith("_json")}} for r in csv.DictReader(f)]
        run("PUBLISHED sample_output.csv (informational)", official)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
