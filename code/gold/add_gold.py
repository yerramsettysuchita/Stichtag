"""Append hand-derived gold cases to code/gold/extra_gold.json (no engine import)."""
import json
from pathlib import Path
PATH = Path(__file__).with_name("extra_gold.json")
def row(ad, scope, spend, n, p, ps, s, ss, meets):
    return {"ad_variant_id": ad, "scope": {"scope_id": scope}, "spend_usd": spend, "qualifying_outcomes": n,
            "primary": {"value": p, "status": ps}, "secondary": {"value": s, "status": ss, "meets_limit": meets}}
def add(case_id, template, blind, allocations, unallocated, metrics, extras=None, note=""):
    data = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else {"marking": "hand-derived", "cases": []}
    data["cases"] = [c for c in data["cases"] if c["case_id"] != case_id] + [{
        "case_id": case_id, "template": template, "hand_derived": True, "blind": blind,
        "allocations_json": [{"ad_variant_id": a, "scope": {"scope_id": s}, "allocation_usd": v} for a, s, v in allocations],
        "unallocated_budget_usd": unallocated, "decision_metrics_json": metrics, "extras": extras or {}, "note": note}]
    PATH.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
