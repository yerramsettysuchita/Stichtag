"""Spec-extraction agreement on every request (500 scored + 37 samples): LLM (grounded) versus regex.
Writes code/runs/spec_eval.json and prints field-level and case-level agreement, first answer and after
the single re-ask. Needs a local Ollama server; cached calls are free on reruns.
Run from the repository root:  python code/eval_spec.py [--scored] [--workers N] [--out path]
"""
import collections
import json
import time
from pathlib import Path

import sys

from stichtag.agent import parallel, spec_llm
from stichtag.core.ledger import build_ledger, requests
from stichtag.agent.spec import extract_spec

OUT_DEFAULT = Path(__file__).resolve().parent / "runs" / "spec_eval.json"


def one(case_id):
    ledger, trace = build_ledger(case_id), []
    try:
        r = spec_llm.extract(ledger.request, extract_spec(ledger.request), spec_llm.metrics_of(ledger), trace)
    except Exception as exc:  # one bad answer never stops the measurement; it counts as full disagreement
        print(f"{case_id}: extractor error {exc!r}", flush=True)
        r = {"zero_requirement_metric": None, "first_agree": dict.fromkeys(spec_llm.FIELDS, False),
             "final_agree": dict.fromkeys(spec_llm.FIELDS, False), "disagreements": [], "rejected": [],
             "flags": [], "error": repr(exc)}
    return case_id, dict(r, template=extract_spec(ledger.request).template, llm_calls=trace)


def main(argv):
    start, ids = time.time(), list(requests())
    if "--scored" in argv:  # the 500 scored requests only (marketing_requests.csv)
        from run_all import scored_ids
        ids = scored_ids()
    results = dict(parallel.pmap(one, ids, parallel.workers(argv)))
    OUT = parallel.out_path(argv, OUT_DEFAULT)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
    n, fields = len(results), spec_llm.FIELDS
    for stage in ("first_agree", "final_agree"):
        per_field = {f: sum(r[stage][f] for r in results.values()) for f in fields}
        cases = sum(all(r[stage].values()) for r in results.values())
        print(f"\n{stage}: cases with every field agreeing {cases}/{n} ({100 * cases / n:.1f}%); "
              f"fields {sum(per_field.values())}/{n * len(fields)} ({100 * sum(per_field.values()) / (n * len(fields)):.1f}%)")
        print("   " + ", ".join(f"{f} {v}/{n}" for f, v in per_field.items() if v < n))
    kept = collections.Counter(d["field"] for r in results.values() for d in r["disagreements"])
    rejected = collections.Counter(x["field"] for r in results.values() for x in r["rejected"])
    print("regex value kept after re-ask (logged):", dict(kept))
    print("LLM values rejected by grounding:", dict(rejected))
    zero = {c: r["zero_requirement_metric"] for c, r in results.items() if r["zero_requirement_metric"]}
    print("zero_requirement_metric filled:", zero)
    calls = [c for r in results.values() for c in r["llm_calls"]]
    print(f"LLM calls {len(calls)}; tokens in/out per case {sum(c['prompt_eval_count'] for c in calls) / n:.0f}/"
          f"{sum(c['eval_count'] for c in calls) / n:.0f}; wall {time.time() - start:.0f}s")


if __name__ == "__main__":
    main(sys.argv)
    print(parallel.cost_line())
