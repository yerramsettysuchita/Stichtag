"""Per-stage outcome counters (DECISIONS D41), so silent degradation shows up in every report.

Each LLM stage records one outcome per item: accepted, rejected_malformed (wrong shape or invalid JSON),
rejected_grounding (well formed but unsupported by the evidence) or fallback (the item fell back to a
deterministic value). Stages: spec_answer, spec_field, vision, compliance, claims, agent_tool, agent_case, writer.
COUNTS is the process total; case_start/case_counts keep one case's counts per thread, so they stay exact when
run_all.py runs cases in parallel workers (D67).
"""
import threading
from collections import Counter

OUTCOMES = ("accepted", "rejected_malformed", "rejected_grounding", "fallback")
COUNTS = Counter()
_lock, _local = threading.Lock(), threading.local()


def record(stage, outcome, n=1):
    with _lock:
        COUNTS[(stage, outcome)] += n
    case = getattr(_local, "case", None)
    if case is not None:
        case[(stage, outcome)] += n


def case_start():
    _local.case = Counter()


def case_counts():
    """{"stage:outcome": n} recorded by this thread since case_start()."""
    return {f"{s}:{o}": n for (s, o), n in getattr(_local, "case", Counter()).items() if n}


def report():
    """{stage: {outcome: count}} for every stage seen so far."""
    return {stage: {o: COUNTS[(stage, o)] for o in OUTCOMES} for stage in sorted({s for s, _ in COUNTS})}


def reset():
    COUNTS.clear()
