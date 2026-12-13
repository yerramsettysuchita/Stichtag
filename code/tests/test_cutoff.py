"""Counterfactual cutoff test: replay 20 cases on every day around their as_of.

The decision (allocations, unallocated budget, metric values, statuses, meets_limit) may change from
day t to day t+1 only if some record becomes usable exactly on t+1: a report or limit is published,
a limit takes effect, a delivery happens, or a date stated in the question (shared cap, contribution
terms) arrives. Cases are those with a report or limit published within 3 days of as_of."""
import json
from datetime import date, timedelta

from stichtag.core.ledger import requests, tables
from stichtag.core.pipeline import plan_case
from stichtag.agent.spec import extract_spec

WINDOW = 3


def gating_dates(case_id):
    """Every date on which a record of this case becomes usable (raw tables, no ledger filtering)."""
    t, req = tables(), requests()[case_id]
    scopes = {s["scope_id"] for s in t["case_scopes"] if s["case_id"] == case_id}
    peers = {a["ad_id"] for a in t["ads"] if a["ad_source"] == "peer" and a["campaign_id"] == req["campaign_id"]}
    dels = [d for d in t["delivery_report"] if d["scope_id"] in scopes or d["ad_id"] in peers]
    ids, pairs = {d["delivery_id"] for d in dels}, {(d["scope_id"], d["ad_id"]) for d in dels}
    found = {d["delivery_date"] for d in dels}
    for table in ("outcome_reports", "secondary_reports", "ab_tests", "video_segment_metrics"):
        found |= {r["reported_on"] for r in t[table] if r["delivery_id"] in ids}
    for l in t["ad_limits"]:
        if (l["scope_id"], l["ad_id"]) in pairs:
            found |= {l["reported_on"], l["effective_on"]}
    spec = extract_spec(req)
    found |= {c.effective_on.isoformat() for c in spec.shared_caps}
    found |= {spec.terms_effective_on.isoformat()} if spec.terms_effective_on else set()
    return found


def near_cutoff(case_id):
    """True when a report or limit is published within WINDOW days of as_of."""
    t, req = tables(), requests()[case_id]
    cut = date.fromisoformat(req["as_of"])
    lo, hi = (cut - timedelta(days=WINDOW)).isoformat(), (cut + timedelta(days=WINDOW)).isoformat()
    scopes = {s["scope_id"] for s in t["case_scopes"] if s["case_id"] == case_id}
    ids = {d["delivery_id"] for d in t["delivery_report"] if d["scope_id"] in scopes}
    reports = [r["reported_on"] for table in ("outcome_reports", "secondary_reports") for r in t[table] if r["delivery_id"] in ids]
    limits = [l["reported_on"] for l in t["ad_limits"] if l["scope_id"] in scopes]
    return any(lo <= d <= hi for d in reports + limits)


def pick_cases(n=20):
    """Deterministic, template-diverse choice: round-robin over templates in case-number order."""
    by_template = {}
    for cid in sorted(requests(), key=lambda c: int(c.split("_")[1])):
        if near_cutoff(cid):
            by_template.setdefault(extract_spec(requests()[cid]).template, []).append(cid)
    picked, queues = [], [list(v) for _, v in sorted(by_template.items())]
    while len(picked) < n and any(queues):
        for q in queues:
            if q and len(picked) < n:
                picked.append(q.pop(0))
    return picked


def decision(case_id, as_of):
    row = plan_case(case_id, as_of=as_of)[0]
    metrics = sorted((m["ad_variant_id"], m["scope"]["scope_id"], m["primary"]["value"], m["primary"]["status"],
                      m["secondary"]["value"], m["secondary"]["status"], m["secondary"]["meets_limit"])
                     for m in row["decision_metrics_json"])
    allocs = sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in row["allocations_json"])
    return json.dumps([allocs, row["unallocated_budget_usd"], metrics], default=str)


def test_decision_changes_only_when_a_record_crosses_the_cutoff():
    cases = pick_cases()
    assert len(cases) == 20
    changes, violations = 0, []
    for cid in cases:
        cut, gates = date.fromisoformat(requests()[cid]["as_of"]), gating_dates(cid)
        days = [(cut + timedelta(days=k)).isoformat() for k in range(-WINDOW - 1, WINDOW + 1)]
        before = decision(cid, days[0])
        for prev, day in zip(days, days[1:]):
            after = decision(cid, day)
            if after != before:
                changes += 1
                if day not in gates:
                    violations.append(f"{cid}: decision changed on {day} (after {prev}) with no record crossing")
            before = after
    print(f"\ncounterfactual: {len(cases)} cases, {changes} decision changes, {len(violations)} off a crossing day")
    assert not violations, violations
    assert changes > 0, "no decision moved at all, so the test would be vacuous"
