"""Dry run of run_all.run() with a mock LLM (no Ollama): a pause per case so it can be killed mid-run, resume on
rerun, then a duplicate count and the output contract check on the finished rows.
Run from the repository root:  python code/tools_dev/dry_run.py <scratch_dir> [seconds_per_case]
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_all  # noqa: E402
from stichtag.agent import llm  # noqa: E402
from stichtag.core.output import check_file, write_rows  # noqa: E402


def fake_chat(messages, model=None, tools=None, fmt=None, trace=None, purpose=""):
    """The agent always asks for a plan; every JSON stage gets an empty object (so the writer uses its template)."""
    if trace is not None:
        trace.append({"llm": purpose, "model": "mock", "prompt_eval_count": 0, "eval_count": 0, "duration_s": 0, "cached": False})
    if tools:
        return {"role": "assistant", "content": "", "tool_calls": [{"function": {"name": "plan_allocation", "arguments": {}}}]}
    return {"role": "assistant", "content": "{}"}


def main(argv):
    out, delay = Path(argv[1]), float(argv[2]) if len(argv) > 2 else 2.0
    llm.chat = fake_chat
    ids = run_all.scored_ids()[:5]
    done = run_all.run(ids, out / "rows.jsonl", out / "traces", solver=lambda c: (time.sleep(delay), run_all.solve(c))[1])
    lines = (out / "rows.jsonl").read_text(encoding="utf-8").splitlines()
    print(f"finished {len(done)}/{len(ids)}; checkpoint lines {len(lines)}; duplicates {len(lines) - len({json.loads(x)['case_id'] for x in lines})}")
    if len(done) == len(ids):
        write_rows(out / "output.csv", [done[c] for c in ids])
        print("contract check:", check_file(out / "output.csv", ids) or "OK")


if __name__ == "__main__":
    main(sys.argv)
