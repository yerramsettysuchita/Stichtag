"""Local-model compliance agreement with the development reference labels, per group (text, metadata, vision).
The labels (code/gold/compliance_dev_labels.json) are read here only, never at runtime.
Run from the repository root:  python code/eval_compliance.py   (needs Ollama; cached reruns are free)
"""
import collections
import json
import sys
import time
from pathlib import Path

from stichtag.agent import compliance, parallel, spec_llm

from stichtag.core import counters
from stichtag.core.ledger import build_ledger
from stichtag.agent.manifest import all_entries

GOLD = Path(__file__).resolve().parent / "gold" / "compliance_dev_labels.json"
OUT = Path(__file__).resolve().parent / "runs" / "compliance_eval.json"


def judge(item):
    case_id, label = item
    trace = []
    try:  # one failing case is recorded as a disagreement, never a stop
        got = compliance.decide(case_id, spec_llm.metrics_of(build_ledger(case_id)), trace)
    except Exception as exc:
        got = {"error": repr(exc)[:200]}
    return case_id, label, got, trace


def main(argv):
    labels, results, start = json.loads(GOLD.read_text(encoding="utf-8"))["cases"], {}, time.time()
    if "--group" in argv:  # e.g. --group vision: measure one compliance group only
        labels = {c: x for c, x in labels.items() if x["group"] == argv[argv.index("--group") + 1]}
    out = parallel.out_path(argv, OUT)
    tally = collections.defaultdict(lambda: [0, 0])
    for case_id, label, got, trace in parallel.pmap(judge, list(labels.items()), parallel.workers(argv)):
        key = "zero_requirement_metric" if "zero_requirement_metric" in label else "compliant_ads"
        ok = got.get(key) == label[key]
        tally[label["group"]][0] += ok
        tally[label["group"]][1] += 1
        results[case_id] = {"group": label["group"], "agree": ok, "label": label[key], "model": got.get(key),
                            "error": got.get("error"), "verified_twice": got.get("verified_twice"), "escalation": got.get("escalation"),
                            "decisions": got.get("decisions"), "llm_calls": trace}
        print(f"{'OK  ' if ok else 'DIFF'} {case_id} [{label['group']}] label {label[key]} model {got.get(key)}", flush=True)
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
    print("\nagreement with the dev labels per group:")
    for group in ("text", "metadata", "vision"):
        ok, n = tally[group]
        print(f"   {group:9} {ok}/{n}")
    calls = [c for r in results.values() for c in r["llm_calls"]]
    by = collections.Counter(c["llm"] for c in calls)
    print("per-stage counters:", json.dumps(counters.report()))
    print(f"LLM calls {dict(by)}; uncached now: {sum(not c['cached'] for c in calls)}; wall {time.time() - start:.0f}s; "
          f"manifest cases {len(all_entries())}")


if __name__ == "__main__":
    main(sys.argv)
    print(parallel.cost_line())
