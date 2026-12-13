"""Per-case fact sheet for the writer (DECISIONS D37), built only from tool results: the engine row, the
sealed ledger through the JSON tools, and the agent trace (claims, compliance). Every fact carries the
source_id behind it; `numbers` and `ids` are what the verifier allows the text to mention.
"""
import json
import re

from ..core import engine
from . import slots
from ..core.ledger import build_ledger
from ..agent.spec import extract_spec
from ..agent.tools import Tools

CREATIVE_ASK = re.compile(r"keep visible|carry over|survive a refresh|should stay|should remain|must be retained|retain|"
                          r"cite the (specific )?timestamp|creative edit|idea from the peer|new still|brief|what to preserve|"
                          r"what should .* see|single creative edit|next edit", re.I)


def numbers(text):
    return re.findall(r"\d+(?:\.\d+)?", re.sub(r"\b[a-z-]+_\d+\b", "", text))


def judgments_of(trace):
    """The judgments behind the row: the accepted plan's, or the ones the fallback reused (D47)."""
    plans = [e for e in (trace or {}).get("events", []) if e["tool"] == "plan_allocation" and e["result"].get("status") == "OK"]
    return plans[-1]["result"].get("judgments", {}) if plans else (trace or {}).get("fallback_judgments") or {}


def why_excluded(m, spec, tools, scopes):
    """The exact reason an eligible ad/scope pair got no money."""
    p, s, ad, sid = m["primary"], m["secondary"], m["ad_variant_id"], m["scope"]["scope_id"]
    if spec.compliant_ads is not None and ad not in spec.compliant_ads:
        return "non-compliant with the creative rule"
    if not engine.zero_ok(tools.ledger, m, spec.zero_requirement_metric):
        return f"fails the must-be-zero requirement on {spec.zero_requirement_metric}"
    if p["status"] == "pending":
        return "primary result still pending at the cutoff"
    if p["status"] == "unavailable" or p["value"] is None:
        return "no usable primary value at the cutoff (zero or missing outcomes)"
    if s["status"] in ("pending", "unavailable"):
        return f"{s['name']} is {s['status']} at the cutoff"
    if s["meets_limit"] is False:
        return f"fails the limit: {s['name']} {s['value']}% vs {s['operator']} {s['limit']}%"
    if s["meets_limit"] is None:
        return "limit check undetermined"
    if spec.min_outcomes and (m["qualifying_outcomes"] or 0) < spec.min_outcomes:
        return f"below the minimum of {spec.min_outcomes} confirmed outcomes"
    limit = tools.get_limits(sid, ad)
    if limit and engine.ad_cap(limit) == 0:
        return f"capped: ad limit {limit['limit_id']} allows $0"
    if scopes[sid]["max_spend_usd"] == 0:
        return f"capped: {sid} spend cap is $0"
    return "qualifies but ranked below the funded pairs; caps or budget were used first"


def capped_by(a, row, tools, scopes, left):
    limit = tools.get_limits(a["scope"]["scope_id"], a["ad_variant_id"])
    cap = engine.ad_cap(limit) if limit else None
    if cap is not None and engine.D(a["allocation_usd"]) == cap:
        return f"ad limit {limit['limit_id']} (${a['allocation_usd']})"
    scope_cap = scopes[a["scope"]["scope_id"]]["max_spend_usd"]
    used = sum(engine.D(b["allocation_usd"]) for b in row["allocations_json"] if b["scope"]["scope_id"] == a["scope"]["scope_id"])
    if scope_cap is not None and used == engine.D(scope_cap):
        return f"scope cap of {a['scope']['scope_id']} (${scope_cap:g})"
    return "the remaining budget" if left == 0 else "a shared cap or booking size"


def build(case_id, row, trace=None):
    ledger = build_ledger(case_id)
    spec = extract_spec(ledger.request).model_copy(update=judgments_of(trace))
    tools, req = Tools(ledger, spec), ledger.request
    scopes = {s["scope_id"]: s for s in ledger.scopes}
    funded = {(a["ad_variant_id"], a["scope"]["scope_id"]) for a in row["allocations_json"]}
    left = engine.D(row["unallocated_budget_usd"])
    region = lambda sid: scopes[sid]["region"]
    facts = {
        "request": {"source_id": case_id, "budget_usd": req["budget_usd"], "cutoff": req["as_of"], "objective": req["objective"],
                    "success_event": req["success_event"], "secondary_limit": f"{req['secondary_metric']} "
                    f"{req['secondary_operator']} {req['secondary_limit_pct']}%", "question": req["question"]},
        "asks_for": {"proposed_test": any(c["status"] == "proposed" for c in row["comparisons_json"]),
                     "creative_recommendation": bool(spec.wants_new_creative or spec.wants_timestamp or spec.wants_test
                                                     or CREATIVE_ASK.search(req["question"])),
                     "new_creative_brief": spec.wants_new_creative},
        "allocations": [{"ad": a["ad_variant_id"], "scope": a["scope"]["scope_id"], "region": region(a["scope"]["scope_id"]),
                         "usd": a["allocation_usd"], "amount_set_by": capped_by(a, row, tools, scopes, left)}
                        for a in row["allocations_json"]],
        "unallocated_usd": row["unallocated_budget_usd"],
        "metrics": [{"ad": m["ad_variant_id"], "scope": m["scope"]["scope_id"], "region": region(m["scope"]["scope_id"]),
                     "spend_usd": m["spend_usd"], "outcomes": m["qualifying_outcomes"],
                     "primary": {k: m["primary"][k] for k in ("name", "value", "status")},
                     "secondary": {k: m["secondary"].get(k) for k in ("name", "value", "status", "operator", "limit", "meets_limit")},
                     "funded": (m["ad_variant_id"], m["scope"]["scope_id"]) in funded,
                     "excluded_because": None if (m["ad_variant_id"], m["scope"]["scope_id"]) in funded
                     else why_excluded(m, spec, tools, scopes)} for m in row["decision_metrics_json"]],
        "ineligible_deliveries": [{"delivery": d["delivery_id"], "ad": d["ad_id"], "scope": d["scope_id"], "region": region(d["scope_id"]),
                                   "audience": f"{scopes[d['scope_id']]['device']} {scopes[d['scope_id']]['age_band']}",
                                   "reason": "ineligible scope: never funded and never a metric"}
                                  for d in ledger.deliveries if scopes[d["scope_id"]]["eligible"] != 1][:6],
        "ab_tests": [dict(c, arms_detail=tools.get_ab_test(c["comparison_id"])["arms"]) for c in row["comparisons_json"]
                     if c["status"] == "analyzed"],
        "proposed_tests": [c for c in row["comparisons_json"] if c["status"] == "proposed"],
        "segments": [dict(s, ad=d["ad_id"], delivery=d["delivery_id"]) for d in ledger.deliveries if d["scope_id"] in scopes
                     and scopes[d["scope_id"]]["eligible"] == 1 for s in tools.get_video_segments(d["delivery_id"])],
        "creatives": [tools.get_creative(a) for a in sorted({m["ad_variant_id"] for m in row["decision_metrics_json"]}, key=engine.num_key)],
        "claims": (trace or {}).get("claims"),
        "compliance": next((e["result"] for e in (trace or {}).get("events", []) if e["tool"] == "decide_compliance"), None),
        # (for vision cases the compliance result carries "media": what the vision model saw in each served frame)
        "evidence": row["evidence_refs_json"],
    }
    facts["slots"] = slots.table(facts, ledger)  # D58: the values the writer's {key} slots render to
    text = json.dumps(facts, ensure_ascii=False, default=str)
    facts["ids"] = sorted(set(re.findall(r"\b(?:case|scope|ad|delivery|outcome-report|secondary-report|ad-limit|ab-test|"
                                         r"video-segment|campaign)_\d+\b", text)))
    facts["case_ads"] = sorted({c["source_id"] for c in facts["creatives"]}, key=engine.num_key)
    # D50: a number only a contradicted claim states (not any record) may never be repeated by the writer
    records = dict(facts, request={k: v for k, v in facts["request"].items() if k != "question"}, claims=None)
    contradicted = " ".join(str(c.get("claim", "")) for c in ((trace or {}).get("claims") or {}).get("claims", [])
                            if isinstance(c, dict) and c.get("label") == "contradicted")
    facts["contradicted_numbers"] = sorted(set(numbers(contradicted)) - set(numbers(json.dumps(records, default=str))), key=float)
    facts["numbers"] = sorted(set(numbers(text)) - set(facts["contradicted_numbers"]), key=float)
    facts["timestamps"] = sorted(set(re.findall(r"\d\d:\d\d(?:\.\d+)?", text)))
    return facts
