"""Diff a run against the frozen rules-only baseline (code/baselines/rules_baseline.csv), field by field.

Every changed case is printed with each changed field's old and new value. JSON lists are keyed by
identity (ad/scope pair, comparison, source) so a reordering is not reported as a change.
Run from the repository root:
    python code/compare_baseline.py               # runs the rules pipeline on all 500 requests now
    python code/compare_baseline.py new_run.csv   # or compares a CSV written earlier
    python code/compare_baseline.py part.csv --subset   # only the cases present in part.csv
Exit code 1 if anything changed.
"""
import csv
import json
import sys
import tempfile
from pathlib import Path

BASELINE = Path(__file__).resolve().parent / "baselines" / "rules_baseline.csv"


def item_key(item, index):
    """A stable name for one element of a JSON list."""
    if not isinstance(item, dict):
        return str(index)
    if "ad_variant_id" in item and isinstance(item.get("scope"), dict):
        return f"{item['ad_variant_id']}/{item['scope']['scope_id']}"
    for key in ("comparison_id", "source_id"):
        if item.get(key):
            return item[key]
    return f"{item.get('status') or item.get('ad_variant_id') or ''}#{index}"


def flatten(value, path, out):
    if isinstance(value, dict):
        for k, v in value.items():
            flatten(v, f"{path}.{k}", out)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            flatten(v, f"{path}[{item_key(v, i)}]", out)
    else:
        out[path] = value
    return out


def fields(row):
    """One case row as {field path: value}, parsing the *_json columns."""
    out = {}
    for col, text in row.items():
        parsed = json.loads(text) if col.endswith("_json") and isinstance(text, str) else text
        flatten(parsed, col, out)
    return out


def load(path):
    with open(path, encoding="utf-8", newline="") as f:
        return {r["case_id"]: r for r in csv.DictReader(f)}


def current_run():
    """Run the rules pipeline on every baseline case, serialized exactly as output.csv would be."""
    from stichtag.core.output import write_rows
    from stichtag.core.pipeline import plan_case
    path = Path(tempfile.mkdtemp(prefix="stichtag_run_")) / "current_run.csv"
    write_rows(path, [plan_case(case_id)[0] for case_id in load(BASELINE)])
    return load(path)


def main(argv):
    subset, args = "--subset" in argv, [a for a in argv[1:] if a != "--subset"]
    old = load(BASELINE)
    new = load(args[0]) if args else current_run()
    if subset:
        old = {c: r for c, r in old.items() if c in new}
    changed = 0
    for case_id in sorted(set(old) | set(new), key=lambda c: int(c.split("_")[1])):
        if case_id not in old or case_id not in new:
            print(f"{case_id}: {'missing from the new run' if case_id in old else 'new case'}")
            changed += 1
            continue
        a, b = fields(old[case_id]), fields(new[case_id])
        diffs = [(p, a.get(p, "<absent>"), b.get(p, "<absent>")) for p in sorted(set(a) | set(b))
                 if str(a.get(p, "<absent>")) != str(b.get(p, "<absent>"))]
        if diffs:
            changed += 1
            print(f"{case_id}: {len(diffs)} field(s) changed")
            for path, was, now in diffs:
                print(f"    {path}\n        old: {was!r}\n        new: {now!r}")
    print(f"\n{changed} of {len(old)} baseline cases changed")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
