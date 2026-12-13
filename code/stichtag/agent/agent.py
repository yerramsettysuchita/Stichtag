"""The planning agent (DECISIONS D31): one model-driven tool-calling loop per request.

The model chooses which tools to call; it may pass only judgments (compliant_ads, zero_requirement_metric)
to plan_allocation, which runs the engine and then propose_allocation (invariants plus compliance gate) and a
claim guard. Violations go back to the model verbatim. Hard caps: 8 tool calls, 3 plan attempts and 240 s of
model time per case; after that, or on any model failure, fallback_plan is used and the trace says fallback=true.
"""
import json
import os
import time

from . import claims, compliance, llm, spec_llm
from ..core import counters
from ..core.ledger import build_ledger
from ..core.pipeline import plan_case
from .spec import extract_spec
from .tools import Tools, manifest_entry

MAX_CALLS, MAX_PLANS, BUDGET_S = 8, 3, 240


def fn(name, description, properties=None, required=()):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": properties or {}, "required": list(required)}}}


TOOLS = [
    fn("extract_spec", "Read the request's stated numbers (grounded) and list which judgments are still open."),
    fn("check_claims", "Label each claim in the question as supported, contradicted or unverifiable, with sources."),
    fn("get_compliance_evidence", "The creative rule, candidate ads and evidence for this request, if a rule applies."),
    fn("decide_compliance", "Judge which candidate ads satisfy the creative rule (or which metric must be zero)."),
    fn("get_metrics", "Decision-metric rows for one eligible scope.", {"scope_id": {"type": "string"}}, ["scope_id"]),
    fn("plan_allocation", "Run the engine with your judgments and check the plan; returns the plan or exact violations.",
       {"compliant_ads": {"type": ["array", "null"], "items": {"type": "string"},
                          "description": "ad ids allowed by the creative rule, or null if no rule applies"},
        "zero_requirement_metric": {"type": ["string", "null"], "description": "metric that must be zero, or null"}}),
]


class Run:
    """State for one case: the sealed ledger and tools, the judgments seen so far, and the trace."""

    def __init__(self, case_id):
        self.case_id, self.ledger = case_id, build_ledger(case_id)
        self.spec = extract_spec(self.ledger.request)
        self.tools, self.events, self.llm_calls = Tools(self.ledger, self.spec), [], []
        self.claims, self.plans, self.row = None, 0, None

    def call(self, name, args):
        if name == "extract_spec":
            r = spec_llm.extract(self.ledger.request, self.spec, spec_llm.metrics_of(self.ledger), self.llm_calls)
            return {"template": self.spec.template, "open_judgments": self.spec.unfilled,
                    "claims_to_check": claims.detects(self.ledger.request["question"]),
                    "zero_requirement_metric": r["zero_requirement_metric"], "logged_disagreements": r["disagreements"],
                    "flags": r["flags"]}
        if name == "check_claims":
            self.claims = claims.check(self.ledger, self.spec.template, self.llm_calls)
            return self.claims
        if name == "get_compliance_evidence":
            e = self.tools.get_compliance_evidence(self.case_id)
            return {k: e.get(k) for k in ("in_manifest", "group", "rule", "candidate_ad_ids", "unfilled")}
        if name == "decide_compliance":
            return compliance.decide(self.case_id, spec_llm.metrics_of(self.ledger), self.llm_calls)
        if name == "get_metrics":
            return [{k: m[k] for k in ("ad_variant_id", "spend_usd", "qualifying_outcomes", "primary", "secondary")}
                    for m in self.tools.get_metrics(str(args.get("scope_id")))]
        if name == "plan_allocation":
            return self.plan(args.get("compliant_ads"), args.get("zero_requirement_metric"))
        return {"error": f"unknown tool {name}"}

    def plan(self, compliant_ads, zero_metric):
        """Engine plan with the model's judgments, then invariants, compliance gate and claim guard."""
        self.plans += 1
        overrides, problems, q = {}, [], self.ledger.request["question"]
        if self.claims is None and claims.detects(q):  # D46: the claim check is mandatory when a claim is detected
            self.claims = claims.check(self.ledger, self.spec.template, self.llm_calls)
            self.events.append({"tool": "check_claims", "args": {}, "result": self.claims, "forced": True})
        entry, approved = manifest_entry(self.case_id), latest(self.events, "decide_compliance").get("compliant_ads")
        if compliant_ads is None and entry is not None and "compliant_ads" in entry["unfilled"] and isinstance(approved, list):
            compliant_ads = list(approved)  # D66, P4: decide_compliance has answered; use its approvals, not "undecided"
            self.events.append({"tool": "note", "args": {}, "result": {"used_decide_compliance_approvals": approved}, "forced": True})
        if compliant_ads is not None and not (isinstance(compliant_ads, list) and all(isinstance(a, str) for a in compliant_ads)):
            problems.append("bad_arguments: compliant_ads must be a list of ad ids or null")
        elif compliant_ads is not None:
            if entry is None or "compliant_ads" not in entry["unfilled"]:
                problems.append("judgment_not_needed: no creative rule applies here; pass compliant_ads null")
            elif not set(compliant_ads) <= set(entry["candidate_ad_ids"]):
                problems.append(f"unknown_ads: {sorted(set(compliant_ads) - set(entry['candidate_ad_ids']))} are not candidates")
            elif not isinstance(approved, list):
                problems.append("compliance_not_decided: call decide_compliance before passing compliant_ads")
            elif not set(compliant_ads) <= set(approved):  # D49: the model may narrow the approved set, never widen it
                problems.append(f"not_approved: {sorted(set(compliant_ads) - set(approved))} were not approved by decide_compliance")
            else:
                overrides["compliant_ads"] = list(compliant_ads)
        if zero_metric is not None and not isinstance(zero_metric, str):
            problems.append("bad_arguments: zero_requirement_metric must be a metric name or null")
        elif zero_metric is not None:
            if spec_llm.zero_metric(zero_metric, q, spec_llm.metrics_of(self.ledger)) is None:
                problems.append(f"zero_requirement_rejected: {zero_metric} is not a metric the question requires to be zero")
            else:
                overrides["zero_requirement_metric"] = zero_metric
        row, spec, _ = plan_case(self.case_id, spec_overrides=overrides or None)
        checker = Tools(self.ledger, spec)
        items = [{"ad_variant_id": a["ad_variant_id"], "scope_id": a["scope"]["scope_id"], "allocation_usd": a["allocation_usd"]}
                 for a in row["allocations_json"]]
        verdict = checker.propose_allocation(items)
        problems += verdict.get("violations", []) + self.claim_guard(checker, items)
        if not problems:
            self.row = row
        return {"status": "OK" if not problems else "violations", "violations": problems, "allocations": items,
                "unallocated_usd": row["unallocated_budget_usd"], "judgments": overrides}

    def claim_guard(self, checker, items):
        """A contradicted claim's own records may never be among the records behind a funded pair."""
        bad = set((self.claims or {}).get("contradicted_record_ids", []))
        if not bad:
            return []
        funded = {(i["ad_variant_id"], i["scope_id"]) for i in items}
        used = {s for e in checker._all_entries() if (e["ad_variant_id"], e["scope"]["scope_id"]) in funded
                for s in e["_ev"]["source_ids"]}
        return [f"claim_driven: {s} backs a contradicted claim and a funded pair" for s in sorted(bad & used)]


def latest(events, tool):
    """The result of the latest call of a tool in this case's trace, or {}."""
    found = [e["result"] for e in events if e["tool"] == tool and isinstance(e.get("result"), dict)]
    return found[-1] if found else {}


def fallback_plan(case_id, events=()):
    """(row, judgments) when the agent has no accepted plan (D43). In a compliance case the judgment is reused
    from the trace; with none, the gated ads stay unfunded and their money stays unallocated (D47)."""
    entry = manifest_entry(case_id)
    if entry is None:
        return plan_case(case_id)[0], {}
    decided, over = latest(events, "decide_compliance"), {}
    if "compliant_ads" in entry["unfilled"]:
        ads = decided.get("compliant_ads")
        over["compliant_ads"] = ads if isinstance(ads, list) else []
    if "zero_requirement_metric" in entry["unfilled"]:
        ledger = build_ledger(case_id)
        metric = spec_llm.zero_metric(decided.get("zero_requirement_metric") or latest(events, "extract_spec").get(
            "zero_requirement_metric"), ledger.request["question"], spec_llm.metrics_of(ledger))
        over.update({"zero_requirement_metric": metric} if metric else {"compliant_ads": []})
    return plan_case(case_id, spec_overrides=over)[0], over


def parse_call(call):
    """(tool name, argument dict) from one tool call, tolerating a missing function or JSON-string arguments."""
    fn = call.get("function") if isinstance(call, dict) else None
    fn = fn if isinstance(fn, dict) else {}
    args = fn.get("arguments") or {}
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            args = {}
    return str(fn.get("name") or "<missing>"), args if isinstance(args, dict) else {}


def run_case(case_id, feedback=None):
    """Returns (row, trace). trace holds every tool call, every LLM call and the fallback status. feedback (from the
    critic, D54) is the previous judgments and the objections; the model re-checks them through the same tools."""
    if os.environ.get("STICHTAG_AGENT") == "off":  # D64: gate configuration without agent judgments
        row, judged = fallback_plan(case_id)
        return row, {"case_id": case_id, "fallback": True, "fallback_reason": "agent disabled by the gate (D64)",
                     "fallback_judgments": judged, "tool_calls": 0, "plan_attempts": 0, "seconds": 0.0, "claims": None,
                     "events": [], "llm_calls": []}
    run, start, reason = Run(case_id), time.time(), None
    llm.set_deadline(BUDGET_S)
    req = run.ledger.request
    messages = [{"role": "system", "content": llm.prompt("agent_system")},
                {"role": "user", "content": json.dumps({
                    "case_id": case_id, "cutoff": req["as_of"], "budget_usd": req["budget_usd"], "objective": req["objective"],
                    "success_event": req["success_event"], "secondary_limit": f"{req['secondary_metric']} {req['secondary_operator']} "
                    f"{req['secondary_limit_pct']}%", "question": req["question"]}, ensure_ascii=False)}]
    if feedback:
        messages.append({"role": "user", "content": "A reviewer objected to your previous plan. Re-check each objection with "
                         "the tools and change a judgment only if the cited record supports it:\n" + json.dumps(feedback, default=str)})
    nudged = False
    try:
        while run.row is None and reason is None:
            msg = llm.chat(messages, tools=TOOLS, trace=run.llm_calls, purpose="agent")
            messages.append({k: msg[k] for k in ("role", "content", "tool_calls") if k in msg})
            calls = msg.get("tool_calls") or []
            if not calls:
                if nudged:
                    reason = "model stopped without an accepted plan"
                    break
                nudged = True
                messages.append({"role": "user", "content": "You have no accepted plan yet. Call plan_allocation."})
                continue
            for c in calls:
                name, args = parse_call(c)
                if sum(not e.get("forced") for e in run.events) >= MAX_CALLS:
                    reason = f"tool-call cap ({MAX_CALLS}) reached without an accepted plan"
                    break
                try:  # one bad tool call (unknown tool, bad arguments, a failing stage) fails alone
                    result = run.call(name, args if isinstance(args, dict) else {})
                except Exception as exc:
                    result = {"error": f"{name} failed: {exc!r}"[:300]}
                bad = isinstance(result, dict) and "error" in result
                counters.record("agent_tool", "rejected_malformed" if bad else "accepted")
                run.events.append({"tool": name, "args": args, "result": result})
                shown = {k: v for k, v in result.items() if k != "media"} if isinstance(result, dict) else result
                messages.append({"role": "tool", "tool_name": name, "content": json.dumps(shown, default=str)[:6000]})
                if run.row is not None:
                    break
                if name == "plan_allocation" and run.plans >= MAX_PLANS:
                    reason = f"{MAX_PLANS} plan attempts rejected; last: {result.get('violations', result)}"
                    break
    except llm.BudgetExceeded:
        reason = f"time budget ({BUDGET_S} s) spent"
    except Exception as exc:  # a model or transport failure never blocks the case
        reason = f"agent error: {exc!r}"[:300]
    row, judged = (run.row, None) if run.row else fallback_plan(case_id, run.events)
    counters.record("agent_case", "fallback" if run.row is None else "accepted")
    return row, {"case_id": case_id, "fallback": run.row is None, "fallback_reason": reason if run.row is None else None,
                 "fallback_judgments": judged,
                 "tool_calls": len(run.events), "plan_attempts": run.plans, "seconds": round(time.time() - start, 1),
                 "claims": run.claims, "events": run.events, "llm_calls": run.llm_calls}
