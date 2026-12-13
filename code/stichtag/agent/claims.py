"""Claim check (DECISIONS D26, D35): the model labels each claim in the question as supported, contradicted or
unverifiable against an evidence pack built from the sealed ledger. Records the engine decides with are marked
of_record; funnel, dashboard, planning, provisional, ineligible-scope and peer rows are marked claim_record.
A label is kept only with valid citations; the claim_record ids behind a contradicted claim are returned so
plan_allocation can prove no contradicted claim drove the money.
"""
import re
from functools import lru_cache
from pathlib import Path

from ..core import counters, engine
from . import llm

# docs/CLAIMS.md at the repository root, or inside code/ when code.zip is extracted there (D87)
CLAIMS_MD = next((p for p in (Path(__file__).resolve().parents[3] / "docs" / "CLAIMS.md",
                              Path(__file__).resolve().parents[2] / "docs" / "CLAIMS.md") if p.exists()),
                 Path(__file__).resolve().parents[3] / "docs" / "CLAIMS.md")
# Claim detector (D46): one line per claim pattern in docs/CLAIMS.md. A match makes the claim check mandatory:
# plan_allocation runs it itself if the model has not.
DETECTOR = re.compile("|".join([
    r"deck|credits?\b|copied|brief cites",         # F01 deck and planning credits; sample claims
    r"which breakdown matters",                     # F05 a city total is not a scope
    r"and the final result disagree",               # F06 funnel count versus final result
    r"looks (stronger|better)|reference extract",   # F07 reference extract; F28 treatment looks better
    r"engagement target",                           # F08 peer engagement as a target
    r"disappointing",                               # F11 a zero that may not be settled
    r"dashboard|challenger result|readout",         # F22 dashboard export; F28 pooled dashboard arm
    r"what can the team credit|counts individual",  # F24 translation credit; sample claims
]), re.I)


def detects(question):
    return bool(DETECTOR.search(question))


@lru_cache(maxsize=None)
def guide(template):
    """The CLAIMS.md section for this template (or the principle alone); read once per process (D60)."""
    if not CLAIMS_MD.exists():  # docs/ must ship with the code; without it the model still gets the principle prompt
        return ""
    text = CLAIMS_MD.read_text(encoding="utf-8")
    sections = re.split(r"\n(?=## )", text)
    code = template.split("_")[0]
    hit = [s for s in sections if s.startswith("## ") and re.search(rf"\b{code}\b", s.splitlines()[0])]
    return (hit[0] if hit else sections[0])[:2500]


def evidence_pack(ledger):
    """[{source_id, role, ...}] for every outcome row, A/B test and named delivery visible at the cutoff."""
    eligible = {s["scope_id"] for s in ledger.scopes if s["eligible"] == 1}
    event, items = ledger.request["success_event"], []
    peers = {d["delivery_id"] for d in ledger.peer_deliveries}
    for d in ledger.deliveries + ledger.peer_deliveries:
        chosen = engine.pick_snapshot(ledger.outcomes.get(d["delivery_id"], {}).get(event))
        for ev, snaps in ledger.outcomes.get(d["delivery_id"], {}).items():
            for s in snaps:
                of_record = s is chosen and d["scope_id"] in eligible and d["delivery_id"] not in peers
                items.append({"source_id": s["source_id"], "role": "of_record" if of_record else "claim_record",
                              "ad": d["ad_id"], "delivery": d["delivery_id"], "scope": d["scope_id"],
                              "eligible_scope": d["scope_id"] in eligible, "peer": d["delivery_id"] in peers,
                              "stage": s.get("stage"), "event": ev, "count": s.get("count"),
                              "reported_on": s.get("reported_on"), "note": (s.get("measurement_definition") or "")[:110]})
    for cid in sorted({r["comparison_id"] for r in ledger.ab_rows.values()}):
        for arm_id, arm in engine.arm_results(ledger, cid).items():
            items.append({"source_id": cid, "role": "of_record", "arm": arm_id, "ads": arm["ad_ids"],
                          "pooled_deliveries": arm["pool"]["deliveries"], "refill_not_pooled": arm["pool"]["excluded_deliveries"],
                          "changed": arm["changed_element"][:260],
                          "single_change": engine.isolates_single_change(arm["changed_element"]),
                          "primary": arm["primary"]["value"], "secondary": arm["secondary"]["value"]})
    return items


def check(ledger, template, trace=None):
    """{"claims": [...], "contradicted_record_ids": [...]}; labels without valid citations become unverifiable."""
    pack = evidence_pack(ledger)
    roles = {i["source_id"]: i["role"] for i in pack}
    lines = [str({k: v for k, v in i.items() if v not in (None, "", [], False)}) for i in pack]
    messages = [{"role": "system", "content": llm.prompt("claim_check")},
                {"role": "user", "content": f"GUIDE:\n{guide(template)}\n\nEVIDENCE:\n" + "\n".join(lines)[:14000] +
                 f"\n\nQUESTION: {ledger.request['question']}"}]
    try:
        value, _ = llm.chat_json(messages, trace=trace, purpose="claim_check")
    except Exception as exc:  # the check fails alone: no labels, nothing contradicted, the reason is kept
        counters.record("claims", "fallback")
        return {"claims": [], "contradicted_record_ids": [], "error": f"claim check failed: {str(exc)[:200]}"}
    raw = (value or {}).get("claims")
    raw = raw if isinstance(raw, list) else []
    if value is None:
        counters.record("claims", "rejected_malformed")
    claims = []
    for c in raw:
        if not isinstance(c, dict) or c.get("label") not in ("supported", "contradicted", "unverifiable"):
            counters.record("claims", "rejected_malformed")
            continue
        ids = [s for s in (c.get("source_ids") if isinstance(c.get("source_ids"), list) else []) if isinstance(s, str) and s in roles]
        grounded = bool(ids) or c["label"] == "unverifiable"
        counters.record("claims", "accepted" if grounded else "rejected_grounding")
        claims.append({"claim": str(c.get("claim", ""))[:200], "label": c["label"] if ids else "unverifiable",
                       "source_ids": ids, "reason": str(c.get("reason", ""))[:300]})
    bad = sorted({s for c in claims if c["label"] == "contradicted" for s in c["source_ids"] if roles[s] == "claim_record"})
    return {"claims": claims, "contradicted_record_ids": bad}
