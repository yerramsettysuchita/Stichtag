"""One request in, one output row out. Phase 1 is rules only: the wording of findings, creative
ideas and the rationale stays deterministic until the Phase 2 language model is added."""
from . import engine
from .ledger import build_ledger
from .output import money, public_metric
from ..agent.spec import extract_spec
from ..agent.tools import Tools


def plan_case(case_id, as_of=None, spec_overrides=None):
    """Returns (row, spec, trace) for one request. as_of is for tests and diagnostics only (counterfactual
    cutoffs). spec_overrides carries judgment fields: the agent's validated judgments in production (D42),
    or a hand-supplied field in diagnostics."""
    ledger = build_ledger(case_id, as_of)
    spec = extract_spec(ledger.request)
    if spec_overrides:
        spec = spec.model_copy(update=spec_overrides)
    tools = Tools(ledger, spec)
    tools.get_brief()
    scopes = tools.list_eligible_scopes()
    for s in scopes:
        tools.get_metrics(s["scope_id"])  # traced JSON view; the engine rows stay in tools.entries
    entries = sorted((e for rows in tools.entries.values() for e in rows), key=engine.display_order)
    if spec.booking_options:
        allocations, left = option_plan(ledger, spec, tools, scopes)
    else:
        allocations, left = engine.plan(ledger, spec, entries, tools.get_limits)
    comparisons = analyzed(tools) + proposed(ledger, spec, left)
    row = {"case_id": case_id,
           "allocations_json": [{"ad_variant_id": a["ad_id"], "scope": {"scope_id": a["scope_id"]},
                                 "allocation_usd": money(a["amount"])} for a in allocations],
           "unallocated_budget_usd": money(left),
           "decision_metrics_json": [public_metric(e) for e in entries],
           "creative_recommendations_json": [],
           "comparisons_json": comparisons,
           "evidence_refs_json": evidence(ledger, scopes, entries, allocations, comparisons),
           "rationale": rationale(ledger, entries, allocations, left)}
    return row, spec, tools.trace


def option_plan(ledger, spec, tools, scopes):
    """F21: fixed booking options, each line checked against the SQLite scope cap and current ad cap."""
    by_region, options = {s["region"]: s for s in scopes}, []
    for opt in spec.booking_options:
        lines, ok = [], True
        for line in opt.lines:
            scope = by_region.get(line.market)
            limit = tools.get_limits(scope["scope_id"], line.ad_id) if scope else None
            caps = [c for c in ((scope or {}).get("max_spend_usd"), engine.ad_cap(limit)) if c is not None]
            ok = ok and scope is not None and all(line.spend <= engine.D(c) for c in caps)
            lines.append(dict(line.model_dump(), scope_id=scope and scope["scope_id"]))
        if ok:
            options.append({"name": opt.name, "lines": lines, "overlaps": opt.overlaps})
    budget = engine.D(ledger.request["budget_usd"])
    best = engine.best_option_set(options, budget, ledger.request["secondary_limit_pct"], spec.market_rate_cap_pct)
    picks = [{"ad_id": l["ad_id"], "scope_id": l["scope_id"], "amount": l["spend"]} for o in (best or (0, []))[1]
             for l in o["lines"]]
    return picks, budget - sum((p["amount"] for p in picks), engine.ZERO)


def cents(x):
    """Metric text inside a finding: costs and rates as two decimals (D22 floats: 3.8 -> '3.80'), counts stay whole."""
    return f"{x:.2f}" if isinstance(x, float) else str(x)


def analyzed(tools):
    """Completed comparisons with per-arm pooled numbers (Phase 2 writes the narrative)."""
    out = []
    for cid in tools.comparison_ids():
        tools.get_ab_test(cid)  # traced JSON view; the engine arms stay in tools.arms
        arms = tools.arms[cid]
        if not arms:
            continue
        parts = []
        for arm_id, a in arms.items():
            p, s, ev = a["primary"], a["secondary"], a["pool"]
            parts.append(f"{arm_id} ({', '.join(a['ad_ids'])}, deliveries {', '.join(ev['deliveries'])}): spend "
                         f"${ev['spend']}, {ev['outcomes']} outcomes, {p['name']} {cents(p['value'])} ({p['status']}), "
                         f"{s['name']} {cents(s['value'])}% ({s['status']}, meets limit: {s['meets_limit']}).")
            if ev["excluded_deliveries"]:
                parts.append(f"Refill deliveries {', '.join(ev['excluded_deliveries'])} are not pooled into {arm_id}.")
        treatment = arms.get("arm_02") or next(iter(arms.values()))
        out.append({"status": "analyzed", "comparison_id": cid, "arms": list(arms),
                    "varied": [treatment["changed_element"]], "held_fixed": [treatment["held_fixed"]],
                    "isolates_single_change": engine.isolates_single_change(treatment["changed_element"]),
                    "finding": " ".join(parts)})
    return out


def proposed(ledger, spec, left):
    """Proposed-test skeleton; cost, budget and deadline checks when the request or a signed quote prices it."""
    if not spec.wants_test:
        return []
    req = ledger.request
    test = {"status": "proposed", "comparison_id": None, "arms": ["current creative", "single-element edit"],
            "varied": ["one creative element"], "held_fixed": ["audience", "placement", "offer", "CTA", "spend per arm"],
            "decision_rule": f"Switch if the edit improves {req['objective'].replace('_', ' ')} and "
                             f"{req['secondary_metric'].replace('_', ' ')} stays {req['secondary_operator']} "
                             f"{req['secondary_limit_pct']}% after both arms settle."}
    slots = [s for v in ledger.limits.values() for s in engine.test_slots(engine.current_limit(v)["reason"], ledger.as_of)]
    if spec.test_per_arm_usd is not None:
        budget_check = engine.test_budget(engine.test_cost(spec.test_per_arm_usd, spec.test_setup_fee_usd), left)
    elif slots:
        fits = [s for s in slots if spec.result_deadline is None or engine.fits_deadline(s, spec.result_deadline)]
        slot = max(fits or slots, key=lambda s: s["required_per_arm"])  # larger sample when several fit
        budget_check = engine.test_budget(engine.test_cost(slot.get("per_arm"), slot.get("setup", 0), total=slot.get("total")), left)
        test.update(sample_size_per_arm=slot["required_per_arm"],
                    result_date=engine.result_date(slot["start"], slot["required_per_arm"], slot["per_day"],
                                                   slot["review_days"]).isoformat())
        if spec.result_deadline:
            test["fits_deadline"] = engine.fits_deadline(slot, spec.result_deadline)
    else:
        return [test]
    test.update(estimated_cost_usd=money(budget_check["estimated_cost_usd"]),
                available_for_test_usd=money(budget_check["available_for_test_usd"]),
                fits_budget=budget_check["fits_budget"])
    return [test]


def evidence(ledger, scopes, entries, allocations, comparisons):
    """Citations for every record the plan relies on, deduplicated by source_id."""
    req, region = ledger.request, {s["scope_id"]: s["region"] for s in ledger.scopes}
    refs = [{"source_id": ledger.case_id, "detail": f"{req['objective']} on {req['success_event']}; budget "
             f"${req['budget_usd']}; cutoff {ledger.as_of}; {req['secondary_metric']} {req['secondary_operator']} "
             f"{req['secondary_limit_pct']}%."},
            {"source_id": ledger.brief["source_id"], "detail": f"Campaign brief {ledger.brief['file']}."}]
    for s in scopes:
        cap = "no scope cap" if s["max_spend_usd"] is None else f"spend cap ${money(s['max_spend_usd'])}"
        refs.append({"source_id": s["scope_id"], "detail": f"Eligible placement in {s['region']}, {cap}."})
    for e in entries:
        where = f"{e['ad_variant_id']} in {region[e['scope']['scope_id']]}"
        if "_limit_id" in e:  # every projection cites the signed quote it was computed from
            refs.append({"source_id": e["_limit_id"], "detail": f"{where}: signed quote ${money(e['quote_usd'])}, "
                         f"{e['projected_outcomes']} projected outcomes."})
        for snap in e["_ev"]["snapshots"]:
            if snap["status"] == "pending":
                detail = f"{where}: pending, expected {snap['settles_on']}."
            elif "event" in snap:
                detail = f"{where}: {snap['count']} {snap['event']} reported {snap['reported_on']}."
            else:
                detail = f"{where}: {snap['metric']} {snap['numerator']} of {snap['denominator']} over {snap['window_days']} days."
            refs.append({"source_id": snap["source_id"], "detail": detail})
    for a in allocations:
        if a.get("limit_id"):
            limit = engine.current_limit(ledger.limits[(a["scope_id"], a["ad_id"])])
            refs.append({"source_id": a["limit_id"], "detail": f"Limit in force ${money(limit['max_spend_usd'])}: {limit['reason']}"})
        for d in ledger.deliveries:
            if d["scope_id"] == a["scope_id"] and d["ad_id"] == a["ad_id"]:
                refs.append({"source_id": d["delivery_id"], "detail": f"{a['ad_id']} ran in {region[a['scope_id']]} on "
                             f"{d['delivery_date']} and spent ${money(d['spend_usd'])}."})
    refs += [{"source_id": c["comparison_id"], "detail": "Completed comparison used for the finding."}
             for c in comparisons if c["comparison_id"]]
    return list({r["source_id"]: r for r in refs}.values())


def rationale(ledger, entries, allocations, left):
    req, region = ledger.request, {s["scope_id"]: s["region"] for s in ledger.scopes}
    funded = "; ".join(f"{a['ad_id']} in {region[a['scope_id']]} ${money(a['amount'])}" for a in allocations) or "nothing"
    failing = sum(1 for e in entries if e["secondary"]["meets_limit"] is False)
    pending = sum(1 for e in entries if "pending" in (e["primary"]["status"], e["secondary"]["status"]))
    text = (f"Fund {funded} using evidence published by {ledger.as_of}; ${money(left)} stays unallocated. Placements "
            f"qualify only with a settled {req['secondary_metric'].replace('_', ' ')} {req['secondary_operator']} "
            f"{req['secondary_limit_pct']}%")
    text += f"; {failing} miss the limit" if failing else ""
    text += f"; {pending} are still pending" if pending else ""
    return text + "."
