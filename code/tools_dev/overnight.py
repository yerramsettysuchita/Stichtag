"""The unattended overnight chain (DECISIONS D56, D57, D64). Needs no Claude session at any point.

Started by Task Scheduler (STICHTAG_overnight at 04:30, STICHTAG_watchdog every 20 minutes) or by hand, always
through code/runs/overnight_launch.cmd. A lock file (code/runs/overnight.lock: the PID of the running copy) makes
every second start exit at once; code/runs/overnight_state.json records the gate and "finished", so a restarted copy
resumes where the last one stopped and a finished chain is never run twice.

Stages, each reported in docs/MORNING.md and code/runs/overnight.log:
  1. Measure (only stages that can start before --measure-by, 04:00 IST; a result is reused while the code
     fingerprint is unchanged, and LLM calls replay from the content cache):
     tests and the rules-path sample score; the writer on the 37 samples; the agent on samples and gold;
     compliance agreement with the development labels.
  2. Gate (the final overnight prompt, in code):
     - start at all only if the tests pass, the rules path scores 37/37 and both models respond;
     - agent judgments if, on the agent path, samples are 37/37 on allocations and unallocated, blind gold is at
       least 46/50, and no blind case turns from correct (rules path) to wrong;
     - vision judgments if vision agreement is at least 85%; otherwise vision-gated ads are never funded
       (the agent figures are then re-scored with those rows replaced by the safe fallback);
     - the LLM writer if its verifier pass rate after the retry is at least 90%; otherwise the deterministic writer.
     A part without a valid measurement counts as failed.
  3. The full run (code/run_all.py) with the chosen configuration (STICHTAG_AGENT, STICHTAG_VISION_MODE, STICHTAG_WRITER).
  4. Critic proof on samples and gold, then refine on the 500 only if the proof turns no correct case wrong (agent
     configuration only), under the --stop-at cutoff (13:30 IST): a step that would start later is skipped, refine
     stops cleanly between cases, and a step still running 15 minutes after it is killed with the pass-1 traces restored.
     If refine does not rewrite output.csv, the pass-1 output is audited (refine.py --audit-only).
While it runs, Windows is asked not to sleep (SetThreadExecutionState; ends with the process, changes no setting).
Run:  code\\runs\\overnight_launch.cmd   (python code/tools_dev/overnight.py --stop-at <ISO> --measure-by <ISO>)
"""
import ctypes
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE, RUNS, MORNING = ROOT / "code", ROOT / "code" / "runs", ROOT / "docs" / "MORNING.md"
LOCK, STATE = RUNS / "overnight.lock", RUNS / "overnight_state.json"
sys.path.insert(0, str(CODE))
GRACE = timedelta(minutes=15)
FULL = {"STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "questions", "STICHTAG_WRITER": "llm"}


def now():
    return datetime.now().astimezone()


def note(text):
    for path in (RUNS / "overnight.log", MORNING):
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(f"- {time.strftime('%Y-%m-%d %H:%M')} {text}\n")


def alive(pid):
    """True if a process with this PID is running (Windows: OpenProcess and GetExitCodeProcess)."""
    if sys.platform != "win32":
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not handle:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(handle)
    return code.value == 259  # STILL_ACTIVE


def acquire():
    """Take the lock unless a live copy holds it (a lock older than 14 hours is stale)."""
    if LOCK.exists():
        held = json.loads(LOCK.read_text(encoding="utf-8") or "{}")
        fresh = time.time() - held.get("since", 0) < 14 * 3600
        if held.get("pid") != os.getpid() and alive(held.get("pid", -1)) and fresh:
            return False
    LOCK.write_text(json.dumps({"pid": os.getpid(), "since": time.time()}), encoding="utf-8")
    return True


def load_state():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save_state(state):
    STATE.write_text(json.dumps(state, indent=1, default=str), encoding="utf-8")


def fingerprint():
    """SHA-256 of the code and prompts that produce a measurement."""
    h = hashlib.sha256()
    for p in sorted(list((CODE / "stichtag").rglob("*.py")) + list((CODE / "stichtag").rglob("*.md")) +
                    [CODE / n for n in ("eval_agent.py", "eval_writer.py", "eval_compliance.py", "run_all.py", "refine.py")]):
        h.update(p.read_bytes())
    return h.hexdigest()[:16]


def py(name, args, env=None, timeout=None):
    """Exit code of one Python step (output to code/runs/<name>.out); None if killed at the timeout."""
    with open(RUNS / f"{name}.out", "a", encoding="utf-8") as out:
        try:
            return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                                  env={**os.environ, **(env or {})}, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return None


def models():
    """{model: digest} if Ollama answers with both models; tries to start `ollama serve` once if it does not."""
    from stichtag.agent import llm
    for attempt in range(2):
        try:
            have = llm.model_digests()
            if all(have.get(m) for m in (llm.TEXT_MODEL, llm.VISION_MODEL)):
                return {m: have[m] for m in (llm.TEXT_MODEL, llm.VISION_MODEL)}
        except Exception:
            pass
        if attempt == 0 and shutil.which("ollama"):
            subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                             creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
            time.sleep(45)
    return None


# 1. Measurements: each returns a summary dict from the files the eval scripts write ----------------------------

def summarize_writer():
    r = json.loads((RUNS / "writer_eval.json").read_text(encoding="utf-8"))
    alloc_ok = sum(not [d for d in x["allocation_diffs"] if d.startswith(("allocations", "unallocated"))] for x in r.values())
    return {"cases": len(r), "pass_first": sum(x["writer"]["violations"][:1] == [[]] for x in r.values()),
            "pass_after_retry": sum(not x["writer"]["writer_fallback"] for x in r.values()),
            "fallbacks": sum(x["writer"]["writer_fallback"] for x in r.values()), "samples_alloc_ok": alloc_ok,
            "seconds_per_case": round(sum(x["case_seconds"] for x in r.values()) / max(len(r), 1), 1)}


def summarize_compliance():
    r = json.loads((RUNS / "compliance_eval.json").read_text(encoding="utf-8"))
    out = {}
    for g in ("text", "metadata", "vision"):
        cases = {c: x for c, x in r.items() if x["group"] == g}
        out[g] = {"agree": sum(x["agree"] for x in cases.values()), "of": len(cases),
                  "disagree": sorted(c for c, x in cases.items() if not x["agree"])}
    return out


def summarize_agent():
    """Agent-path scores as run, and re-scored with vision-gated rows replaced by the safe fallback."""
    from score_samples import diff_case
    from stichtag.agent import agent
    from stichtag.core.ledger import DATASET
    from stichtag.agent.manifest import entry
    from stichtag.core.pipeline import plan_case
    data = json.loads((RUNS / "agent_eval_rows.json").read_text(encoding="utf-8"))
    with open(DATASET / "sample_output.csv", encoding="utf-8", newline="") as f:
        samples = {r["case_id"]: r for r in csv.DictReader(f)}
    gold = [g for g in json.loads((CODE / "gold" / "extra_gold.json").read_text(encoding="utf-8"))["cases"] if g["blind"]]
    decision = lambda exp, row: not [d for d in diff_case(exp, row) if d.startswith(("allocations", "unallocated"))]
    full = lambda exp, row: not diff_case(exp, row)
    rules_ok = {g["case_id"] for g in gold if full(g, plan_case(g["case_id"])[0])}

    def score(rows):
        agent_ok = {g["case_id"] for g in gold if full(g, rows[g["case_id"]])}
        return {"samples_alloc_ok": sum(decision(samples[c], rows[c]) for c in samples), "blind_gold": len(agent_ok),
                "blind_of": len(gold), "rules_blind_gold": len(rules_ok), "correct_to_wrong": sorted(rules_ok - agent_ok)}
    rows = data["rows"]
    vision_off = {c: (agent.fallback_plan(c)[0] if (entry(c) or {}).get("group") == "vision" else r) for c, r in rows.items()}
    n = len(data["fallback"])
    return {"with_vision": score(rows), "vision_off": score(vision_off),
            "agent_led": f"{sum(not f for f in data['fallback'].values())}/{n}",
            "fallback_reasons": sorted({str(r) for r in data["fallback_reasons"].values() if r})[:10]}


def measure(state, name, args, summarize, measure_by):
    """Run one measurement unless a summary for this code fingerprint exists; skip if it would start too late."""
    done = state.setdefault("measure", {}).get(name)
    if done and done.get("fingerprint") == state["fingerprint"]:
        return done["summary"]
    if measure_by and now() >= measure_by:
        note(f"measure {name}: skipped, it would start after the {measure_by.strftime('%H:%M')} time box (counts as failed)")
        return None
    note(f"measure {name}: started")
    code = py(f"measure_{name}", args, FULL)
    try:
        summary = summarize() if code == 0 else None
    except Exception as exc:
        note(f"measure {name}: could not be read: {exc!r}")
        summary = None
    state["measure"][name] = {"fingerprint": state["fingerprint"], "summary": summary, "exit": code}
    save_state(state)
    note(f"measure {name}: exit {code}; {json.dumps(summary)}")
    return summary


# 2. The gate ------------------------------------------------------------------------------------------------

def gate(m, digests):
    """(start?, configuration, reasons) from the measurements."""
    reasons = []
    start = bool(m["tests"] and m["tests"]["ok"] and m["tests"]["rules_samples_ok"] and digests)
    if not start:
        reasons.append(f"blocked: tests ok {bool(m['tests'] and m['tests']['ok'])}, rules samples 37/37 "
                       f"{bool(m['tests'] and m['tests']['rules_samples_ok'])}, models respond {bool(digests)}")
    c, w, a = m["compliance"], m["writer"], m["agent"]
    vision_ok = bool(c and c["vision"]["of"] and c["vision"]["agree"] >= 0.85 * c["vision"]["of"])
    reasons.append(f"vision {'passed' if vision_ok else 'failed'}: agreement "
                   f"{c['vision']['agree']}/{c['vision']['of']}" if c else "vision failed: not measured")
    s = (a or {}).get("with_vision" if vision_ok else "vision_off")
    agent_ok = bool(s and s["samples_alloc_ok"] == 37 and s["blind_gold"] >= 46 and not s["correct_to_wrong"])
    reasons.append(f"agent {'passed' if agent_ok else 'failed'}: {json.dumps(s) if s else 'not measured'}")
    writer_ok = bool(w and w["cases"] == 37 and w["pass_after_retry"] >= 0.9 * 37 and w["samples_alloc_ok"] == 37)
    reasons.append(f"writer {'passed' if writer_ok else 'failed'}: {json.dumps(w) if w else 'not measured'}")
    config = {"STICHTAG_AGENT": "on" if agent_ok else "off", "STICHTAG_VISION_MODE": "questions" if vision_ok else "off",
              "STICHTAG_WRITER": "llm" if writer_ok else "template"}
    return start, config, reasons


def tests_summary():
    ok = py("measure_tests", ["-m", "pytest", "code/tests", "-q"]) == 0
    rules = py("measure_rules_samples", ["code/score_samples.py"]) == 0  # exits 1 if an official sample fails
    return {"ok": ok, "rules_samples_ok": rules}


def stage(name, args, env, stop_at):
    """One post-gate stage with the cutoff; None if skipped or killed."""
    if stop_at and now() >= stop_at:
        note(f"skipped: {name}, the {stop_at.strftime('%H:%M')} cutoff has passed")
        return None
    note(f"started: {name}")
    timeout = (stop_at + GRACE - now()).total_seconds() if stop_at else None
    code = py(name, args + (["--stop-at", stop_at.isoformat()] if stop_at else []), env, timeout)
    if code is None:
        from refine import restore_pass1
        restore_pass1(RUNS / "proof" / "traces" if "--proof" in args else CODE / "traces", "killed 15 minutes after the cutoff")
        note(f"killed: {name} was still running 15 minutes after the cutoff; pass-1 traces restored")
        return None
    note(f"finished: {name}, exit {code}" + (" (stopped cleanly at the cutoff; pass-1 output kept)" if code == 3 else ""))
    return code


def chain(stop_at, measure_by):
    state = load_state()
    if state.get("finished"):
        return 0
    state["fingerprint"] = fingerprint()
    if sys.platform == "win32":  # ES_CONTINUOUS | ES_SYSTEM_REQUIRED: no sleep while this process lives
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
    note(f"chain (re)started, pid {os.getpid()}, code fingerprint {state['fingerprint']}")
    digests = models()
    if not digests:
        note("waiting: Ollama does not answer with both models; the watchdog retries in 20 minutes")
        return 1
    if "gate" not in state:
        m = {"tests": tests_summary()}
        note(f"measure tests: {json.dumps(m['tests'])}")
        m["writer"] = measure(state, "writer", ["code/eval_writer.py"], summarize_writer, measure_by)
        m["agent"] = measure(state, "agent", ["code/eval_agent.py"], summarize_agent, measure_by)
        m["compliance"] = measure(state, "compliance", ["code/eval_compliance.py"], summarize_compliance, measure_by)
        start, config, reasons = gate(m, digests)
        state["gate"] = {"start": start, "config": config, "reasons": reasons, "at": now().isoformat(), "digests": digests}
        save_state(state)
        note(f"GATE: {'start' if start else 'DO NOT START'}; configuration {json.dumps(config)}; " + " | ".join(reasons))
        if not start:
            log = RUNS / "run_all.log"
            old = log.read_text(encoding="utf-8") if log.exists() else ""
            log.write_text(f"NOT STARTED by the overnight gate at {now():%Y-%m-%d %H:%M}: {' | '.join(reasons)}\n" + old,
                           encoding="utf-8")
            state.pop("gate")  # re-gated on the next watchdog start (e.g. once Ollama is back)
            save_state(state)
            return 1
    config = state["gate"]["config"]
    if not state.get("full_run_done"):
        note(f"started: full run, configuration {json.dumps(config)}")
        code = py("full_run", ["code/run_all.py"], config)
        note(f"finished: full run, exit {code}")
        if code != 0:
            note("full run not complete (see code/runs/run_all.log); the watchdog resumes it from the checkpoint")
            return 1
        shutil.copyfile(ROOT / "output.csv", RUNS / "output_pass1.csv")
        state["full_run_done"] = True
        save_state(state)
    counters = RUNS / "counters.json"
    note(f"full run counters: {counters.read_text(encoding='utf-8')[:1200] if counters.exists() else 'none'}")
    code = None
    if config["STICHTAG_AGENT"] == "on":
        proof = stage("refine_proof", ["code/refine.py", "--proof"], config, stop_at)
        result = RUNS / "proof" / "proof.json"
        if result.exists():
            r = json.loads(result.read_text(encoding="utf-8"))
            note(f"proof: {r['cases']} cases; decision correct before {r['decision_correct_before']}, after "
                 f"{r['decision_correct_after']}; turned wrong {r['turned_wrong']}; turned right {r['turned_right']}")
        if proof == 0:
            code = stage("refine_full", ["code/refine.py"], config, stop_at)
            summary = RUNS / "refine.json"
            if summary.exists():
                s = json.loads(summary.read_text(encoding="utf-8"))
                note(f"refine on 500: flagged {s['flagged']}; rounds {json.dumps(s['rounds'])}; stopped {s.get('stopped')}; "
                     f"failing final {len(s['failing_final'])}")
        else:
            note("refine NOT run on the 500: the proof did not pass, failed, or the cutoff came first")
    else:
        note("critic proof and refine skipped: the agent configuration did not pass the gate")
    if code not in (0, 3):
        py("audit_pass1", ["code/refine.py", "--audit-only"], config)
        note("pass-1 output audited (docs/RESULTS_AUDIT.md)")
    note("output.csv rewritten by refine" if code == 0 else "output.csv is the audited pass-1 output of the full run")
    state["finished"] = now().isoformat()
    save_state(state)
    note("overnight chain finished")
    return 0


def main(argv):
    arg = lambda flag: datetime.fromisoformat(argv[argv.index(flag) + 1]) if flag in argv else None
    RUNS.mkdir(parents=True, exist_ok=True)
    if load_state().get("finished"):
        return 0
    if not acquire():
        return 0  # another copy is running
    try:
        return chain(arg("--stop-at"), arg("--measure-by"))
    except Exception as exc:  # the driver itself failed: say so where the morning reader looks
        note(f"overnight driver error: {exc!r}; the watchdog retries in 20 minutes")
        raise
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
