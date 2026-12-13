"""Audit helper (not solution code): apply inferred grader rules to the 37 samples and diff against sample_output.csv."""
import sqlite3, os, sys, csv, json, collections

DS = sys.argv[1]
VERBOSE = "-v" in sys.argv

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
lims = load("ad_limits.sqlite", "ad_limits")
reqs = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(DS, "sample_marketing_requests.csv"), encoding="utf-8", newline=""))}
souts = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(DS, "sample_output.csv"), encoding="utf-8", newline=""))}

d_by_scope = collections.defaultdict(list)
for d in dels: d_by_scope[d["scope_id"]].append(d)
o_by_d = collections.defaultdict(list)
for o in outs: o_by_d[o["delivery_id"]].append(o)
s_by_d = collections.defaultdict(list)
for s in secs: s_by_d[s["delivery_id"]].append(s)
l_by_pair = collections.defaultdict(list)
for l in lims: l_by_pair[(l["scope_id"], l["ad_id"])].append(l)

def latest(rows, as_of):
    rows = [r for r in rows if r["reported_on"] <= as_of]
    return max(rows, key=lambda r: r["reported_on"]) if rows else None

def r2(x):
    return None if x is None else round(x, 2)

def metrics_for(case, r, d):
    as_of = r["as_of"]
    o = latest([x for x in o_by_d[d["delivery_id"]] if x["event"] == r["success_event"]], as_of)
    s = latest([x for x in s_by_d[d["delivery_id"]] if x["metric"] == r["secondary_metric"]], as_of)
    res = {"delivery": d["delivery_id"], "spend": d["spend_usd"], "o": o, "s": s}
    if o is None: res["p_status"] = "unavailable"; res["outcomes"] = None
    elif o["count"] is None: res["p_status"] = "pending"; res["outcomes"] = None
    else: res["p_status"] = "confirmed"; res["outcomes"] = o["count"]
    if s is None: res["s_status"] = "unavailable"; res["s_value"] = None
    elif s["numerator"] is None: res["s_status"] = "pending"; res["s_value"] = None
    elif not s["denominator"]: res["s_status"] = "unavailable"; res["s_value"] = None
    else: res["s_status"] = "confirmed"; res["s_value"] = r2(100.0 * s["numerator"] / s["denominator"])
    lim = float(r["secondary_limit_pct"]); op = r["secondary_operator"]
    if res["s_status"] == "confirmed":
        v = 100.0 * s["numerator"] / s["denominator"]
        res["meets"] = (v <= lim + 1e-9) if op == "<=" else (v >= lim - 1e-9) if op == ">=" else None
    else: res["meets"] = None
    obj = r["objective"]
    if res["p_status"] != "confirmed": res["p_value"] = None
    elif obj == "cost_per_outcome": res["p_value"] = r2(d["spend_usd"] / res["outcomes"]) if res["outcomes"] else None
    elif obj == "max_confirmed_outcomes": res["p_value"] = res["outcomes"]
    elif obj == "net_value":
        val = float(r["outcome_value_usd"] or 0); inc = float(r["incentive_cost_usd"] or 0)
        res["p_value"] = r2(res["outcomes"] * (val - inc) - d["spend_usd"])
    return res

def score(m, obj):
    if obj == "cost_per_outcome": return (m["p_value"],)
    if obj == "max_confirmed_outcomes": return (-m["p_value"],)
    if obj == "net_value": return (-(m["p_value"] / m["spend"]),)

def ad_limit(scope_id, ad_id, as_of):
    ls = [l for l in l_by_pair[(scope_id, ad_id)] if l["reported_on"] <= as_of and l["effective_on"] <= as_of]
    if not ls: return None
    return max(ls, key=lambda l: (l["effective_on"], l["reported_on"]))

total_mis = 0
for case in sorted(souts, key=lambda c: int(c.split("_")[1])):
    r = reqs[case]; o = souts[case]; obj = r["objective"]; as_of = r["as_of"]
    exp_dm = {(e["ad_variant_id"], e["scope"]["scope_id"]): e for e in json.loads(o["decision_metrics_json"])}
    exp_al = [(a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in json.loads(o["allocations_json"])]
    elig = [s for s in scopes if s["case_id"] == case and s["eligible"] == 1]
    mine = {}
    for s in elig:
        for d in d_by_scope[s["scope_id"]]:
            key = (d["ad_id"], s["scope_id"])
            if key in mine: mine[key + ("dup",)] = metrics_for(case, r, d)
            else: mine[key] = metrics_for(case, r, d)
    mis = []
    for key, e in exp_dm.items():
        m = mine.get(key)
        if m is None: mis.append(f"expected dm {key} not in my eligible set"); continue
        p, sc = e["primary"], e["secondary"]
        if p["status"] != m["p_status"]: mis.append(f"{key} p_status exp={p['status']} mine={m['p_status']}")
        if p["value"] != m["p_value"]: mis.append(f"{key} p_value exp={p['value']} mine={m['p_value']} (spend={m['spend']} outcomes={m['outcomes']})")
        if sc["status"] != m["s_status"]: mis.append(f"{key} s_status exp={sc['status']} mine={m['s_status']}")
        if sc["value"] != m["s_value"]: mis.append(f"{key} s_value exp={sc['value']} mine={m['s_value']}")
        if sc["meets_limit"] != m["meets"]: mis.append(f"{key} meets exp={sc['meets_limit']} mine={m['meets']}")
        if "spend_usd" in e and e["spend_usd"] != m["spend"]: mis.append(f"{key} spend exp={e['spend_usd']} mine={m['spend']}")
        if "qualifying_outcomes" in e and e["qualifying_outcomes"] != m["outcomes"]: mis.append(f"{key} outcomes exp={e['qualifying_outcomes']} mine={m['outcomes']}")
        if sc.get("limit") is not None and float(sc["limit"]) != float(r["secondary_limit_pct"]): mis.append(f"{key} limit exp={sc['limit']} req={r['secondary_limit_pct']}")
        if sc.get("operator") != r["secondary_operator"]: mis.append(f"{key} operator exp={sc.get('operator')} req={r['secondary_operator']}")
    extra = [k for k in mine if k not in exp_dm]
    # allocation v1: per eligible scope pick best qualifying ad; amount=min(cap, adlimit, remaining); scopes in order of best score
    budget = float(r["budget_usd"])
    cands = []
    for k, m in mine.items():
        if len(k) != 2: continue
        if m["p_status"] == "confirmed" and m["meets"] is True and m["p_value"] is not None:
            lim = ad_limit(k[1], k[0], as_of)
            cands.append((score(m, obj), k[1], k[0], lim))
    cands.sort(key=lambda x: x[0])
    rem = budget; my_al = []; scope_left = {s["scope_id"]: (s["max_spend_usd"] if s["max_spend_usd"] is not None else float("inf")) for s in elig}
    for sc_, sid, ad_id, lim in cands:
        cap = scope_left[sid]
        if lim is not None and lim["max_spend_usd"] is not None: cap = min(cap, lim["max_spend_usd"])
        amt = min(cap, rem)
        if amt > 0:
            my_al.append((ad_id, sid, int(amt) if float(amt).is_integer() else amt)); rem -= amt; scope_left[sid] -= amt
    exp_order = [(a, s) for a, s, _ in exp_al]; my_order = [(a, s) for a, s, _ in my_al]
    if exp_order != my_order and sorted(exp_order) == sorted(my_order): print(f"      NOTE {case}: allocation ORDER differs exp={exp_order} mine={my_order}")
    lim_rows = sorted({l["limit_id"]: l for k in mine if len(k) == 2 for l in l_by_pair[(k[1], k[0])]}.values(), key=lambda l: l["limit_id"])
    for l in lim_rows:
        used = any(c[3] is not None and c[3]["limit_id"] == l["limit_id"] for c in cands)
        print(f"      LIMIT {l['limit_id']} {l['scope_id']} {l['ad_id']} max={l['max_spend_usd']} rc={l['remaining_capacity']} eff={l['effective_on']} rep={l['reported_on']} as_of={as_of} applied={used} | {l['reason'][:150]}")
    ok_al = sorted(my_al) == sorted(exp_al)
    ok_un = float(o["unallocated_budget_usd"]) == rem
    status = "OK " if not mis and ok_al and ok_un else "MIS"
    print(f"[{status}] {case} obj={obj} dm_exp={len(exp_dm)} dm_mine={len(mine)} extra_mine={extra}")
    if not ok_al or not ok_un:
        print(f"      alloc exp={exp_al} unalloc={o['unallocated_budget_usd']} | mine={my_al} unalloc={rem} | cands={cands}")
    for x in mis: print("      " + x)
    total_mis += (status == "MIS")
print("cases with mismatches:", total_mis)
