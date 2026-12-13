"""Run the Phase 2A agent on the 37 samples and every gold case, then report scores and agent statistics.
Writes code/runs/traces/<case>.json and code/runs/agent_dev.csv (scored cases only, for compare_baseline.py --subset).
Run from the repository root:  python code/eval_agent.py   (needs Ollama; cached reruns are free)
"""
import collections
import csv
import json
import sys
import time
from pathlib import Path

from score_samples import GOLD, diff_case, independent, score
from stichtag.core import counters
from stichtag.agent import parallel
from stichtag.agent.agent import run_case
from stichtag.core.ledger import DATASET
from stichtag.core.output import write_rows

RUNS = Path(__file__).resolve().parent / "runs"


def main(argv):
    with open(DATASET / "sample_output.csv", encoding="utf-8", newline="") as f:
        samples = {r["case_id"]: r for r in csv.DictReader(f)}
    gold = {g["case_id"]: g for g in json.loads((GOLD / "extra_gold.json").read_text(encoding="utf-8"))["cases"]}
    indep = {i["case_id"]: i for i in independent()}
    cases = list(samples) + sorted(set(gold) | set(indep), key=lambda c: int(c.split("_")[1]))
    rows, traces, start = {}, {}, time.time()
    (RUNS / "traces").mkdir(parents=True, exist_ok=True)
    for i, (case_id, (row, trace)) in enumerate(zip(cases, parallel.pmap(run_case, cases, parallel.workers(argv))), 1):
        rows[case_id], traces[case_id] = row, trace
        (RUNS / "traces" / f"{case_id}.json").write_text(json.dumps(traces[case_id], indent=1, default=str), encoding="utf-8")
        t = traces[case_id]
        print(f"{i:3}/{len(cases)} {case_id} fallback={t['fallback']} calls={t['tool_calls']} plans={t['plan_attempts']} "
              f"{t['seconds']}s {t['fallback_reason'] or ''}", flush=True)
    write_rows(RUNS / "agent_dev.csv", [rows[c] for c in cases if c not in samples])
    (RUNS / "agent_eval_rows.json").write_text(json.dumps({"rows": rows, "fallback": {c: t["fallback"] for c, t in traces.items()},
                                                           "fallback_reasons": {c: t["fallback_reason"] for c, t in traces.items()}},
                                                          default=str), encoding="utf-8")  # read by the overnight gate

    score("OFFICIAL SAMPLES (agent)", [(c, "", samples[c], rows[c]) for c in samples])
    score("HAND-DERIVED GOLD (agent)", [(c, g["template"], g, rows[c]) for c, g in gold.items()])
    score("HAND-DERIVED GOLD, BLIND ONLY (agent)", [(c, g["template"], g, rows[c]) for c, g in gold.items() if g["blind"]])
    score("INDEPENDENT GOLD (agent)", [(c, "", g, rows[c]) for c, g in indep.items()])
    for c, g in list(gold.items()) + list(indep.items()):
        for d in diff_case(g, rows[c]):
            print(f"   miss {c}: {d}")

    n, ts = len(cases), list(traces.values())
    fallbacks = [t for t in ts if t["fallback"]]
    print(f"\nagent_led_success_rate: {n - len(fallbacks)}/{n} = {100 * (n - len(fallbacks)) / n:.1f}%")
    print("fallback reasons:", dict(collections.Counter(t["fallback_reason"] for t in fallbacks)) or "none")
    calls = [c for t in ts for c in t["llm_calls"]]
    print(f"average tool calls {sum(t['tool_calls'] for t in ts) / n:.1f}; plan attempts {sum(t['plan_attempts'] for t in ts) / n:.2f}; "
          f"LLM calls {len(calls) / n:.1f} per case")
    print(f"model seconds per case (sum of original call durations, cached or not) {sum(c['duration_s'] for c in calls) / n:.1f}; "
          f"wall this run {time.time() - start:.0f}s total")
    print(f"tokens per case: prompt {sum(c['prompt_eval_count'] for c in calls) / n:.0f}, output {sum(c['eval_count'] for c in calls) / n:.0f}")
    print("per-stage counters:", json.dumps(counters.report()))
    used = collections.Counter(e["tool"] for t in ts for e in t["events"])
    print("tool use:", dict(used))
    labels = collections.Counter(c["label"] for t in ts if t["claims"] for c in t["claims"]["claims"])
    print(f"claim checks run {sum(1 for t in ts if t['claims'])}; labels {dict(labels)}; "
          f"cases with a contradicted claim record {sum(1 for t in ts if t['claims'] and t['claims']['contradicted_record_ids'])}")


if __name__ == "__main__":
    main(sys.argv)
    print(parallel.cost_line())
