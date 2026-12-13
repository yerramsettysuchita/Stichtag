"""Audit helper: dump all raw evidence for a case next to its worked sample output (read-only)."""
import sqlite3, os, sys, csv, json, collections

DS = sys.argv[1]
CASES = sys.argv[2].split(",")
SHOW_OUT = len(sys.argv) <= 3 or sys.argv[3] != "noout"

def load(db, table):
    con = sqlite3.connect(f"file:{os.path.join(DS, db)}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(f"select * from {table}")]
    con.close()
    return rows

ads = {a["ad_id"]: a for a in load("ads.sqlite", "ads")}
scopes = load("case_scopes.sqlite", "case_scopes")
dels = load("delivery_report.sqlite", "delivery_report")
outs = load("outcome_reports.sqlite", "outcome_reports")
secs = load("secondary_reports.sqlite", "secondary_reports")
abt = load("ab_tests.sqlite", "ab_tests")
lims = load("ad_limits.sqlite", "ad_limits")
vsm = load("video_segment_metrics.sqlite", "video_segment_metrics")
reqs = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(DS, "marketing_requests.csv"), encoding="utf-8", newline=""))}
reqs.update({r["case_id"]: r for r in csv.DictReader(open(os.path.join(DS, "sample_marketing_requests.csv"), encoding="utf-8", newline=""))})
souts = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(DS, "sample_output.csv"), encoding="utf-8", newline=""))}

d_by_scope = collections.defaultdict(list)
for d in dels: d_by_scope[d["scope_id"]].append(d)
o_by_d = collections.defaultdict(list)
for o in outs: o_by_d[o["delivery_id"]].append(o)
s_by_d = collections.defaultdict(list)
for s in secs: s_by_d[s["delivery_id"]].append(s)
l_by_pair = collections.defaultdict(list)
for l in lims: l_by_pair[(l["scope_id"], l["ad_id"])].append(l)
ab_by_d = {a["delivery_id"]: a for a in abt}
v_by_d = collections.defaultdict(list)
for v in vsm: v_by_d[v["delivery_id"]].append(v)

def fmt_delivery(d, indent="    "):
    a = ads[d["ad_id"]]
    print(f"{indent}{d['delivery_id']} {d['delivery_date']} {d['ad_id']}({a['ad_source']}) impr={d['impressions']} clk={d['clicks']} int={d['interactions']} vstart={d['video_starts']} spend={d['spend_usd']}")
    for o in sorted(o_by_d[d["delivery_id"]], key=lambda x: (x["reported_on"], x["stage"], x["event"])):
        md = f" | def: {o['measurement_definition']}" if o["measurement_definition"] else ""
        print(f"{indent}  O {o['report_id']} {o['stage']}:{o['event']} count={o['count']} rep={o['reported_on']} settles={o['settles_on']}{md}")
    for s in sorted(s_by_d[d["delivery_id"]], key=lambda x: x["reported_on"]):
        rate = f"{100*s['numerator']/s['denominator']:.4f}%" if s["numerator"] is not None and s["denominator"] else "n/a"
        print(f"{indent}  S {s['report_id']} {s['metric']} {s['numerator']}/{s['denominator']}={rate} win={s['window_days']} rep={s['reported_on']} settles={s['settles_on']}")
    if d["delivery_id"] in ab_by_d:
        x = ab_by_d[d["delivery_id"]]
        print(f"{indent}  AB {x['comparison_id']} {x['arm_id']} rep={x['reported_on']}")
        print(f"{indent}     assignment: {x['assignment_method']}")
        print(f"{indent}     changed: {x['changed_element']}")
        print(f"{indent}     held_fixed: {x['held_fixed']}")
    for v in sorted(v_by_d[d["delivery_id"]], key=lambda x: x["segment_start_ms"]):
        print(f"{indent}  V {v['segment_report_id']} {v['segment_start_ms']}-{v['segment_end_ms']}ms start={v['playbacks_at_start']} end={v['playbacks_at_end']} cta={v['cta_clicks']} rep={v['reported_on']}")

for case in CASES:
    r = reqs[case]
    print("=" * 110)
    print(f"{case} {r['campaign_id']} as_of={r['as_of']} deadline={r['decision_deadline']} budget={r['budget_usd']} obj={r['objective']} event={r['success_event']} value={r['outcome_value_usd']!r} incentive={r['incentive_cost_usd']!r} sec={r['secondary_metric']} {r['secondary_operator']} {r['secondary_limit_pct']}")
    print("Q:", r["question"])
    cs = [s for s in scopes if s["case_id"] == case]
    used_ads = set()
    for s in sorted(cs, key=lambda x: int(x["scope_id"].split("_")[1])):
        print(f"  SCOPE {s['scope_id']} {s['country']}/{s['region']} | {s['audience']} | {s['platform']}/{s['channel']} {s['device']}/{s['os']} lang={s['language']} age={s['age_band']} | eligible={s['eligible']} cap={s['max_spend_usd']}")
        for d in sorted(d_by_scope[s["scope_id"]], key=lambda x: (x["delivery_date"], x["delivery_id"])):
            used_ads.add(d["ad_id"])
            fmt_delivery(d)
        pairs = sorted({(s["scope_id"], d["ad_id"]) for d in d_by_scope[s["scope_id"]]})
        for p in pairs:
            for l in sorted(l_by_pair[p], key=lambda x: (x["effective_on"], x["reported_on"])):
                print(f"    L {l['limit_id']} {l['ad_id']} max_spend={l['max_spend_usd']} remaining_capacity={l['remaining_capacity']} eff={l['effective_on']} rep={l['reported_on']} | {l['reason']}")
    peers = [a for a in ads.values() if a["campaign_id"] == r["campaign_id"] and a["ad_source"] == "peer"]
    for a in sorted(peers, key=lambda x: x["ad_id"]):
        print(f"  PEER AD {a['ad_id']} {a['brand']} cta={a['cta']} media={a['media_path']!r}")
        print(f"     copy: {a['ad_copy']}")
        for d in dels:
            if d["ad_id"] == a["ad_id"]:
                s = next(x for x in scopes if x["scope_id"] == d["scope_id"])
                print(f"    peer scope {s['scope_id']} {s['country']}/{s['region']} | {s['audience']} | {s['platform']}/{s['channel']} {s['device']}/{s['os']} lang={s['language']} age={s['age_band']}")
                fmt_delivery(d, "      ")
    for ad_id in sorted(used_ads, key=lambda x: int(x.split("_")[1])):
        a = ads[ad_id]
        print(f"  AD {ad_id} {a['brand']} src={a['ad_source']} cta={a['cta']!r} media={a['media_path']!r}")
        print(f"     copy: {a['ad_copy']!r}")
    if SHOW_OUT and case in souts:
        o = souts[case]
        print("  --- SAMPLE OUTPUT ---")
        for col in ["allocations_json", "unallocated_budget_usd", "decision_metrics_json", "creative_recommendations_json", "comparisons_json", "evidence_refs_json", "rationale"]:
            v = o[col]
            if col.endswith("_json"):
                arr = json.loads(v)
                print(f"  {col}: ({len(arr)} entries)")
                for e in arr:
                    print("     " + json.dumps(e, ensure_ascii=False))
            else:
                print(f"  {col}: {v}")
