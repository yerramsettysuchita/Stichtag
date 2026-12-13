"""The OpenRouter day run (DECISIONS D69), started by Task Scheduler (STICHTAG_day) after every gate passed.
Needs no Claude session. Steps, each written to docs/MORNING.md and code/runs/day_run.log, with the running cost:
  0. once: archive the overnight rules-only run (checkpoint, traces, output.csv, refine files) to code/runs/archive_overnight/,
     so run_all.py does not resume from it;
  1. python code/run_all.py --workers 6              the full 500 with STICHTAG_PROVIDER=openrouter
  2. python code/refine.py --proof --stop-at <cutoff> critic proof on samples and gold
  3. python code/refine.py --stop-at <cutoff>         refine flagged cases, only if the proof turned no correct case wrong
     otherwise python code/refine.py --audit-only     the audited pass-1 output stays
A lock (code/runs/day_run.lock) allows one copy; code/runs/day_state.json makes a restart resume, never redo a step.
Run:  python code/tools_dev/day_run.py --stop-at 2026-12-13T13:30:00+05:30
"""
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CODE, RUNS = ROOT / "code", ROOT / "code" / "runs"
sys.path.insert(0, str(CODE))
sys.path.insert(0, str(CODE / "tools_dev"))
from overnight import acquire  # noqa: E402  (the same PID lock logic)
import overnight  # noqa: E402

LOCK, STATE, LOG = RUNS / "day_run.lock", RUNS / "day_state.json", RUNS / "day_run.log"
CONFIG = RUNS / "day_config.json"  # written after the gate: provider, agent, vision, writer and compliance policy (D73)
ENV = {"STICHTAG_PROVIDER": "openrouter", "STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "questions", "STICHTAG_WRITER": "llm",
       **(json.loads(CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else {})}


def note(text):
    from stichtag.agent import openrouter
    cost = openrouter.spend()["total_usd"]
    for path in (LOG, ROOT / "docs" / "MORNING.md"):
        with open(path, "a", encoding="utf-8", newline="\n") as f:
            f.write(f"- {time.strftime('%Y-%m-%d %H:%M')} [day run, spent ${cost:.4f}] {text}\n")


def step(name, args, timeout=None):
    with open(RUNS / f"day_{name}.out", "a", encoding="utf-8") as out:
        try:
            return subprocess.run([sys.executable, "-X", "utf8", *args], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                                  env={**os.environ, **ENV}, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return None


def archive():
    dest = RUNS / "archive_overnight"
    dest.mkdir(exist_ok=True)
    for p in [RUNS / "full_rows.jsonl", RUNS / "counters.json", RUNS / "refine_rows.jsonl", CODE / "traces", ROOT / "output.csv"]:
        if p.exists():
            shutil.move(str(p), str(dest / p.name))


def main(argv):
    stop_at = datetime.fromisoformat(argv[argv.index("--stop-at") + 1]) if "--stop-at" in argv else None
    overnight.LOCK = LOCK
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if state.get("finished") or not acquire():
        return 0
    try:
        if not state.get("archived"):
            archive()
            state["archived"] = True
            STATE.write_text(json.dumps(state), encoding="utf-8")
            note("archived the overnight rules-only run to code/runs/archive_overnight/")
        if not state.get("full_run_done"):
            note(f"started: full run of 500 on OpenRouter (anthropic/claude-haiku-5.5, 6 workers), configuration {json.dumps(ENV)}")
            code = step("full_run", ["code/run_all.py", "--workers", "6"])
            note(f"finished: full run, exit {code}")
            if code != 0:
                note("full run not complete (see code/runs/run_all.log); a restart resumes from the checkpoint")
                return 1
            shutil.copyfile(ROOT / "output.csv", RUNS / "output_pass1_openrouter.csv")
            state["full_run_done"] = True
            STATE.write_text(json.dumps(state), encoding="utf-8")
        grace = None if stop_at is None else max(60.0, (stop_at - datetime.now().astimezone()).total_seconds() + 900)
        cut = ["--stop-at", stop_at.isoformat()] if stop_at else []
        note("started: critic proof on samples and gold")
        proof = step("proof", ["code/refine.py", "--proof"] + cut, grace)
        result = RUNS / "proof" / "proof.json"
        if result.exists():
            r = json.loads(result.read_text(encoding="utf-8"))
            note(f"proof: decision correct before {r['decision_correct_before']}, after {r['decision_correct_after']}; "
                 f"turned wrong {r['turned_wrong']}; turned right {r['turned_right']}; exit {proof}")
        code = None
        if proof == 0:
            note("started: refine on flagged cases")
            code = step("refine", ["code/refine.py"] + cut, grace)
            note(f"finished: refine, exit {code}" + (" (stopped at the cutoff; audited pass-1 output kept)" if code == 3 else ""))
        else:
            note("refine NOT run on the 500: the proof did not pass, failed, or the cutoff came first")
        if code not in (0, 3):
            step("audit", ["code/refine.py", "--audit-only"])
            note("pass-1 output audited (docs/RESULTS_AUDIT.md)")
        state["finished"] = datetime.now().astimezone().isoformat()
        STATE.write_text(json.dumps(state), encoding="utf-8")
        note("day run finished: " + ("output.csv rewritten by refine" if code == 0 else "output.csv is the audited pass-1 output"))
        return 0
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
