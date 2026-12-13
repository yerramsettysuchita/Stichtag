"""Can any official sample tell Decimal half-even from Python's float round()? (Phase 1C, task 3)

For every sample case it builds candidate quantities from the raw tables (CPO, rate, per-$100,
pooled pairs, net per dollar, CTA per 100), rounds each both ways, keeps the ones where the two
methods differ, and checks whether either rounded value appears in that sample's published answer.
Usage (repo root): python -X utf8 code/tools_dev/rounding_check.py"""
import csv
import itertools
import re
import sqlite3
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

DS = Path(__file__).resolve().parents[2] / "dataset"


def rows(db, sql, args=()):
    con = sqlite3.connect(f"file:{DS / db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    out = [dict(r) for r in con.execute(sql, args)]
    con.close()
    return out


def both(num, den, scale=1):
    """(Decimal half-even, plain Python float) rounding of num / den * scale to 2 decimals."""
    dec = (Decimal(str(num)) * scale / Decimal(str(den))).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    return float(dec), round(num / den * scale, 2)


reqs = {r["case_id"]: r for r in csv.DictReader(open(DS / "sample_marketing_requests.csv", encoding="utf-8", newline=""))}
outs = {r["case_id"]: r for r in csv.DictReader(open(DS / "sample_output.csv", encoding="utf-8", newline=""))}
checked = discriminating = 0
for cid, req in reqs.items():
    published = " ".join(outs[cid].values())
    shown = {float(x) for x in re.findall(r"(?<![\w.])\d+\.\d{1,2}(?!\d)", published)}
    scopes = [s["scope_id"] for s in rows("case_scopes.sqlite", "select scope_id from case_scopes where case_id=?", (cid,))]
    dels = [d for s in scopes for d in rows("delivery_report.sqlite", "select * from delivery_report where scope_id=?", (s,))]
    facts = []  # (label, numerator, denominator, scale)
    for d in dels:
        o = [x for x in rows("outcome_reports.sqlite", "select * from outcome_reports where delivery_id=? and reported_on<=?",
                             (d["delivery_id"], req["as_of"])) if x["count"]]
        s = [x for x in rows("secondary_reports.sqlite", "select * from secondary_reports where delivery_id=? and reported_on<=?",
                             (d["delivery_id"], req["as_of"])) if x["numerator"] is not None and x["denominator"]]
        for x in o:
            facts += [(f"{d['delivery_id']} cpo", d["spend_usd"], x["count"], 1), (f"{d['delivery_id']} per$100", x["count"], d["spend_usd"], 100)]
        for x in s:
            facts += [(f"{d['delivery_id']} rate", x["numerator"], x["denominator"], 100),
                      (f"{d['delivery_id']} rate+1", x["numerator"] + 1, x["denominator"], 100),
                      (f"{d['delivery_id']} rate+1/den+1", x["numerator"] + 1, x["denominator"] + 1, 100)]
        for v in rows("video_segment_metrics.sqlite", "select * from video_segment_metrics where delivery_id=?", (d["delivery_id"],)):
            facts.append((f"{v['segment_report_id']} cta/100", v["cta_clicks"], v["playbacks_at_start"], 100))
    pairs = [(d, x) for d in dels for x in rows("outcome_reports.sqlite", "select * from outcome_reports where delivery_id=? and "
                                                  "event=? and reported_on<=?", (d["delivery_id"], req["success_event"], req["as_of"])) if x["count"]]
    for (d1, o1), (d2, o2) in itertools.combinations(pairs, 2):
        facts.append((f"pooled {d1['delivery_id']}+{d2['delivery_id']}", d1["spend_usd"] + d2["spend_usd"], o1["count"] + o2["count"], 1))
        if req["outcome_value_usd"]:
            for d, o in ((d1, o1), (d2, o2)):
                net = o["count"] * float(req["outcome_value_usd"]) - d["spend_usd"]
                facts.append((f"{d['delivery_id']} net/$", net, d["spend_usd"], 1))
    for label, num, den, scale in facts:
        checked += 1
        dec, flt = both(num, den, scale)
        if dec != flt:
            discriminating += 1
            hit = [v for v in (dec, flt) if v in shown]
            print(f"{cid} {label}: exact {Decimal(str(num)) * scale / Decimal(str(den))} -> half-even {dec}, float {flt}; "
                  f"published shows {hit or 'neither'}")
print(f"candidates checked: {checked}; discriminating (methods differ): {discriminating}")
