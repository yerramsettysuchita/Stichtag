"""The critic (DECISIONS D54): a second agent, same local text model, separate prompt (prompts/critic.md). It reviews
one plan with its facts, brief and evidence and returns approve, or objections each tied to a field and to a
source_id that exists in the facts. Objections without a valid field or record are dropped and counted. The critic
can never approve a row that fails the invariants or the schema: those failures become objections in code.
"""
import json

from ..core import counters, invariants
from ..quality import facts, writer
from . import llm
from ..core.ledger import build_ledger

FIELDS = ("compliant_ads", "zero_requirement_metric", "claims", "allocation", "proposed_test", "rationale",
          "creative_recommendations")


def hard_problems(row):
    """Invariant and schema failures: the critic may never approve a row that has any."""
    return [f"{check}: {detail}" for check, detail in invariants.check_row(row)] + writer.schema_problems(row)


def review(case_id, row, trace, calls):
    """{"verdict": "approve" | "object" | "error", "objections": [...], "dropped": n}."""
    f = facts.build(case_id, row, trace)
    plan = {"allocations": f["allocations"], "unallocated_usd": f["unallocated_usd"], "judgments": facts.judgments_of(trace)}
    text = {"rationale": row["rationale"], "creative_recommendations": row["creative_recommendations_json"],
            "comparisons": [{k: c.get(k) for k in ("status", "finding", "decision_rule", "estimated_cost_usd", "fits_budget",
                                                   "fits_deadline")} for c in row["comparisons_json"]]}
    brief = str((build_ledger(case_id).brief or {}).get("text", ""))[:1500]
    messages = [{"role": "system", "content": llm.prompt("critic")},
                {"role": "user", "content": f"PLAN: {json.dumps(plan, default=str)}\nTEXT: {json.dumps(text, ensure_ascii=False)}\n"
                 f"BRIEF: {brief}\nFACTS: {writer.prompt_facts(f)}"}]
    hard = [{"field": "allocation", "source_id": case_id, "objection": p, "suggestion": "replan"} for p in hard_problems(row)[:5]]
    try:
        value, _ = llm.chat_json(messages, trace=calls, purpose="critic")
    except Exception as exc:  # a failed review changes nothing, unless the row itself is invalid
        counters.record("critic", "fallback")
        return {"verdict": "object" if hard else "error", "objections": hard, "dropped": 0, "error": str(exc)[:200]}
    raw = (value or {}).get("objections")
    raw = raw if isinstance(raw, list) else []
    kept = [{k: str(o.get(k, ""))[:300] for k in ("field", "source_id", "objection", "suggestion")} for o in raw
            if isinstance(o, dict) and o.get("field") in FIELDS and o.get("source_id") in f["ids"]]
    counters.record("critic", "rejected_malformed" if value is None else "accepted")
    counters.record("critic", "rejected_grounding", len(raw) - len(kept))
    approve = (value or {}).get("verdict") == "approve" and not kept and not hard
    return {"verdict": "approve" if approve else "object", "objections": hard + kept, "dropped": len(raw) - len(kept)}


def settle(entry, first, second, trace):
    """D72: the critic settles two disagreeing compliance judgments from the rule, the candidates and both judgments.
    Its answer is limited to the candidates; if it fails, the first judgment (no ad funded) stands."""
    from .compliance import candidate_lines
    view = lambda j: [{k: d.get(k) for k in ("ad_id", "status", "complies", "reason", "questions", "checked_in_code") if k in d}
                      for d in j.get("decisions") or []]
    messages = [{"role": "system", "content": llm.prompt("critic_compliance")},
                {"role": "user", "content": f"RULE: {entry['rule']}\nCANDIDATES:\n" + "\n".join(candidate_lines(entry)) +
                 f"\nFIRST JUDGMENT (approved {first.get('compliant_ads')}): {json.dumps(view(first), default=str)[:6000]}"
                 f"\nSECOND JUDGMENT (approved {second.get('compliant_ads')}): {json.dumps(view(second), default=str)[:6000]}"}]
    try:
        from .vision_qa import GROUP_MODEL  # D76: the vision group's model settles its own disagreements
        value, _ = llm.chat_json(messages, trace=trace, purpose="compliance_tiebreak",
                                 model=GROUP_MODEL if entry["group"] == "vision" else None)
    except Exception as exc:
        counters.record("critic_settle", "fallback")
        return {"compliant_ads": first.get("compliant_ads") or [], "reason": f"critic failed ({str(exc)[:120]}); first kept"}
    ads = (value or {}).get("compliant_ads")
    ok = isinstance(ads, list) and all(a in entry["candidate_ad_ids"] for a in ads)
    counters.record("critic_settle", "accepted" if ok else "rejected_malformed")
    return {"compliant_ads": sorted(set(ads), key=lambda a: int(a[3:])) if ok else (first.get("compliant_ads") or []),
            "reason": str((value or {}).get("reason") or "")[:300]}
