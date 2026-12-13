"""The one command that produces the submission (DECISIONS D83). Run from the repository root:

    python code/main.py [--workers N] [--dry-run] [--refine]

It runs, in order, and stops at the first step that fails:
  1. code/run_all.py      every scored request: agent (judgments), engine (numbers), writer (text); checkpointed and
                          resumable; writes output.csv only when all 500 rows pass the invariants, schema and contract.
  2. only with --refine (off by default, D85): refine.py --proof (the critic loop on the samples and gold must turn no
     correct decision wrong), then refine.py (at most 2 critic rounds on flagged cases).
  3. refine.py --audit-only   the final audit of output.csv (docs/RESULTS_AUDIT.md).
Configuration is the environment (README). The provider defaults to OpenRouter when OPENROUTER_API_KEY is set, else
Ollama. A clean run starts without the checkpoints in code/runs/ (full_rows.jsonl, proof/, refine_rows.jsonl).

--dry-run replays everything from the LLM cache only, into a temporary folder (nothing in the repository changes),
counts the calls that are not in the cache, and projects their cost from the per-purpose average cost of the calls
recorded in code/traces/ (a miss stops its case's chain early, so the projection uses each purpose's cost per case).
"""
import json
import os
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("STICHTAG_PROVIDER", "openrouter" if os.environ.get("OPENROUTER_API_KEY") else "ollama")
if "--dry-run" in sys.argv:
    os.environ["STICHTAG_CACHE_ONLY"] = "1"

import refine  # noqa: E402
import run_all  # noqa: E402
from stichtag.agent import llm, parallel  # noqa: E402
from stichtag.quality import auditor  # noqa: E402

CODE = Path(__file__).resolve().parent
REFINE_COST_PER_FLAGGED = 0.0033  # measured: refine of 284 flagged cases cost $0.94 on 2026-12-13 (BENCHMARKS)


def cost_per_case_by_purpose(traces):
    """{purpose: average cost per case that used it} from the recorded calls (cached or not: the cold cost)."""
    per = defaultdict(lambda: [0.0, set()])
    for path in traces.glob("*.jsonl"):
        for x in (json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()):
            if x.get("type") == "llm" and x.get("cost_usd"):
                per[x["llm"]][0] += x["cost_usd"]
                per[x["llm"]][1].add(path.stem)
    return {p: total / max(len(cases), 1) for p, (total, cases) in per.items()}


def dry_run(workers):
    work = Path(tempfile.mkdtemp(prefix="stichtag-dry-"))
    ids, proof_ids, with_refine = run_all.scored_ids(), list(refine.expected_answers()), "--refine" in sys.argv
    stages = {}
    for name, cases in (("full run", ids),) + ((("proof", proof_ids),) if with_refine else ()):
        before = len(llm.MISSES)
        done = run_all.run(cases, checkpoint=work / name / "rows.jsonl", traces=work / name / "traces", workers=workers)
        flagged = sum(a["flagged"] for a in auditor.audit(
            {c: done[c] for c in cases if c in done}, lambda c: refine.read_lines(work / name / "traces" / f"{c}.jsonl"),
            auditor.load_baseline()).values())
        stages[name] = (Counter(m["purpose"] for m in llm.MISSES[before:]), flagged if with_refine else 0)
        writers = [next((x for x in refine.read_lines(p) if x.get("type") == "writer"), {}) for p in (work / name / "traces").glob("*.jsonl")]
        unknown = sum(bool(w.get("writer_fallback")) and any("cache miss" in str(v) for v in w.get("violations") or []) for w in writers)
        certain = sum(bool(w.get("writer_fallback")) for w in writers) - unknown
        print(f"{name}: template rows certain {certain} (cached replies that still fail), outcome unknown {unknown} (writer not in cache)")
    rates = cost_per_case_by_purpose(run_all.TRACES)
    total = 0.0
    for name, (misses, flagged) in stages.items():
        cost = sum(n * rates.get(p, 0.002) for p, n in misses.items()) + flagged * REFINE_COST_PER_FLAGGED
        total += cost
        print(f"{name}: calls not in the cache {dict(misses)}; flagged for refine {flagged}; projected ${cost:.3f}")
    print(f"PROJECTED new spend for a full run of main.py: ${total:.2f} (dry run in {work}; nothing in the repository changed)")
    return total


def main(argv):
    workers = parallel.workers(argv)
    if "--dry-run" in argv:
        dry_run(workers)
        return 0
    code = run_all.main([argv[0], "--workers", str(workers)])
    print(f"full run: exit {code}; {parallel.cost_line()}", flush=True)
    if code != 0:
        return code
    if "--refine" in argv and os.environ.get("STICHTAG_AGENT", "on") != "off":  # D85: refine is off by default
        proof = refine.main([argv[0], "--proof"])
        print(f"critic proof: exit {proof}; {parallel.cost_line()}", flush=True)
        if proof == 0:
            print(f"refine: exit {refine.main([argv[0]])}; {parallel.cost_line()}", flush=True)
    audit = refine.main([argv[0], "--audit-only"])
    print(f"final audit: exit {audit}; {parallel.cost_line()}", flush=True)
    return audit


if __name__ == "__main__":
    sys.exit(main(sys.argv))
