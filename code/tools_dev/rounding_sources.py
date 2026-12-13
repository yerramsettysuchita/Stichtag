"""Rounding, closed (DECISIONS D62). Does any text in the dataset state a pre-computed value that falls on a
half-cent of a ratio we compute, and so decide the rounding method?

1. Candidates: every ratio the engine computes for the 537 requests (cost per outcome = spend / outcomes, secondary
   rate = numerator / denominator x 100, A/B arm values, CTA per 100 playbacks), as exact fractions. A candidate is
   a half-cent if value x 100 is exactly k + 1/2.
2. Sources: every text column of every sqlite table (ad_limits reasons, ab_tests descriptions, measurement
   definitions, ...), every campaign brief, and the question text of marketing_requests.csv and the sample requests.
3. A hit is a source token equal to either rounding of a half-cent candidate (half-up 4.03 or float 4.02), or any
   three-decimal token ending in 5. Prints the counts and every hit.
Run from the repository root:  python -X utf8 code/tools_dev/rounding_sources.py
"""
import csv
import re
import sqlite3
import sys
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
from stichtag.core import engine  # noqa: E402
from stichtag.core.ledger import DATASET, build_ledger, requests  # noqa: E402
from stichtag.core.pipeline import plan_case  # noqa: E402
from stichtag.agent.tools import Tools  # noqa: E402


def candidates():
    """[(case_id, what, exact Fraction)] for every computed ratio."""
    out = []
    for case_id in requests():
        row, spec, _ = plan_case(case_id)
        for m in row["decision_metrics_json"]:
            if m.get("qualifying_outcomes"):
                out.append((case_id, "cpo", Fraction(str(m["spend_usd"])) / m["qualifying_outcomes"]))
            s = m["secondary"]
            if s.get("denominator") and s.get("numerator") is not None:
                out.append((case_id, "rate", Fraction(s["numerator"]) * 100 / s["denominator"]))
        ledger = build_ledger(case_id)
        tools = Tools(ledger, spec)
        for cid in {r["comparison_id"] for r in ledger.ab_rows.values()}:
            for arm in engine.arm_results(ledger, cid).values():
                if arm["pool"]["outcomes"]:
                    out.append((case_id, "arm_cpo", Fraction(str(arm["pool"]["spend"])) / arm["pool"]["outcomes"]))
                if arm["pool"].get("denominator") and arm["pool"].get("numerator") is not None:
                    out.append((case_id, "arm_rate", Fraction(arm["pool"]["numerator"]) * 100 / arm["pool"]["denominator"]))
        for d in ledger.deliveries:
            for seg in tools.get_video_segments(d["delivery_id"]):
                if seg["playbacks_at_start"]:
                    out.append((case_id, "cta_per_100", Fraction(seg["cta_clicks"]) * 100 / seg["playbacks_at_start"]))
    return out


def sources():
    """[(source name, text)] for every text in the dataset."""
    out = []
    for db in sorted(DATASET.glob("*.sqlite")):
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        for (table,) in con.execute("select name from sqlite_master where type='table'"):
            cols = [r[1] for r in con.execute(f"pragma table_info({table})")]
            for r in con.execute(f"select * from {table}"):
                out += [(f"{db.name}:{table}.{c}", v) for c, v in zip(cols, r) if isinstance(v, str) and re.search(r"\d\.\d", v)]
        con.close()
    out += [(f"brief:{p.name}", p.read_text(encoding="utf-8")) for p in sorted((DATASET / "campaign_briefs").glob("*.md"))]
    for name in ("marketing_requests.csv", "sample_marketing_requests.csv"):
        with open(DATASET / name, encoding="utf-8", newline="") as f:
            out += [(f"{name}:{r['case_id']}", r["question"]) for r in csv.DictReader(f)]
    return out


def main():
    cands = candidates()
    half = [(c, w, x) for c, w, x in cands if (x * 100 - Fraction(1, 2)).denominator == 1]
    targets = {}
    for c, w, x in half:
        exact = Decimal(x.numerator) / Decimal(x.denominator)
        for value in {exact.quantize(Decimal("0.01"), ROUND_HALF_UP), Decimal(str(round(float(x), 2)))}:
            targets.setdefault(f"{value:.2f}", []).append((c, w, f"{exact}"))
    srcs = sources()
    tokens = [(name, t) for name, text in srcs for t in re.findall(r"(?<![\d.])\d+\.\d+(?![\d.])", text)]
    hits = [(name, t, targets[t]) for name, t in tokens if t in targets]
    three = [(name, t) for name, t in tokens if re.fullmatch(r"\d+\.\d\d5", t)]
    print(f"ratios computed: {len(cands)}; on a half-cent: {len(half)}; distinct rounded targets: {len(targets)}")
    print(f"text sources searched: {len(srcs)} ({len({n.split(':')[0] for n, _ in srcs})} kinds); decimal tokens checked: {len(tokens)}")
    print(f"tokens equal to a half-cent rounding: {len(hits)}; three-decimal tokens ending in 5: {len(three)}")
    for name, t, why in hits[:40]:
        print(f"  HIT {name}: {t} <- {why[:3]}")
    for name, t in three[:20]:
        print(f"  HALF {name}: {t}")


if __name__ == "__main__":
    main()
