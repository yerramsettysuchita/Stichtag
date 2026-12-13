"""The agent's tool surface over one sealed ledger. Every tool takes and returns plain JSON values and appends
a trace event (tool, arguments, source_ids returned) so the evaluator can replay which evidence was used.
The rules pipeline reuses the engine rows computed inside the traced calls (self.entries, self.arms)."""
from decimal import Decimal
from functools import wraps

from ..core import engine, invariants
from . import manifest as compliance_manifest
from ..core.output import money, public_metric

ALLOCATION_CHECKS = ("budget_reconciles", "no_ineligible_scope", "no_peer_ad", "within_scope_cap", "within_ad_limit",
                     "no_pending_or_unavailable_funded")


def plain(value):
    """JSON view of an engine value: Decimals become numbers, internal '_' keys are dropped."""
    if isinstance(value, Decimal):
        return money(value)
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items() if not str(k).startswith("_")}
    if isinstance(value, (list, tuple, set)):
        return [plain(v) for v in value]
    return value.isoformat() if hasattr(value, "isoformat") else value


def manifest_entry(case_id):
    """The compliance-manifest entry for a request, built at runtime (stichtag/manifest.py, D45), or None."""
    return compliance_manifest.entry(case_id)


def _sources(obj, found):
    """Collect source_id / source_ids values from whatever a tool returned."""
    if isinstance(obj, dict):
        if isinstance(obj.get("source_id"), str):
            found.append(obj["source_id"])
        found.extend(obj.get("source_ids", []))
        for value in obj.values():
            if isinstance(value, (dict, list)):
                _sources(value, found)
    elif isinstance(obj, list):
        for value in obj:
            _sources(value, found)
    return list(dict.fromkeys(found))


def traced(fn):
    @wraps(fn)
    def wrapper(self, *args):
        result = fn(self, *args)
        self.trace.append({"step": len(self.trace) + 1, "tool": fn.__name__, "args": list(args),
                           "sources": _sources(result, [])})
        return result
    return wrapper


class Tools:
    def __init__(self, ledger, spec):
        self.ledger, self.spec, self.trace = ledger, spec, []
        self.entries, self.arms = {}, {}  # engine rows behind get_metrics / get_ab_test, for the rules pipeline

    @traced
    def get_brief(self):
        """The client's campaign brief (markdown text and source_id); read it first for goals and constraints."""
        return self.ledger.brief

    @traced
    def list_eligible_scopes(self):
        """Bookable scopes (market, audience, platform, spend cap); only these may get money or metrics."""
        return [s for s in self.ledger.scopes if s["eligible"] == 1]

    @traced
    def get_metrics(self, scope_id):
        """Decision-metric rows (spend, outcomes, primary and secondary with status and limit check) for each ad in one eligible scope; use before ranking or funding."""
        self.entries[scope_id] = rows = engine.scope_metrics(self.ledger, self.spec, scope_id)
        return [dict(public_metric(r), source_ids=r["_ev"]["source_ids"] + r["_ev"]["deliveries"]
                     + ([r["_limit_id"]] if "_limit_id" in r else [])) for r in rows]

    @traced
    def get_limits(self, scope_id, ad_id):
        """The ad-specific spend limit in force at the cutoff (amount, capacity, signed note) or null; use before sizing an allocation."""
        return plain(engine.current_limit(self.ledger.limits.get((scope_id, ad_id), [])))

    @traced
    def get_ab_test(self, comparison_id):
        """Per-arm pooled results of a completed A/B test (ads, deliveries, spend, outcomes, metrics, what changed); use to explain a past comparison."""
        self.arms[comparison_id] = arms = engine.arm_results(self.ledger, comparison_id)
        return plain({"source_id": comparison_id, "arms": arms,
                      "source_ids": [s for a in arms.values() for s in a["pool"]["source_ids"] + a["pool"]["deliveries"]]})

    @traced
    def get_video_segments(self, delivery_id):
        """Video segments that played for one delivery (window, playbacks, CTA clicks per 100); use to cite a timestamp."""
        return [dict(s, window=f"{engine.fmt_ms(s['segment_start_ms'])}–{engine.fmt_ms(s['segment_end_ms'])}",
                     cta_per_100=engine.cta_per_100(s)) for s in self.ledger.segments.get(delivery_id, [])]

    @traced
    def get_creative(self, ad_id):
        """One ad's copy, CTA, media paths and source (campaign or peer); use to judge or describe a creative."""
        ad = self.ledger.ads[ad_id]
        return {k: ad[k] for k in ("source_id", "brand", "ad_source", "ad_copy", "cta", "media")}

    @traced
    def get_compliance_evidence(self, case_id):
        """The compliance-manifest entry (group, rule, candidate ads, evidence ids, media, frames to inspect) or in_manifest false; use before funding a creative that must meet a rule."""
        if case_id != self.ledger.case_id:
            return {"case_id": case_id, "error": f"these tools are sealed to {self.ledger.case_id}"}
        entry = manifest_entry(case_id)
        if entry is None:
            return {"case_id": case_id, "in_manifest": False}
        return dict(entry, in_manifest=True, evidence_source_ids=[s for s in entry["evidence_source_ids"] if self._known(s)])

    @traced
    def propose_allocation(self, items):
        """Check items [{ad_variant_id, scope_id, allocation_usd}] against the allocation invariants, the request's rules and the compliance gate; returns {status: OK} or the exact violations."""
        budget = engine.D(self.ledger.request["budget_usd"])
        total = sum((engine.D(i["allocation_usd"]) for i in items), engine.ZERO)
        entries = {(e["ad_variant_id"], e["scope"]["scope_id"]): e for e in self._all_entries()}
        row = {"case_id": self.ledger.case_id, "unallocated_budget_usd": money(budget - total),
               "allocations_json": [{"ad_variant_id": i["ad_variant_id"], "scope": {"scope_id": i["scope_id"]},
                                     "allocation_usd": i["allocation_usd"]} for i in items],
               "decision_metrics_json": [public_metric(e) for e in entries.values()],
               "evidence_refs_json": [], "comparisons_json": []}
        found = [f"{check}: {detail}" for check, detail in invariants.check_row(row) if check in ALLOCATION_CHECKS]
        found += [f"within_budget: {money(total)} > budget {money(budget)}"] if total > budget else []
        found += self._request_rules(items, entries) + self._compliance(items)
        return {"status": "OK"} if not found else {"status": "violations", "violations": found}

    def comparison_ids(self):
        return sorted({r["comparison_id"] for r in self.ledger.ab_rows.values()}, key=engine.num_key)

    def _all_entries(self):
        eligible = [s["scope_id"] for s in self.ledger.scopes if s["eligible"] == 1]
        return [e for sid in eligible for e in self.entries.get(sid) or engine.scope_metrics(self.ledger, self.spec, sid)]

    def _known(self, source_id):
        """True if a record was available by this ledger's cutoff (the manifest is built at each request's as_of)."""
        kind_row_date = invariants.index().get(source_id)
        return kind_row_date is None or kind_row_date[2] is None or kind_row_date[2] <= self.ledger.as_of

    def _request_rules(self, items, entries):
        """The request's own funding rules: minimum confirmed outcomes (F03) and dated shared caps (F13)."""
        out = []
        for i in items:
            e = entries.get((i["ad_variant_id"], i["scope_id"]))
            if e and self.spec.min_outcomes and (e["qualifying_outcomes"] or 0) < self.spec.min_outcomes:
                out.append(f"min_outcomes: {i['ad_variant_id']}/{i['scope_id']} has {e['qualifying_outcomes']} < {self.spec.min_outcomes}")
        for cap in engine.shared_caps_in_force(self.spec, self.ledger.as_of):
            used = sum((engine.D(i["allocation_usd"]) for i in items if i["ad_variant_id"] in cap["ads"]), engine.ZERO)
            if used > cap["cap_usd"]:
                out.append(f"shared_cap: {', '.join(cap['ads'])} get {money(used)} > {money(cap['cap_usd'])}")
        return out

    def _compliance(self, items):
        """D15 gate: a manifest case needs its judgment before money moves; then only compliant ads may be funded."""
        entry, funded = manifest_entry(self.ledger.case_id), [i for i in items if engine.D(i["allocation_usd"]) > 0]
        if entry is None or not funded:
            return []
        missing = [f for f in entry["unfilled"] if getattr(self.spec, f, None) is None]
        if missing:
            return [f"compliance_unresolved: {', '.join(missing)} not decided ({entry['group']} judgment); rule: "
                    f"{entry['rule']} (see get_compliance_evidence)"]
        out = [f"compliance: {i['ad_variant_id']} is not in the compliant set {self.spec.compliant_ads}" for i in funded
               if self.spec.compliant_ads is not None and i["ad_variant_id"] not in self.spec.compliant_ads]
        metric = self.spec.zero_requirement_metric
        for i in funded if metric else []:
            for d in (d for d in self.ledger.deliveries if (d["ad_id"], d["scope_id"]) == (i["ad_variant_id"], i["scope_id"])):
                snap = engine.pick_snapshot(self.ledger.secondary.get(d["delivery_id"], {}).get(metric))
                if snap is None or snap["numerator"] != 0:
                    out.append(f"zero_requirement: {metric} for {d['delivery_id']} is "
                               f"{'missing' if snap is None else snap['numerator']}, not a settled 0")
        return out
