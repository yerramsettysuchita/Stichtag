"""Results audit over output rows and their traces (DECISIONS D53). Seven checks per case:
  invariants          budget, eligibility, caps, limits, peer ads, pending or failing secondary, cited records exist and
                      are dated by the cutoff (invariants.check_row, written independently of the engine);
  metrics_rederived   every decision metric rebuilt from the records the row itself cites;
  baseline_explained  every decision difference from the rules-path plan, computed live with the engine (D88; no file
                      is read), is explained by an agent judgment recorded in the trace;
  consistent          cases of one template with the same evidence pattern get the same funding pattern;
  text                the writer verifier: deciding ids and numbers, why money stays unallocated, no generic or
                      contradicting phrases, grounded numbers and ids;
  compliance_traced   in a judgment case, every funded ad was approved by decide_compliance in the trace;
  claims_traced       a detected claim was checked, and no funded pair rests on a contradicted claim's records.
A case is flagged for the critic if a check fails or it is in a review category: compliance judgment, a contradicted
claim, or a proposed test.
"""
import collections

from ..agent import claims
from . import facts, writer
from ..core import invariants
from ..core.ledger import requests
from ..agent.manifest import entry as manifest_entry
from ..core.pipeline import plan_case
from ..agent.spec import extract_spec

CHECKS = ("invariants", "metrics_rederived", "baseline_explained", "consistent", "text", "compliance_traced", "claims_traced")
METRIC_CHECKS = ("metric_recomputes", "status_consistent")


class LiveBaseline:
    """The rules-path plan of each case, computed with the engine when first asked (D88: no frozen file is read)."""

    def __init__(self):
        self._rows = {}

    def get(self, case_id):
        if case_id not in self._rows:
            self._rows[case_id] = plan_case(case_id)[0]
        return self._rows[case_id]


def load_baseline():
    return LiveBaseline()


def head(lines):
    return next((x for x in lines if x.get("type") == "case"), {})


def results(lines, tool):
    return [x.get("result") or {} for x in lines if x.get("type") == "tool" and x.get("tool") == tool]


def judgments(lines):
    """The judgments behind the row: the accepted plan's, else the fallback's."""
    ok = [r for r in results(lines, "plan_allocation") if r.get("status") == "OK"]
    return ok[-1].get("judgments", {}) if ok else head(lines).get("fallback_judgments") or {}


def decision(row):
    """The fields the plan decides (text excluded)."""
    allocs = sorted((a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"])) for a in row["allocations_json"])
    flags = sorted(str((c.get("comparison_id"), c.get("fits_budget"), c.get("fits_deadline"))) for c in row["comparisons_json"])
    return allocs, float(row["unallocated_budget_usd"]), flags


def explain_diff(case_id, row, lines, base):
    """None if the row's decision equals the baseline or a difference is explained, else the reason it is not."""
    if base is None or decision(row) == decision(base):
        return None
    if decision(row) == decision(plan_case(case_id)[0]):
        return None  # a logged rules change since the baseline (DECISIONS D30, D44)
    judged = judgments(lines)
    if judged and decision(row) == decision(plan_case(case_id, spec_overrides=judged)[0]):
        return None  # explained by the agent judgment recorded in the trace
    used = (head(lines).get("row_check") or {}).get("used")
    if used == "empty":
        return None  # the safest valid row after every other row failed its checks
    return f"decision differs from the baseline with no recorded judgment that explains it (judgments {judged})"


def blocked(m, req, spec):
    """A pair the caps or the minimum-outcome gate keep at $0 whatever its metrics."""
    scope, ad = m["scope"]["scope_id"], m["ad_variant_id"]
    limit, cap = invariants.limit_in_force(scope, ad, req["as_of"]), invariants.index()[scope][1].get("max_spend_usd")
    return bool(cap == 0 or (limit and (limit["remaining_capacity"] == 0 or limit["max_spend_usd"] == 0))
                or (spec.min_outcomes and (m["qualifying_outcomes"] or 0) < spec.min_outcomes))


def pattern(row, req, spec):
    """(evidence pattern, funding pattern) of a row: per metric, best primary value first for the objective."""
    sign = 1 if req["objective"] == "cost_per_outcome" else -1
    ms = sorted(row["decision_metrics_json"], key=lambda m: (m["primary"]["value"] is None, sign * (m["primary"]["value"] or 0)))
    funded = {(a["ad_variant_id"], a["scope"]["scope_id"]) for a in row["allocations_json"]}
    evidence = tuple((m["primary"]["status"], m["secondary"]["status"], m["secondary"].get("meets_limit"), blocked(m, req, spec),
                      req["objective"] == "net_value" and (m["primary"]["value"] or 0) <= 0) for m in ms)
    return evidence, tuple((m["ad_variant_id"], m["scope"]["scope_id"]) in funded for m in ms)


def consistency(rows):
    """{case_id: reason} for cases whose funding pattern differs from the majority of their (template, evidence) group."""
    groups = collections.defaultdict(list)
    for case_id, row in rows.items():
        req = requests()[case_id]
        spec = extract_spec(req)
        if manifest_entry(case_id) is None:  # judgment cases legitimately differ by creative
            evidence, treatment = pattern(row, req, spec)
            groups[(spec.template, evidence)].append((case_id, treatment))
    out = {}
    for (template, _), members in groups.items():
        common = collections.Counter(t for _, t in members).most_common(1)[0][0]
        out.update({c: f"{template}: funding pattern {t} differs from {common} for the same evidence pattern"
                    for c, t in members if t != common})
    return out


def audit_case(case_id, row, lines, base, inconsistent):
    """{check: None or reason} plus review categories for one case."""
    fails = invariants.check_row(row)
    res = {"invariants": "; ".join(f"{c}: {d}" for c, d in fails if c not in METRIC_CHECKS)[:300] or None,
           "metrics_rederived": "; ".join(f"{c}: {d}" for c, d in fails if c in METRIC_CHECKS)[:300] or None,
           "baseline_explained": explain_diff(case_id, row, lines, base),
           "consistent": inconsistent.get(case_id)}
    trace = {"claims": head(lines).get("claims"), "events": [{"tool": x["tool"], "result": x.get("result") or {}}
                                                            for x in lines if x.get("type") == "tool"],
             "fallback_judgments": head(lines).get("fallback_judgments")}
    try:
        problems = writer.verify(row, facts.build(case_id, row, trace))
    except Exception as exc:
        problems = [f"could not verify: {exc!r}"[:200]]
    res["text"] = "; ".join(problems[:4]) or None
    entry, funded = manifest_entry(case_id), {a["ad_variant_id"] for a in row["allocations_json"]}
    approved = [r.get("compliant_ads") for r in results(lines, "decide_compliance") if isinstance(r.get("compliant_ads"), list)]
    res["compliance_traced"] = None
    if entry is not None and "compliant_ads" in entry["unfilled"] and funded:
        if not approved or not funded <= set(approved[-1]):
            res["compliance_traced"] = f"funded {sorted(funded)} without a matching decide_compliance approval {approved[-1:] or 'none'}"
    checked = trace["claims"] or {}
    res["claims_traced"] = None
    if claims.detects(requests()[case_id]["question"]) and not checked:
        res["claims_traced"] = "a claim was detected but no claim check is in the trace"
    contradicted = [c for c in checked.get("claims") or [] if c.get("label") == "contradicted"]
    uncertain = any(r.get("uncertain_ads") for r in results(lines, "decide_compliance"))  # D61: split vision votes
    categories = (["compliance"] if entry is not None else []) + (["vision_uncertain"] if uncertain else []) + \
        (["claim_check"] if contradicted else []) + \
        (["proposed_test"] if any(c.get("status") == "proposed" for c in row["comparisons_json"]) else [])
    return res, categories


def audit(rows, traces_of, baseline):
    """{case_id: {"checks": {...}, "categories": [...], "flagged": bool}} for every row."""
    inconsistent = consistency(rows)
    out = {}
    for case_id, row in rows.items():
        res, categories = audit_case(case_id, row, traces_of(case_id), baseline.get(case_id), inconsistent)
        failed = [c for c in CHECKS if res[c]]
        out[case_id] = {"checks": res, "failed": failed, "categories": categories, "flagged": bool(failed or categories)}
    return out


def report(audits, title="Results audit"):
    """Markdown: pass counts per check, then every flagged case with its reasons."""
    n = len(audits)
    lines = [f"# {title}", "", f"{n} cases audited; {sum(a['flagged'] for a in audits.values())} flagged "
             f"({sum(bool(a['failed']) for a in audits.values())} with a failed check).", "",
             "| check | pass | fail |", "|---|---|---|"]
    lines += [f"| {c} | {sum(not a['checks'][c] for a in audits.values())} | {sum(bool(a['checks'][c]) for a in audits.values())} |"
              for c in CHECKS]
    cats = collections.Counter(c for a in audits.values() for c in a["categories"])
    lines += ["", "Review categories (sent to the critic even when every check passes): " +
              ", ".join(f"{k} {v}" for k, v in sorted(cats.items())), "", "## Flagged cases", ""]
    for case_id, a in audits.items():
        if a["flagged"]:
            reasons = [f"{c}: {a['checks'][c]}" for c in a["failed"]] + [f"review: {c}" for c in a["categories"]]
            lines.append(f"- **{case_id}**: " + " | ".join(reasons))
    return "\n".join(lines) + "\n"
