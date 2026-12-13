"""Multi-pass refinement of a finished run (DECISIONS D55): audit, critic, planner revision, audit again.

  1. The auditor (stichtag/auditor.py) checks every row and flags cases: a failed check, or a review category
     (compliance judgment, a contradicted claim, a proposed test).
  2. Each flagged case gets at most 2 rounds: the critic reviews; on objections the planner agent replans through the
     tools with the objections in view and the writer rewrites. A revision is kept only if it passes the hard checks
     and fails no more checks than the row it replaces. Numbers still come only from the engine.
  3. The auditor runs again. A case that still fails gets its safest valid plan (fallback plan with the trace's
     judgments, else the empty row) and is listed with its reason in docs/RESULTS_AUDIT.md.
  4. output.csv is written only when every row passes every check.
  5. With --stop-at (an ISO time), refine stops cleanly between cases once that time has passed (D57): every case
     keeps its pass-1 row and trace (restored from traces/pass1/), output.csv is left as the full run wrote it, and
     docs/RESULTS_AUDIT.md reports the audit of that pass-1 output plus the critic rounds reached.
Every model call (critic and revisions) is appended to the case trace, so the usage report counts it.

  python code/refine.py [--stop-at 2026-12-13T13:30:00+05:30]           the full run
  python code/refine.py --audit-only                                    audit the pass-1 output only (no critic)
  python code/refine.py --proof [--stop-at ...]                         samples and gold first: exit 1 if a correct case
                                                                        turns wrong, 3 if stopped at the deadline
"""
import collections
import csv
import json
import sys
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import run_all
from score_samples import GOLD, diff_case, independent
from stichtag.agent import agent, critic, llm, parallel
from stichtag.quality import auditor, facts, writer
from stichtag.core import fsutil
from stichtag.core.ledger import DATASET
from stichtag.core.output import check_file, write_rows

CODE = Path(__file__).resolve().parent
ROUNDS, HARD = 2, ("invariants", "metrics_rederived", "baseline_explained", "compliance_traced")


def read_lines(path):
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def as_trace(lines):
    """The parts of a JSONL trace that facts.build and the critic read."""
    head = auditor.head(lines)
    return {"claims": head.get("claims"), "fallback_judgments": head.get("fallback_judgments"),
            "events": [{"tool": x["tool"], "result": x.get("result") or {}} for x in lines if x.get("type") == "tool"]}


def llm_lines(lines):
    return [x for x in lines if x.get("type") == "llm"]


def revise(case_id, feedback):
    row, trace = agent.run_case(case_id, feedback=feedback)
    text = [o for o in feedback["objections"] if o["field"] in ("rationale", "creative_recommendations", "proposed_test")]
    try:
        row, trace["writer"] = writer.write(case_id, row, trace, feedback=text or None)
    finally:
        llm.set_deadline(None)
    return run_all.checked(case_id, row, trace)


def refine_case(case_id, row, lines, base, inconsistent):
    """(row, lines, rounds, extra llm lines) after at most ROUNDS critic rounds."""
    rounds, extra = [], []
    current = auditor.audit_case(case_id, row, lines, base, inconsistent)[0]
    for r in range(1, ROUNDS + 1):
        calls = []
        verdict = critic.review(case_id, row, as_trace(lines), calls)
        extra += [{"type": "llm", **c} for c in calls]
        rec = {"round": r, "verdict": verdict["verdict"], "objections": verdict["objections"], "dropped": verdict["dropped"]}
        rounds.append(rec)
        if verdict["verdict"] != "object":
            break
        try:
            new_row, new_trace = revise(case_id, {"previous_judgments": facts.judgments_of(as_trace(lines)),
                                                  "objections": verdict["objections"]})
        except Exception as exc:  # a failed revision keeps the current row
            rec.update(revised=False, error=str(exc)[:200])
            break
        new_lines = run_all.trace_lines(new_trace)
        res = auditor.audit_case(case_id, new_row, new_lines, base, inconsistent)[0]
        keep = not any(res[c] for c in HARD) and sum(map(bool, res.values())) <= sum(map(bool, current.values()))
        rec.update(revised=True, accepted=keep, changed=auditor.decision(new_row) != auditor.decision(row),
                   failed_after=[c for c in res if res[c]])
        if keep:
            extra += llm_lines(lines)  # the replaced trace's calls still count in the usage report
            row, lines, current = new_row, new_lines, res
        else:
            extra += llm_lines(new_lines)
    return row, lines, rounds, extra


def safest(case_id, lines):
    """The safest valid plan: the fallback plan with the trace's judgments, else the empty row (D51)."""
    events = as_trace(lines)["events"]
    row, judged = agent.fallback_plan(case_id, events)
    trace = {"case_id": case_id, "fallback": True, "fallback_reason": "refine: still failing after the critic rounds",
             "fallback_judgments": judged, "claims": auditor.head(lines).get("claims"), "events": [], "llm_calls": []}
    row = writer.template(row, facts.build(case_id, row, trace))
    if critic.hard_problems(row):
        row, trace["row_check"] = run_all.empty_row(case_id), {"used": "empty", "rejected": ["fallback plan failed"]}
    return row, run_all.trace_lines(trace)


def past(stop_at):
    return stop_at is not None and datetime.now().astimezone() >= stop_at


def backup(trace_dir, case_id):
    """Keep the pass-1 trace once, before refine rewrites it (D57)."""
    keep = trace_dir / "pass1" / f"{case_id}.jsonl"
    if not keep.exists() and (trace_dir / f"{case_id}.jsonl").exists():
        keep.parent.mkdir(exist_ok=True)
        shutil.copyfile(trace_dir / f"{case_id}.jsonl", keep)


def restore_pass1(trace_dir, note):
    """Put every pass-1 trace back; the refine record and its model calls are appended so the usage still counts them."""
    for keep in sorted((trace_dir / "pass1").glob("*.jsonl")) if (trace_dir / "pass1").exists() else []:
        refined = read_lines(trace_dir / keep.name)
        extra = [x for x in refined if x.get("type") == "refine"] + [x for x in llm_lines(refined) if x not in llm_lines(read_lines(keep))]
        lines = read_lines(keep) + [{"type": "refine", "restored_pass1": note}] + extra
        (trace_dir / keep.name).write_text("\n".join(json.dumps(x, default=str, ensure_ascii=False) for x in lines) + "\n",
                                           encoding="utf-8")


def refine(rows, trace_dir, report_path, title, progress, stop_at=None):
    """Refine every flagged case in place; returns (rows, summary). Traces are rewritten with the refine record."""
    baseline, done_path, pass1 = auditor.load_baseline(), progress, dict(rows)
    traces_of = lambda c: read_lines(trace_dir / f"{c}.jsonl")
    before = auditor.audit(rows, traces_of, baseline)
    inconsistent = auditor.consistency(rows)
    done = {json.loads(x)["case_id"]: json.loads(x)["row"] for x in done_path.read_text(encoding="utf-8").splitlines()} \
        if done_path.exists() else {}
    flagged, per_round = [c for c, a in before.items() if a["flagged"]], collections.defaultdict(collections.Counter)
    start, stopped, todo = time.time(), None, [c for c in flagged if c not in done]
    rows.update({c: done[c] for c in flagged if c in done})

    def work(case_id):  # one flagged case in a worker thread; the deadline is checked before each case starts
        if past(stop_at):
            return case_id, None
        backup(trace_dir, case_id)
        try:
            return case_id, refine_case(case_id, rows[case_id], traces_of(case_id), baseline.get(case_id), inconsistent)
        finally:
            llm.set_deadline(None)
    pool = ThreadPoolExecutor(max_workers=max(1, llm.WORKERS))
    try:  # only this thread writes traces, the progress file and the log (D67)
        for i, (case_id, result) in enumerate(pool.map(work, todo), 1):
            if result is None:
                stopped = f"stopped at the {stop_at.isoformat()} deadline after {i - 1} of {len(todo)} flagged cases"
                break
            row, lines, rounds, extra = result
            for rec in rounds:
                per_round[rec["round"]].update(reviewed=1, approved=rec["verdict"] == "approve",
                                               objected=rec["verdict"] == "object", revised=bool(rec.get("revised")),
                                               revision_kept=bool(rec.get("accepted")),
                                               decision_changed=bool(rec.get("accepted") and rec.get("changed")))
            rows[case_id] = row
            (trace_dir / f"{case_id}.jsonl").write_text("\n".join(json.dumps(x, default=str, ensure_ascii=False) for x in
                                                                  lines + [{"type": "refine", "rounds": rounds}] + extra) + "\n",
                                                        encoding="utf-8")
            with open(done_path, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"case_id": case_id, "row": row}, default=str, ensure_ascii=False) + "\n")
            print(f"[{i}/{len(todo)}] {case_id} " + " ".join(f"r{x['round']}:{x['verdict']}" + ("+kept" if x.get("accepted")
                  else "") for x in rounds) + f" {(time.time() - start) / i:.1f}s/case; {parallel.cost_line()}", flush=True)
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
    if stopped:  # D57: keep the pass-1 output whole; report its audit and the rounds reached
        restore_pass1(trace_dir, stopped)
        rows = pass1
    after = auditor.audit(rows, traces_of, baseline)
    still = [] if stopped else [c for c, a in after.items() if a["failed"]]
    for case_id in still:
        rows[case_id], lines = safest(case_id, traces_of(case_id))
        (trace_dir / f"{case_id}.jsonl").write_text("\n".join(json.dumps(x, default=str) for x in lines + [
            {"type": "refine", "safest_plan": True, "failed": after[case_id]["failed"]}] + llm_lines(traces_of(case_id))) + "\n",
            encoding="utf-8")
    final = auditor.audit(rows, traces_of, baseline)
    summary = {"flagged": len(flagged), "stopped": stopped, "rounds": {r: dict(c) for r, c in sorted(per_round.items())},
               "failing_after_critic": {c: after[c]["failed"] for c in still},
               "failing_final": {c: a["failed"] for c, a in final.items() if a["failed"]},
               "checks_before": {k: sum(bool(a["checks"][k]) for a in before.values()) for k in auditor.CHECKS},
               "checks_final": {k: sum(bool(a["checks"][k]) for a in final.values()) for k in auditor.CHECKS}}
    text = (f"**{stopped}: output.csv and every trace are the audited pass-1 output; no refined row is used.**\n\n"
            if stopped else "") + auditor.report(before, f"{title}: before the critic") + "\n" + \
        auditor.report(final, f"{title}: final") + \
        "\n## Critic rounds\n\n| round | reviewed | approved | objected | revised | revision kept | decision changed |\n|---|---|---|---|---|---|---|\n" + \
        "\n".join(f"| {r} | {c['reviewed']} | {c['approved']} | {c['objected']} | {c['revised']} | {c['revision_kept']} | "
                  f"{c['decision_changed']} |" for r, c in sorted(per_round.items())) + \
        "\n\n## Still failing after the critic (given their safest valid plan)\n\n" + \
        ("\n".join(f"- **{c}**: {', '.join(f)}" for c, f in summary["failing_after_critic"].items()) or "none") + "\n"
    report_path.write_text(text, encoding="utf-8", newline="\n")
    return rows, summary


def expected_answers():
    with open(DATASET / "sample_output.csv", encoding="utf-8", newline="") as f:
        out = {r["case_id"]: r for r in csv.DictReader(f)}
    out.update({g["case_id"]: g for g in json.loads((GOLD / "extra_gold.json").read_text(encoding="utf-8"))["cases"]})
    out.update({g["case_id"]: g for g in independent()})
    return out


def proof(stop_at=None):
    """Solve, audit and refine the samples and gold cases; exit 1 if the critic turns a correct case wrong."""
    work = CODE / "runs" / "proof"
    expected, traces = expected_answers(), work / "traces"
    solved = run_all.run(list(expected), checkpoint=work / "rows.jsonl", traces=traces, workers=llm.WORKERS)
    rows = {c: solved[c] for c in expected if c in solved}
    correct = lambda rs: {c for c in rows if not [d for d in diff_case(expected[c], rs[c])
                                                  if d.startswith(("allocations", "unallocated"))]}  # the decision
    before = correct(dict(rows))
    refined, summary = refine(dict(rows), traces, work / "RESULTS_AUDIT_proof.md", "Proof run (samples and gold)",
                              work / "refine_rows.jsonl", stop_at)
    if summary["stopped"]:
        print(summary["stopped"])
        return 3
    after = correct(refined)
    result = {"cases": len(rows), "decision_correct_before": len(before), "decision_correct_after": len(after),
              "turned_wrong": sorted(before - after), "turned_right": sorted(after - before), **summary}
    (work / "proof.json").write_text(json.dumps(result, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("cases", "decision_correct_before", "decision_correct_after", "turned_wrong",
                                             "turned_right", "flagged")}))
    return 1 if result["turned_wrong"] or len(rows) < len(expected) else 0


def main(argv):
    stop_at = datetime.fromisoformat(argv[argv.index("--stop-at") + 1]) if "--stop-at" in argv else None
    if not llm.LOCAL:  # D80: the real account usage next to the ledger, before any critic call
        line = f"{time.strftime('%Y-%m-%d %H:%M')} refine{' --proof' if '--proof' in argv else ''} starting: {llm.openrouter.account_line()}"
        print(line, flush=True)
        with open(CODE.parent / "docs" / "MORNING.md", "a", encoding="utf-8", newline="\n") as f:
            f.write(f"- {line}\n")
    if "--proof" in argv:
        return proof(stop_at)
    ids = run_all.scored_ids()
    source = run_all.OUTPUT if run_all.OUTPUT.exists() else None
    rows = {r["case_id"]: r for r in (auditor_rows(source) if source else [])} or run_all.load_checkpoint(run_all.CHECKPOINT)
    if set(rows) != set(ids):
        print(f"refine needs all {len(ids)} rows; found {len(rows)}")
        return 2
    if "--audit-only" in argv:  # the pass-1 output audited, no critic (used when refine is skipped or stopped)
        audits = auditor.audit(rows, lambda c: read_lines(run_all.TRACES / f"{c}.jsonl"), auditor.load_baseline())
        (CODE.parent / "docs" / "RESULTS_AUDIT.md").write_text(
            auditor.report(audits, "Results audit (final output.csv)"), encoding="utf-8", newline="\n")
        print(f"audit only: {sum(bool(a['failed']) for a in audits.values())} of {len(rows)} rows fail a check")
        return 0
    rows, summary = refine(rows, run_all.TRACES, CODE.parent / "docs" / "RESULTS_AUDIT.md", "Results audit (full run)",
                           CODE / "runs" / "refine_rows.jsonl", stop_at)
    (CODE / "runs" / "refine.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    if summary["stopped"]:
        print(f"{summary['stopped']}; output.csv kept as the full run wrote it")
        return 3
    if summary["failing_final"]:
        print(f"output.csv not rewritten: {len(summary['failing_final'])} rows still fail a check (see docs/RESULTS_AUDIT.md)")
        return 1
    tmp = run_all.OUTPUT.with_suffix(".csv.tmp")
    write_rows(tmp, [rows[c] for c in ids])
    problems = check_file(tmp, ids)
    if problems:
        print(f"contract check failed; output.csv not rewritten: {problems[:5]}")
        return 1
    fsutil.replace(tmp, run_all.OUTPUT)  # D92
    print(f"output.csv rewritten: {len(ids)} rows, every check passes; {json.dumps(summary['rounds'])}")
    return 0


def auditor_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return [{k: json.loads(v) if k.endswith("_json") else (float(v) if k == "unallocated_budget_usd" else v)
                 for k, v in r.items()} for r in csv.DictReader(f)]


if __name__ == "__main__":
    sys.exit(main(sys.argv))
