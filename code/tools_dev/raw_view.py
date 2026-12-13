"""Raw evidence viewer for hand derivations. Reads the SQLite tables directly and never imports
the stichtag engine, so gold answers stay independent of the code under test.

Usage (repo root): python -X utf8 code/tools_dev/raw_view.py case_70 [case_74 ...]
Marks: '>' = published after as_of (not usable), 'P' = pending (NULL value)."""
import csv
import sqlite3
import sys
from pathlib import Path

DS = Path(__file__).resolve().parents[2] / "dataset"


def rows(db, sql, args=()):
    con = sqlite3.connect(f"file:{DS / db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    out = [dict(r) for r in con.execute(sql, args)]
    con.close()
    return out


REQ = {}
for name in ("sample_marketing_requests.csv", "marketing_requests.csv"):
    with open(DS / name, encoding="utf-8", newline="") as f:
        REQ.update({r["case_id"]: r for r in csv.DictReader(f)})

for case in sys.argv[1:]:
    r, cut = REQ[case], REQ[case]["as_of"]
    print("=" * 100)
    print(f"{case} {r['campaign_id']} as_of={cut} deadline={r['decision_deadline']} budget={r['budget_usd']} "
          f"obj={r['objective']} event={r['success_event']} value={r['outcome_value_usd']!r} incentive={r['incentive_cost_usd']!r} "
          f"| {r['secondary_metric']} {r['secondary_operator']} {r['secondary_limit_pct']}")
    print("Q:", r["question"])
    ads_seen = set()
    for s in rows("case_scopes.sqlite", "select * from case_scopes where case_id=? order by scope_id", (case,)):
        tag = "ELIGIBLE" if s["eligible"] else "inelig."
        print(f" {tag} {s['scope_id']} {s['region']} | {s['audience'][:60]} | {s['platform']}/{s['channel']} "
              f"{s['device']}/{s['os']} {s['language']} {s['age_band']} | cap={s['max_spend_usd']}")
        for d in rows("delivery_report.sqlite", "select * from delivery_report where scope_id=? order by delivery_date, delivery_id", (s["scope_id"],)):
            ads_seen.add(d["ad_id"])
            fut = " >DELIVERED AFTER CUTOFF" if d["delivery_date"] > cut else ""
            print(f"    {d['delivery_id']} {d['delivery_date']} {d['ad_id']} spend={d['spend_usd']} impr={d['impressions']} clk={d['clicks']}{fut}")
            if not s["eligible"]:
                outs = [o for o in rows("outcome_reports.sqlite", "select * from outcome_reports where delivery_id=? and event=?", (d["delivery_id"], r["success_event"]))]
                print("       (ineligible) outcomes:", [(o["report_id"], o["count"], o["reported_on"]) for o in outs])
                continue
            for o in rows("outcome_reports.sqlite", "select * from outcome_reports where delivery_id=? order by reported_on", (d["delivery_id"],)):
                if o["event"] != r["success_event"] and o["stage"] == "funnel" and "planning_deck" not in o["event"]:
                    continue
                mark = ">" if o["reported_on"] > cut else ("P" if o["count"] is None else " ")
                print(f"      O{mark} {o['report_id']} {o['stage']}:{o['event']} n={o['count']} rep={o['reported_on']} "
                      f"settles={o['settles_on']} | {(o['measurement_definition'] or '')[:110]}")
            for x in rows("secondary_reports.sqlite", "select * from secondary_reports where delivery_id=? order by reported_on", (d["delivery_id"],)):
                mark = ">" if x["reported_on"] > cut else ("P" if x["numerator"] is None else " ")
                print(f"      S{mark} {x['report_id']} {x['metric']} {x['numerator']}/{x['denominator']} win={x['window_days']} "
                      f"rep={x['reported_on']} settles={x['settles_on']}")
            for a in rows("ab_tests.sqlite", "select * from ab_tests where delivery_id=?", (d["delivery_id"],)):
                mark = ">" if a["reported_on"] > cut else " "
                print(f"      AB{mark} {a['comparison_id']} {a['arm_id']} rep={a['reported_on']}\n          assign: {a['assignment_method']}"
                      f"\n          changed: {a['changed_element']}\n          fixed: {a['held_fixed']}")
            for v in rows("video_segment_metrics.sqlite", "select * from video_segment_metrics where delivery_id=? order by segment_start_ms", (d["delivery_id"],)):
                mark = ">" if v["reported_on"] > cut else " "
                print(f"      V{mark} {v['segment_report_id']} {v['segment_start_ms']}-{v['segment_end_ms']}ms start={v['playbacks_at_start']} "
                      f"end={v['playbacks_at_end']} cta={v['cta_clicks']}")
        if s["eligible"]:
            for l in rows("ad_limits.sqlite", "select * from ad_limits where scope_id=? order by ad_id, effective_on", (s["scope_id"],)):
                mark = ">" if max(l["effective_on"], l["reported_on"]) > cut else " "
                print(f"    L{mark} {l['limit_id']} {l['ad_id']} max={l['max_spend_usd']} rc={l['remaining_capacity']} "
                      f"eff={l['effective_on']} rep={l['reported_on']} | {l['reason']}")
    for a in rows("ads.sqlite", "select * from ads where campaign_id=? order by ad_id", (r["campaign_id"],)):
        if a["ad_id"] in ads_seen or a["ad_source"] == "peer":
            media = " + ".join(p.split("/")[-1] for p in a["media_path"].split("\n") if p.strip()) or "(text only)"
            print(f"  AD {a['ad_id']} [{a['ad_source']}] cta={a['cta']!r} media={media}\n      copy: {a['ad_copy']!r}")
