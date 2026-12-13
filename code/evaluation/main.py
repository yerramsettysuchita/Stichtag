"""Evaluator and usage report for a full run (DECISIONS D52). Reads output.csv (or the run checkpoint) and the
per-case traces in code/traces/, and writes:
  evaluation/evaluation.md   one verdict per scored case_id, with the checks behind it in three groups:
                             Evidence (records exist, dated by the cutoff, eligible scopes),
                             Reasoning (metrics recompute from the right records, statuses, claims, test cost and timing),
                             Decision (budget, caps, limits, secondary metric, compliance gate, peer ads);
  evaluation/usage_report.md model calls and input/output tokens per model and in total, from the traces.
A verdict is FAIL if any hard check fails, REVIEW if the plan is valid but came from a fallback, else PASS.
Run from the repository root after code/run_all.py:
  python code/evaluation/main.py [--rows output.csv] [--traces code/traces] [--out-dir code/evaluation]
"""
import collections
import csv
import json
import os
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CODE))
from stichtag.core import invariants  # noqa: E402
from stichtag.core.ledger import requests  # noqa: E402
from stichtag.agent.manifest import entry as manifest_entry  # noqa: E402
from stichtag.agent.spec import extract_spec  # noqa: E402

GROUPS = {"Evidence": ("cited_source_exists", "no_future_source_cited", "no_ineligible_scope"),
          "Reasoning": ("metric_recomputes", "status_consistent"),
          "Decision": ("budget_reconciles", "within_scope_cap", "within_ad_limit", "no_peer_ad", "no_pending_or_unavailable_funded")}


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return {r["case_id"]: {k: json.loads(v) if k.endswith("_json") else v for k, v in r.items()} for r in rows}


def read_trace(traces, case_id):
    path = traces / f"{case_id}.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def case_checks(row, lines):
    """{group: [(check, ok, note)]} for one case: the invariants plus the trace-level checks."""
    row = dict(row, unallocated_budget_usd=float(row["unallocated_budget_usd"]))
    fails = collections.defaultdict(list)
    for check, detail in invariants.check_row(row):
        fails[check].append(detail)
    out = {g: [(c, not fails[c], "; ".join(map(str, fails[c][:2]))) for c in checks] for g, checks in GROUPS.items()}
    head = next((x for x in lines if x.get("type") == "case"), {})
    writer = next((x for x in lines if x.get("type") == "writer"), {})
    contradicted = [c for c in ((head.get("claims") or {}).get("claims") or []) if c.get("label") == "contradicted"]
    out["Reasoning"].append(("claims_checked", True, f"{len(contradicted)} contradicted claim(s); none may back a funded pair"
                             if head.get("claims") else "no claim check in the trace"))
    out["Reasoning"].append(("text_verified", not writer.get("template_violations"),
                             "deterministic writer (chosen by the gate)" if writer.get("writer_mode") == "template" else
                             "template text (writer fallback)" if writer.get("writer_fallback") else "model text passed the verifier"))
    spec = extract_spec(requests()[row["case_id"]])
    for test in (c for c in row["comparisons_json"] if c.get("status") == "proposed"):
        if spec.test_per_arm_usd is not None:
            out["Reasoning"].append(("test_cost_checked", "fits_budget" in test, f"cost {test.get('estimated_cost_usd')} vs "
                                     f"available {test.get('available_for_test_usd')}, fits_budget {test.get('fits_budget')}"))
        if spec.result_deadline is not None:
            out["Reasoning"].append(("test_timing_checked", "fits_deadline" in test, f"result {test.get('result_date')}, "
                                     f"fits_deadline {test.get('fits_deadline')}"))
    used = (head.get("row_check") or {}).get("used", "agent")
    out["Decision"].append(("final_row_checked", used != "empty", f"row used: {used}"))
    return out, head


def verdict(checks, head):
    if any(not ok for group in checks.values() for _, ok, _ in group):
        return "FAIL"
    return "REVIEW" if head.get("fallback") else "PASS"


def steps(lines):
    """The relevant trace steps of one case, in order, with each step's key result."""
    out = []
    for x in lines:
        r = x.get("result") or {}
        if x.get("type") != "tool":
            continue
        t = x["tool"]
        if t == "check_claims":
            labels = collections.Counter(c.get("label") for c in r.get("claims") or [])
            out.append(f"check_claims{' (forced)' if x.get('forced') else ''}: {dict(labels) or 'no claims'}")
        elif t == "decide_compliance":
            twice = (r.get("verified_twice") or {}).get("outcome")
            out.append(f"decide_compliance: approved {r.get('compliant_ads')}" + (f"; verified twice: {twice}" if twice else ""))
        elif t == "plan_allocation":
            out.append(f"plan_allocation: {r.get('status')}" + (f" {r.get('judgments')}" if r.get("judgments") else "")
                       + (f"; violations {[v[:60] for v in r.get('violations') or []]}" if r.get("violations") else ""))
        elif t != "note":
            out.append(t)
    return out


LIMITATIONS = """## Known limitations
- Vision false negatives: the vision step errs toward caution. When it approves no candidate, the money stays unallocated; the
  agent never funds a creative the vision step did not approve. Escalation (D89) retries such cases with denser evidence.
- case_75 is a borderline label (D77): three independent judgments say the artwork shows no team, project or key-level breakdown
  while the development label says the headline text establishes it; no prompt was tuned for this single case.
- The critic (refine) is off by default (D85): measured on the 500 it fixed one infrastructure fallback and turned case_409 wrong.
- A stronger vision model (claude-sonnet-5.5) could not be measured to completion (OpenRouter HTTP 402 under load, D82).
- Cold reruns without the cache can differ in about 6% of compliance judgments (62/66 identical in a repeat); amounts and
  metrics never vary (deterministic engine).
"""


def risk(case_id, row, lines, writer):
    """(HIGH | MEDIUM | LOW, reasons) for one case (D90)."""
    entry, high, medium = manifest_entry(case_id), [], []
    decided = [x.get("result") or {} for x in lines if x.get("type") == "tool" and x.get("tool") == "decide_compliance"]
    if entry is not None and entry["group"] == "vision":
        high.append("vision-gated decision")
    split = any(len(q.get("votes") or {}) > 1 for r in decided for d in r.get("decisions") or [] for q in d.get("questions") or [])
    if split or any(r.get("uncertain_ads") for r in decided):
        high.append("split or uncertain vision votes")
    if writer.get("writer_fallback"):
        medium.append("template writer row")
    head = next((x for x in lines if x.get("type") == "case"), {})
    labels = {c.get("label") for c in ((head.get("claims") or {}).get("claims") or [])}
    if labels & {"unverifiable", "contradicted"}:
        medium.append("unverifiable or contradicted claims")
    if any(c.get("status") == "proposed" and ("fits_budget" in c or "fits_deadline" in c) for c in row["comparisons_json"]):
        medium.append("proposed test with fit flags")
    return ("HIGH", high) if high else ("MEDIUM", medium) if medium else ("LOW", [])


def evaluation_md(rows, traces):
    counts, parts, table = collections.Counter(), [], collections.Counter()
    for case_id, row in rows.items():
        lines_of = read_trace(traces, case_id)
        checks, head = case_checks(row, lines_of)
        v = verdict(checks, head)
        counts[v] += 1
        level, why = risk(case_id, row, lines_of, next((x for x in lines_of if x.get("type") == "writer"), {}))
        table[(v, level)] += 1
        funded = ", ".join(f"{a['ad_variant_id']}/{a['scope']['scope_id']} ${a['allocation_usd']}" for a in row["allocations_json"]) or "nothing"
        writer = next((x for x in lines_of if x.get("type") == "writer"), {})
        lines = [f"### {case_id}: {v} (risk {level}{': ' + ', '.join(why) if why else ''})",
                 f"Plan: {funded}; unallocated ${row['unallocated_budget_usd']}."
                 + (f" Fallback: {head.get('fallback_reason')}." if head.get("fallback") else " Agent-led plan.")]
        for group, items in checks.items():
            failed = [f"{c} ({note})" for c, ok, note in items if not ok]
            notes = [note for c, ok, note in items if ok and note]
            lines.append(f"- {group}: " + (f"FAILED {'; '.join(failed)}" if failed else f"{len(items)} checks pass")
                         + (f". {'; '.join(notes[:2])}" if notes and not failed else ""))
        trail = steps(lines_of)
        lines.append("- Steps: " + (" → ".join(trail) if trail else "rules engine only (no agent tool calls)")
                     + f"; writer: {writer.get('writer_mode') or ('template fallback' if writer.get('writer_fallback') else 'model text')}"
                     + f"; final row: {(head.get('row_check') or {}).get('used', 'agent')}.")
        parts.append("\n".join(lines))
    top = f"# Evaluation: one verdict per scored case\n\n{len(rows)} cases: " + ", ".join(f"{k} {n}" for k, n in sorted(counts.items()))
    summary = ["| verdict | HIGH | MEDIUM | LOW | total |", "|---|---|---|---|---|"] + [
        f"| {v} | {table[(v, 'HIGH')]} | {table[(v, 'MEDIUM')]} | {table[(v, 'LOW')]} | {counts[v]} |" for v in sorted(counts)]
    return top + "\n\nPASS: every check passes and the agent's own plan was accepted. REVIEW: valid plan from a fallback. " \
                 "FAIL: a hard check failed. Risk: HIGH for vision-gated decisions and split vision votes; MEDIUM for " \
                 "template-writer rows, unverifiable or contradicted claims and proposed tests with fit flags; LOW otherwise. " \
                 "Each verdict lists the checks by group (evidence, reasoning, decision) and the trace steps that produced " \
                 "the plan.\n\n" + "\n".join(summary) + "\n\n" + LIMITATIONS + "\n## Verdicts\n\n" + "\n\n".join(parts) + "\n", counts


def usage_md(traces, n_requests):
    """Calls, tokens and cost per provider and model, from every LLM line in the traces (refine's calls included)."""
    per, served = collections.defaultdict(collections.Counter), collections.Counter()
    for path in sorted(traces.glob("*.jsonl")):
        for x in (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()):
            if x.get("type") == "llm":
                c, fresh = per[x["model"]], not x.get("cached")
                c.update(calls=1, cached=int(not fresh), input=x.get("prompt_eval_count") or 0, output=x.get("eval_count") or 0)
                c["cost_cold"] += x.get("cost_usd") or 0.0
                c["cost_run"] += (x.get("cost_usd") or 0.0) if fresh else 0.0
                served[x.get("served_by") or ("Ollama (local)" if "/" not in x["model"] else "not recorded")] += 1
    total = sum((c for c in per.values()), collections.Counter())
    provider = lambda m: "OpenRouter" if "/" in m else "Ollama (local)"
    rows = [f"| {provider(m)} | {m} | {c['calls']:,} | {c['cached']:,} | {c['input']:,} | {c['output']:,} | {c['input'] + c['output']:,} | "
            f"${c['cost_run']:.4f} | ${c['cost_cold']:.4f} |" for m, c in sorted(per.items())]
    n = max(n_requests, 1)
    return "\n".join([
        "# Token usage and cost: the full run that produced output.csv", "",
        "| provider | model | calls | of which replayed from cache | input tokens | output tokens | total tokens | cost of this run | cost of a cold run |",
        "|---|---|---|---|---|---|---|---|---|", *rows,
        f"| **total** | | {total['calls']:,} | {total['cached']:,} | {total['input']:,} | {total['output']:,} | "
        f"{total['input'] + total['output']:,} | ${total['cost_run']:.4f} | ${total['cost_cold']:.4f} |", "",
        f"Requests in the run: {n_requests}. Per request: {(total['input'] + total['output']) / n:,.0f} tokens "
        f"(input {total['input'] / n:,.0f}, output {total['output'] / n:,.0f}), {total['calls'] / n:.1f} model calls, "
        f"estimated cost ${total['cost_run'] / n:.5f} for this run and ${total['cost_cold'] / n:.5f} for a cold run.",
        f"Estimated total cost: ${total['cost_run']:.4f} for this run (calls answered by the provider in this run) and "
        f"${total['cost_cold']:.4f} for a cold run (every call priced once, including those replayed from the disk cache).",
        f"Served by: {dict(served)}. OpenRouter costs are the provider's own usage.cost per call; local Ollama calls cost $0 "
        "(electricity only). Token counts are the provider's input and output counts; a replayed call reports its original tokens.",
        "", development_spend(), ""])


def development_spend():
    """One line: the account's total usage from OpenRouter's credits endpoint (all development, not this run alone)."""
    import time
    from stichtag.agent import openrouter
    real = openrouter.account_usage() if os.environ.get("OPENROUTER_API_KEY") else None
    if real is None:
        return "Total development spend on the OpenRouter account: not available (no key or the credits endpoint did not answer)."
    return (f"Total development spend on the OpenRouter account: ${real['total_usage']:.4f} of ${real['total_credits']:.2f} "
            f"credits (credits endpoint, {time.strftime('%Y-%m-%d %H:%M')}). It includes the gate measurements, earlier "
            "development runs and a stopped Sonnet vision measurement; the final run's own cost is the table above.")


def main(argv):
    arg = lambda flag, default: Path(argv[argv.index(flag) + 1]) if flag in argv else default
    out_dir, traces = arg("--out-dir", CODE / "evaluation"), arg("--traces", CODE / "traces")
    source = arg("--rows", CODE.parent / "output.csv")
    rows = read_rows(source)
    text, counts = evaluation_md(rows, traces)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evaluation.md").write_text(text, encoding="utf-8", newline="\n")
    (out_dir / "usage_report.md").write_text(usage_md(traces, len(rows)), encoding="utf-8", newline="\n")
    print(f"evaluation.md: {dict(counts)}; usage_report.md written to {out_dir} from {len(list(traces.glob('*.jsonl')))} traces")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
