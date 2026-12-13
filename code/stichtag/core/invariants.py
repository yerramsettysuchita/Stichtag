"""Invariants that must hold for every output row whatever the hidden answer is.

They are checked independently of engine.py: values are recomputed here from the raw tables and
the records the row itself cites. check_row() returns a list of (check, detail) failures."""
import re
from decimal import Decimal, ROUND_FLOOR

from .ledger import tables, requests
from ..agent.spec import extract_spec

CHECKS = ["budget_reconciles", "no_ineligible_scope", "no_peer_ad", "within_scope_cap", "within_ad_limit",
          "no_pending_or_unavailable_funded", "no_future_source_cited", "cited_source_exists",
          "metric_recomputes", "status_consistent"]
_INDEX = {}


def D(x):
    return x if isinstance(x, Decimal) else Decimal(str(x))


def r2(numerator, denominator=1, scale=1):
    """D22, recomputed independently: plain Python round(numerator / denominator * scale, 2)."""
    return round(float(numerator) / float(denominator) * scale, 2)


def index():
    """source_id -> (kind, row, date or None) for every record in the dataset."""
    if not _INDEX:
        t = tables()
        for kind, key, date_of in [("scope", "scope_id", None), ("ad", "ad_id", None),
                                   ("delivery", "delivery_id", lambda r: r["delivery_date"]),
                                   ("outcome", "report_id", lambda r: r["reported_on"]),
                                   ("secondary", "report_id", lambda r: r["reported_on"]),
                                   ("limit", "limit_id", lambda r: max(r["reported_on"], r["effective_on"])),
                                   ("ab", "comparison_id", lambda r: r["reported_on"]),
                                   ("segment", "segment_report_id", lambda r: r["reported_on"])]:
            table = {"scope": "case_scopes", "ad": "ads", "delivery": "delivery_report", "outcome": "outcome_reports",
                     "secondary": "secondary_reports", "limit": "ad_limits", "ab": "ab_tests",
                     "segment": "video_segment_metrics"}[kind]
            for r in t[table]:
                _INDEX[r[key]] = (kind, r, date_of(r) if date_of else None)
        for cid, req in requests().items():
            _INDEX[cid] = ("case", req, None)
            _INDEX[req["campaign_id"]] = ("campaign", None, None)
    return _INDEX


def limit_in_force(scope_id, ad_id, as_of):
    rows = [l for l in tables()["ad_limits"] if l["scope_id"] == scope_id and l["ad_id"] == ad_id
            and l["reported_on"] <= as_of and l["effective_on"] <= as_of]
    return max(rows, key=lambda l: (l["effective_on"], l["reported_on"])) if rows else None


def cited(row):
    ids = [r["source_id"] for r in row["evidence_refs_json"]]
    return ids + [c["comparison_id"] for c in row["comparisons_json"] if c.get("comparison_id")]


def recompute(m, row, req, spec, idx):
    """Rebuild one decision-metric row from the outcome/secondary reports the row cites."""
    ad, scope = m["ad_variant_id"], m["scope"]["scope_id"]
    mine = lambda kind, sid: idx[sid][0] == kind and idx[idx[sid][1]["delivery_id"]][1]["scope_id"] == scope \
        and idx[idx[sid][1]["delivery_id"]][1]["ad_id"] == ad
    outs = [idx[s][1] for s in cited(row) if s in idx and mine("outcome", s) and idx[s][1]["event"] == req["success_event"]]
    secs = [idx[s][1] for s in cited(row) if s in idx and mine("secondary", s) and idx[s][1]["metric"] == req["secondary_metric"]]
    problems = []
    spend = sum((D(idx[o["delivery_id"]][1]["spend_usd"]) for o in outs), Decimal(0))
    spend_f = sum(float(idx[o["delivery_id"]][1]["spend_usd"]) for o in outs)  # plain float sum (D22)
    if m["primary"]["status"] in ("confirmed", "projected"):
        n = sum(o["count"] for o in outs) if outs and all(o["count"] is not None for o in outs) else None
        if n is None or m.get("qualifying_outcomes", n) != n or D(m.get("spend_usd", spend)) != spend:
            problems.append(f"{ad}/{scope}: spend/outcomes {m.get('spend_usd')}/{m.get('qualifying_outcomes')} "
                            f"vs cited {spend}/{n}")
        elif m["primary"]["status"] == "confirmed":
            value = {"cost_per_outcome": lambda: r2(spend_f, n) if n else None,
                     "max_confirmed_outcomes": lambda: n,
                     "net_value": lambda: round(n * (float(spec.unit_values.get(ad) or req["outcome_value_usd"])
                                                     - float(req["incentive_cost_usd"] or 0)) - spend_f, 2)}[req["objective"]]()
            if value is None or D(m["primary"]["value"]) != D(value):
                problems.append(f"{ad}/{scope}: primary {m['primary']['value']} vs recomputed {value}")
        else:  # projected: floor(quote / historical spend x outcomes) from a cited signed quote
            notes = [idx[x][1]["reason"] for x in cited(row) if x in idx and idx[x][0] == "limit"
                     and idx[x][1]["scope_id"] == scope and idx[x][1]["ad_id"] == ad]
            quote = [re.search(r"\$(\d+(?:\.\d+)?) (?:total|booking)", t) for t in notes]
            quote = next((D(q[1]) for q in quote if q), None)
            if quote is None or n is None:
                problems.append(f"{ad}/{scope}: projection not backed by a cited signed quote")
            else:
                count = int((quote * n / spend).to_integral_value(rounding=ROUND_FLOOR))
                share = re.search(r"Contribution is \$(\d+(?:\.\d+)?)", " ".join(notes))
                value = count if not share else round(count * (float(share[1]) - float(req["incentive_cost_usd"] or 0))
                                                      - float(quote), 2)
                if D(m["primary"]["value"]) != D(value):
                    problems.append(f"{ad}/{scope}: projected {m['primary']['value']} vs recomputed {value}")
    s = m["secondary"]
    if s["status"] == "confirmed":
        num, den = sum(x["numerator"] for x in secs) if secs else None, sum(x["denominator"] for x in secs) if secs else None
        if not secs or None in (num, den) or not den or D(s["value"]) != D(r2(num, den, 100)):
            problems.append(f"{ad}/{scope}: secondary {s['value']} vs cited {num}/{den}")
    elif s["status"] == "pending" and not any(x["numerator"] is None for x in secs):
        problems.append(f"{ad}/{scope}: secondary pending but no pending report cited")
    elif s["status"] == "partial_window":
        c = spec.audit_cohort
        if not c or D(s["value"]) != D(r2(c.known + c.unresolved, c.denominator, 100)):
            problems.append(f"{ad}/{scope}: partial_window value not the stated worst case")
    return problems


def status_problems(m, req):
    p, s, out = m["primary"], m["secondary"], []
    if (p["status"] in ("confirmed", "projected")) != (p["value"] is not None):
        out.append(f"primary {p['status']} with value {p['value']}")
    if s["operator"] != req["secondary_operator"] or D(s["limit"]) != D(req["secondary_limit_pct"]):
        out.append("secondary operator/limit differ from the request")
    if s["status"] in ("pending", "unavailable") and (s["value"] is not None or s["meets_limit"] is not None):
        out.append(f"secondary {s['status']} but value/meets_limit set")
    if s["status"] == "confirmed":
        exact = Decimal(100) * s["numerator"] / s["denominator"] if s.get("denominator") else D(s["value"])
        expect = exact <= D(s["limit"]) if s["operator"] == "<=" else exact >= D(s["limit"])
        if s["meets_limit"] is not expect:
            out.append(f"meets_limit {s['meets_limit']} but {s['value']} {s['operator']} {s['limit']} is {expect}")
    return [f"{m['ad_variant_id']}/{m['scope']['scope_id']}: {x}" for x in out]


def check_row(row):
    """All invariants for one output row; returns [(check, detail), ...]."""
    idx, case_id = index(), row["case_id"]
    req = dict(requests()[case_id])
    spec, as_of, fails = extract_spec(req), req["as_of"], []
    add = lambda check, detail: fails.append((check, detail))
    total = sum((D(a["allocation_usd"]) for a in row["allocations_json"]), Decimal(0))
    if total + D(row["unallocated_budget_usd"]) != D(req["budget_usd"]):
        add("budget_reconciles", f"{total} + {row['unallocated_budget_usd']} != {req['budget_usd']}")
    metrics = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in row["decision_metrics_json"]}
    per_scope = {}
    for a in row["allocations_json"]:
        ad, scope_id, amount = a["ad_variant_id"], a["scope"]["scope_id"], D(a["allocation_usd"])
        scope = idx.get(scope_id, (None, {}))[1] or {}
        if scope.get("case_id") != case_id or scope.get("eligible") != 1:
            add("no_ineligible_scope", f"{ad}/{scope_id}")
        if (idx.get(ad, (None, {}))[1] or {}).get("ad_source") != "campaign":
            add("no_peer_ad", ad)
        per_scope[scope_id] = per_scope.get(scope_id, Decimal(0)) + amount
        limit = limit_in_force(scope_id, ad, as_of)
        if limit and (amount > D(limit["max_spend_usd"]) or (limit["remaining_capacity"] == 0 and amount > 0)):
            add("within_ad_limit", f"{ad}/{scope_id} {amount} > {limit['limit_id']} {limit['max_spend_usd']}")
        m = metrics.get((ad, scope_id))
        if m is None or m["primary"]["status"] in ("pending", "unavailable") or \
                m["secondary"]["status"] in ("pending", "unavailable") or m["secondary"]["meets_limit"] is not True:
            add("no_pending_or_unavailable_funded", f"{ad}/{scope_id}")
    for scope_id, amount in per_scope.items():
        cap = (idx.get(scope_id, (None, {}))[1] or {}).get("max_spend_usd")
        if cap is not None and amount > D(cap):
            add("within_scope_cap", f"{scope_id} {amount} > {cap}")
    for sid in cited(row):
        if sid not in idx:
            add("cited_source_exists", sid)
        elif idx[sid][2] is not None and idx[sid][2] > as_of:
            add("no_future_source_cited", f"{sid} dated {idx[sid][2]}")
    for m in row["decision_metrics_json"]:
        fails += [("metric_recomputes", p) for p in recompute(m, row, req, spec, idx)]
        fails += [("status_consistent", p) for p in status_problems(m, req)]
    return fails
