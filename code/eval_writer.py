"""Writer on the 37 official samples: verifier pass rate, fallback count, seconds per case, the allocation score
(must stay 37/37: the writer cannot touch numbers) and 5 cases side by side with the published text.
Run from the repository root after eval_agent.py:  python code/eval_writer.py   (needs Ollama)
"""
import csv
import json
import sys
import time
from pathlib import Path

from score_samples import diff_case
from stichtag.agent import agent, llm, parallel
from stichtag.quality import writer
from stichtag.core.ledger import DATASET

OUT = Path(__file__).resolve().parent / "runs" / "writer_eval.json"
SHOW = ["case_01", "case_02", "case_32", "case_34", "case_636"]


def one(case_id):
    start = time.time()
    row, trace = agent.run_case(case_id)
    t0 = time.time()
    row, w = writer.write(case_id, row, trace)
    llm.set_deadline(None)
    return case_id, row, w, round(time.time() - t0, 1), round(time.time() - start, 1)


def main(argv):
    with open(DATASET / "sample_output.csv", encoding="utf-8", newline="") as f:
        samples = {r["case_id"]: r for r in csv.DictReader(f)}
    results, out = {}, parallel.out_path(argv, OUT)
    for case_id, row, w, w_s, c_s in parallel.pmap(one, list(samples), parallel.workers(argv)):
        results[case_id] = {"row": row, "writer": w, "writer_seconds": w_s,
                            "case_seconds": c_s, "allocation_diffs": diff_case(samples[case_id], row)}
        print(f"{case_id} writer_fallback={w['writer_fallback']} attempts={w['attempts']} {results[case_id]['writer_seconds']}s "
              f"first violations: {w['violations'][0][:3]}", flush=True)
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(results, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    n = len(results)
    first = sum(1 for r in results.values() if r["writer"]["violations"] and not r["writer"]["violations"][0])
    passed = sum(1 for r in results.values() if not r["writer"]["writer_fallback"])
    print(f"\nverifier pass: first answer {first}/{n}, after one retry {passed}/{n}; writer_fallback {n - passed}")
    print(f"template fallbacks that pass the verifier: {sum(1 for r in results.values() if r['writer']['writer_fallback'] and not r['writer']['template_violations'])}/{n - passed}")
    print(f"seconds per case: writer {sum(r['writer_seconds'] for r in results.values()) / n:.1f}, "
          f"agent+writer {sum(r['case_seconds'] for r in results.values()) / n:.1f}")
    calls = [c for r in results.values() for c in r["writer"]["llm_calls"]]
    print(f"writer tokens per case: prompt {sum(c['prompt_eval_count'] for c in calls) / n:.0f}, output {sum(c['eval_count'] for c in calls) / n:.0f}; "
          f"model seconds per case {sum(c['duration_s'] for c in calls) / n:.1f}")
    print(f"samples still fully correct on allocations and metrics: {sum(1 for r in results.values() if not r['allocation_diffs'])}/{n}")
    for case_id in SHOW:
        ours, pub = results[case_id]["row"], samples[case_id]
        print(f"\n===== {case_id}\nPUBLISHED rationale: {pub['rationale']}\nOURS      rationale: {ours['rationale']}")
        print(f"PUBLISHED creative: {pub['creative_recommendations_json']}\nOURS      creative: "
              f"{json.dumps(ours['creative_recommendations_json'], ensure_ascii=False)}")
        pub_c = [{k: c.get(k) for k in ('status', 'finding', 'decision_rule')} for c in json.loads(pub['comparisons_json'])]
        our_c = [{k: c.get(k) for k in ('status', 'finding', 'decision_rule')} for c in ours['comparisons_json']]
        print(f"PUBLISHED comparisons: {json.dumps(pub_c, ensure_ascii=False)}\nOURS      comparisons: {json.dumps(our_c, ensure_ascii=False)}")


if __name__ == "__main__":
    main(sys.argv)
    print(parallel.cost_line())
