"""Parallel workers for the eval scripts (DECISIONS D67): an ordered thread map plus the --workers and --out options.
Default workers: 1 for ollama (one local GPU), 6 for openrouter. Each case runs in one thread from start to end, so
per-thread deadlines and counters stay per case; results come back in input order."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import llm


def workers(argv):
    return int(argv[argv.index("--workers") + 1]) if "--workers" in argv else llm.WORKERS


def out_path(argv, default):
    return Path(argv[argv.index("--out") + 1]) if "--out" in argv else default


def pmap(fn, items, n):
    """[fn(x) for x in items], run on n threads, in input order."""
    if n <= 1:
        return [fn(x) for x in items]
    with ThreadPoolExecutor(max_workers=n) as pool:
        return list(pool.map(fn, items))


def cost_line():
    """The running OpenRouter spend (printed after every stage), or a note that the provider is local."""
    if llm.LOCAL:
        return "provider ollama (local): no API cost"
    s = llm.openrouter.spend()
    return f"provider openrouter: spent ${s['total_usd']:.4f} in {s['calls']} calls so far (limit ${llm.openrouter.LIMIT_USD:.2f})"
