"""Per compliance group: decision agreement with the dev labels of the model judgment versus the rules path (D73).
Decision agreement: the engine's funded (ad, scope, amount) with the judgment equals the engine's plan given the label.
Development measurement only (reads the dev labels). Usage: python code/tools_dev/policy_by_group.py <compliance_eval.json>
"""
import json
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
from stichtag.core.pipeline import plan_case  # noqa: E402

LABELS = json.loads((CODE / "gold" / "compliance_dev_labels.json").read_text(encoding="utf-8"))["cases"]


def funded(case_id, judgment=None):
    over = None if judgment is None else ({"zero_requirement_metric": judgment} if isinstance(judgment, str) else {"compliant_ads": judgment})
    return sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in plan_case(case_id, spec_overrides=over)[0]["allocations_json"])


def main(path):
    results = json.loads(Path(path).read_text(encoding="utf-8"))
    table = {}
    for case_id, r in results.items():
        label = r["label"]
        truth = funded(case_id, label)
        model = funded(case_id, r["model"] if r["model"] is not None else [])  # no judgment: nothing gated is funded
        g = table.setdefault(r["group"], {"cases": 0, "model_set": 0, "model_decision": 0, "rules_decision": 0})
        g["cases"] += 1
        g["model_set"] += r["agree"]
        g["model_decision"] += model == truth
        g["rules_decision"] += funded(case_id) == truth
    for group, g in table.items():
        g["choose"] = "model" if g["model_decision"] >= g["rules_decision"] else "rules"
    print(json.dumps(table, indent=1))
    print("STICHTAG_COMPLIANCE_POLICY=" + ",".join(f"{k}={v['choose']}" for k, v in table.items()))


if __name__ == "__main__":
    main(sys.argv[1])
