"""The full run: every scored request through the agent (judgments) and the writer (text), checkpointed after
each case. A rerun resumes and skips finished cases. One JSONL trace per case goes to code/traces/. A case that
fails for any reason is logged and gets the deterministic rules plan with template text, so one failure never
stops the run. output.csv is written at the repository root only when all 500 rows exist and pass the
output contract check.
Every final row must pass the invariants and the output schema (D51). The models' Ollama digests are recorded in
every trace, and the run stops if one changes (D48). Progress goes to stdout and to code/runs/run_all.log;
per-stage counters to code/runs/counters.json.
Run from the repository root:  python code/run_all.py [--limit N] [--workers N]   (default 1 for ollama, 6 for openrouter)
"""
import csv
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from stichtag.agent import agent, llm, openrouter

from stichtag.core import counters, fsutil, invariants

from stichtag.quality import facts, writer
from stichtag.agent.manifest import all_entries
from stichtag.core.ledger import DATASET
from stichtag.core.output import check_file, write_rows

CODE = Path(__file__).resolve().parent
CHECKPOINT, TRACES, OUTPUT = CODE / "runs" / "full_rows.jsonl", CODE / "traces", CODE.parent / "output.csv"
TRANSPORT = re.compile(r"(ollama|openrouter) unreachable|(ollama|openrouter) HTTP 5|answer without a message|timed out", re.I)
MAX_TRANSPORT_FAILURES = 3  # in a row: the server is down, so stop instead of writing a rules-only run


def digests():
    """{model: digest} for the two models in use (D48)."""
    have = llm.model_digests()
    return {m: have.get(m) for m in (llm.TEXT_MODEL, llm.VISION_MODEL)}


def preflight(case_ids):
    """None if Ollama has both models and every compliance-manifest entry builds, else the reason not to start."""
    try:
        missing = [m for m, d in digests().items() if d is None]
    except Exception as exc:
        return f"Ollama is not reachable at {llm.URL}: {exc}"
    if missing:
        return f"Ollama is missing models {missing}"
    try:
        all_entries(case_ids)
    except Exception as exc:  # D45: a missing rule, media file or ffprobe stops the run before it starts
        return f"compliance manifest cannot be built: {exc}"
    return None


def empty_row(case_id):
    """Last resort when even the rules engine fails: a valid row that funds nothing."""
    with open(DATASET / "marketing_requests.csv", encoding="utf-8", newline="") as f:
        budget = next(r["budget_usd"] for r in csv.DictReader(f) if r["case_id"] == case_id)
    return {"case_id": case_id, "allocations_json": [], "unallocated_budget_usd": float(budget), "decision_metrics_json": [],
            "creative_recommendations_json": [], "comparisons_json": [], "evidence_refs_json": [{"source_id": case_id,
            "detail": "No plan could be computed; the whole budget stays unallocated."}],
            "rationale": "No plan could be computed for this request, so the whole budget stays unallocated until it is rerun."}


def log(message, checkpoint):
    """Print and append to run_all.log beside the checkpoint, so progress can be read later."""
    print(message, flush=True)
    with open(checkpoint.parent / "run_all.log", "a", encoding="utf-8", newline="\n") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}\n")


def load_checkpoint(checkpoint):
    """Finished rows; a torn line (a kill during a write) is dropped and the file rewritten without it."""
    done, good, torn = {}, [], 0
    if checkpoint.exists():
        for line in checkpoint.read_text(encoding="utf-8").splitlines():
            try:
                rec = json.loads(line)
                done[rec["case_id"]] = rec["row"]
                good.append(line)
            except (json.JSONDecodeError, KeyError, TypeError):
                torn += 1
        if torn:
            tmp = checkpoint.with_suffix(".tmp")
            tmp.write_text("".join(g + "\n" for g in good), encoding="utf-8", newline="\n")
            fsutil.replace(tmp, checkpoint)  # D92
            log(f"checkpoint: dropped {torn} torn line(s); those cases will be redone", checkpoint)
    return done


def scored_ids():
    with open(DATASET / "marketing_requests.csv", encoding="utf-8", newline="") as f:
        return [r["case_id"] for r in csv.DictReader(f)]


def row_problems(row):
    """D51: the invariants and the output schema for one final row (empty list = pass)."""
    return [f"{check}: {detail}" for check, detail in invariants.check_row(row)] + writer.schema_problems(row)


def fallback_row(case_id):
    row = agent.fallback_plan(case_id)[0]
    return writer.template(row, facts.build(case_id, row))


def checked(case_id, row, trace):
    """The first row that passes row_problems: the agent's, its template text, the fallback plan, the empty row."""
    rejected = []
    for name, make in (("agent", lambda: row), ("template", lambda: writer.template(row, facts.build(case_id, row, trace))),
                       ("fallback_plan", lambda: fallback_row(case_id)), ("empty", lambda: empty_row(case_id))):
        try:
            candidate = make()
            problems = row_problems(candidate) if candidate else ["no row"]
        except Exception as exc:
            candidate, problems = None, [f"{name} failed: {exc!r}"[:200]]
        if not problems or name == "empty":
            trace["row_check"] = {"used": name, "rejected": rejected}
            return candidate or empty_row(case_id), trace
        rejected.append({name: problems[:5]})


def solve(case_id):
    """(row, trace) for one case; any exception becomes the fallback plan (D47) with template text."""
    try:
        row, trace = agent.run_case(case_id)
        row, trace["writer"] = writer.write(case_id, row, trace)
    except Exception as exc:
        counters.record("case", "fallback")
        row, trace = None, {"case_id": case_id, "fallback": True, "fallback_reason": f"run error: {exc!r}"[:300],
                            "writer": {"writer_fallback": True}, "events": [], "llm_calls": []}
    finally:
        llm.set_deadline(None)
    return checked(case_id, row, trace)


def save_trace(case_id, trace, directory, extra=()):
    """One JSON line per record (see trace_lines), plus any extra lines (refine.py appends its rounds)."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / f"{case_id}.jsonl").write_text("\n".join(json.dumps(x, default=str, ensure_ascii=False)
                                                          for x in trace_lines(trace) + list(extra)) + "\n", encoding="utf-8")


def trace_lines(trace):
    """A case summary, each tool call, each LLM call, the writer summary."""
    w = trace.get("writer") or {}
    lines = [{"type": "case", **{k: trace.get(k) for k in ("case_id", "fallback", "fallback_reason", "fallback_judgments", "tool_calls",
                                                            "plan_attempts", "seconds", "counters", "row_check", "model_digests")},
              "claims": trace.get("claims")}]
    lines += [{"type": "tool", **e} for e in trace.get("events", [])]
    lines += [{"type": "llm", **c} for c in trace.get("llm_calls", []) + w.get("llm_calls", [])]
    lines.append({"type": "writer", **{k: v for k, v in w.items() if k != "llm_calls"}})
    return lines


def solve_counted(solver, case_id):
    """One case in a worker thread, with its own per-thread counters (exact under parallel workers)."""
    counters.case_start()
    row, trace = solver(case_id)
    trace["counters"] = counters.case_counts()
    return row, trace


def run(case_ids, checkpoint=CHECKPOINT, traces=TRACES, limit=None, solver=solve, start_digests=None, now_digests=digests,
        workers=1):
    """Process unfinished cases with `workers` threads; returns {case_id: row} for everything finished so far.
    Only this (main) thread writes the checkpoint, traces and log, so resume stays exact (D67). The run stops, with
    unfinished cases left for the next resume, on a model digest change, repeated server failures, the spend limit
    or a provider error (missing key, exhausted credits)."""
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    done = load_checkpoint(checkpoint)
    todo = [c for c in case_ids if c not in done][:limit]
    start, failures_in_a_row, finished = time.time(), 0, 0
    pool = ThreadPoolExecutor(max_workers=max(1, workers))
    futures = {pool.submit(solve_counted, solver, c): c for c in todo}
    try:
        for future in as_completed(futures):
            case_id = futures[future]
            row, trace = future.result()  # SpendStop / ProviderStop propagate from here and stop the run
            if start_digests is not None:
                trace["model_digests"] = now = now_digests()
                if now != start_digests:
                    log(f"stopping: model digest changed during the run (start {start_digests}, now {now}); "
                        f"{case_id} not checkpointed", checkpoint)
                    break
            save_trace(case_id, trace, traces)
            reasons = [str(trace.get("fallback_reason") or "")] + [str(v) for v in (trace.get("writer") or {}).get("violations", [])]
            if any(TRANSPORT.search(r) for r in reasons):  # not checkpointed: the case is retried on the next run
                failures_in_a_row += 1
                log(f"{case_id}: model server failure, not checkpointed ({failures_in_a_row} in a row)", checkpoint)
                if failures_in_a_row >= MAX_TRANSPORT_FAILURES:
                    log("stopping: the model server keeps failing; fix it and rerun to resume", checkpoint)
                    break
                continue
            failures_in_a_row, finished = 0, finished + 1
            with open(checkpoint, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"case_id": case_id, "row": row}, ensure_ascii=False, default=str) + "\n")
            done[case_id] = row
            per = (time.time() - start) / finished
            try:  # the running cost is information only; reading it must never stop a run (D79)
                cost = "" if llm.LOCAL else f" spent ${openrouter.spend()['total_usd']:.4f}"
            except OSError:
                cost = ""
            log(f"[{len(done)}/{len(case_ids)}] {case_id} fallback={trace.get('fallback')} "
                f"writer_fallback={(trace.get('writer') or {}).get('writer_fallback')} {per:.1f}s/case "
                f"ETA {per * (len(todo) - finished) / 60:.0f} min{cost}", checkpoint)
            (checkpoint.parent / "counters.json").write_text(json.dumps(total_counters(traces), indent=1), encoding="utf-8")
    except (openrouter.SpendStop, openrouter.ProviderStop) as stop:
        log(f"stopping: {stop}; finished cases are checkpointed, rerun to resume", checkpoint)
    finally:
        pool.shutdown(wait=True, cancel_futures=True)
    return done


def total_counters(traces):
    """Per-stage counters summed over every case trace, so a resumed run still reports the whole run."""
    total = {}
    for path in traces.glob("*.jsonl"):
        head = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
        for key, n in (head.get("counters") or {}).items():
            stage, outcome = key.split(":")
            total.setdefault(stage, dict.fromkeys(counters.OUTCOMES, 0))[outcome] += n
    return total


def main(argv):
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
    workers = int(argv[argv.index("--workers") + 1]) if "--workers" in argv else llm.WORKERS
    ids = scored_ids()
    problem = preflight(ids)
    if problem:
        log(f"not started: {problem}", CHECKPOINT)
        return 2
    start_digests = digests()
    log(f"run start: model digests {json.dumps(start_digests)}", CHECKPOINT)
    log(f"provider {llm.PROVIDER}, text {llm.TEXT_MODEL}, vision {llm.VISION_MODEL}, workers {workers}", CHECKPOINT)
    done = run(ids, limit=limit, start_digests=start_digests, workers=workers)
    if len(done) < len(ids):
        log(f"{len(done)}/{len(ids)} finished; output.csv not written yet (rerun to resume)", CHECKPOINT)
        return 1
    tmp = OUTPUT.with_suffix(".csv.tmp")
    bad = {c: p[:3] for c in ids for p in [row_problems(done[c])] if p}
    if bad:  # D51: never write a row that fails the invariants or the schema
        log(f"row checks failed for {len(bad)} case(s); output.csv not written: {json.dumps(bad)[:2000]}", CHECKPOINT)
        return 1
    write_rows(tmp, [done[c] for c in ids])
    problems = check_file(tmp, ids)
    if problems:
        log(f"contract check failed; output.csv not written: {problems[:10]}", CHECKPOINT)
        return 1
    fsutil.replace(tmp, OUTPUT)  # D92
    log(f"output.csv written: {len(ids)} rows, contract check OK; counters {json.dumps(total_counters(TRACES))}", CHECKPOINT)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
