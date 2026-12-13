"""Audit helper: join integrity, orphans, duplicates across dataset tables (read-only)."""
import sqlite3, os, sys, csv, collections

DS = sys.argv[1]
def load(db, table):
    con = sqlite3.connect(f"file:{os.path.join(DS, db)}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    rows = [dict(r) for r in con.execute(f"select * from {table}")]
    con.close()
    return rows

ads = load("ads.sqlite", "ads")
scopes = load("case_scopes.sqlite", "case_scopes")
dels = load("delivery_report.sqlite", "delivery_report")
outs = load("outcome_reports.sqlite", "outcome_reports")
secs = load("secondary_reports.sqlite", "secondary_reports")
abt = load("ab_tests.sqlite", "ab_tests")
lims = load("ad_limits.sqlite", "ad_limits")
vsm = load("video_segment_metrics.sqlite", "video_segment_metrics")
reqs = list(csv.DictReader(open(os.path.join(DS, "marketing_requests.csv"), encoding="utf-8", newline="")))
sreqs = list(csv.DictReader(open(os.path.join(DS, "sample_marketing_requests.csv"), encoding="utf-8", newline="")))
souts = list(csv.DictReader(open(os.path.join(DS, "sample_output.csv"), encoding="utf-8", newline="")))

ad_by = {a["ad_id"]: a for a in ads}
sc_by = {s["scope_id"]: s for s in scopes}
del_by = {d["delivery_id"]: d for d in dels}
req_by = {r["case_id"]: r for r in reqs}
sreq_by = {r["case_id"]: r for r in sreqs}

def report(name, bad):
    print(f"[{'OK ' if not bad else 'BAD'}] {name}: {len(bad)} problem(s)" + (f" -> {bad[:50]}" if bad else ""))

print("== Counts: ads", len(ads), "scopes", len(scopes), "deliveries", len(dels), "outcomes", len(outs), "secondary", len(secs),
      "ab_rows", len(abt), "limits", len(lims), "segments", len(vsm), "requests", len(reqs), "sample_requests", len(sreqs), "sample_outputs", len(souts))

print("\n== Join integrity")
report("delivery.scope_id in case_scopes", [d["delivery_id"] for d in dels if d["scope_id"] not in sc_by])
report("delivery.ad_id in ads", [d["delivery_id"] for d in dels if d["ad_id"] not in ad_by])
report("outcome.delivery_id in delivery_report", [o["report_id"] for o in outs if o["delivery_id"] not in del_by])
report("secondary.delivery_id in delivery_report", [o["report_id"] for o in secs if o["delivery_id"] not in del_by])
report("ab_tests.delivery_id in delivery_report", [(o["comparison_id"], o["delivery_id"]) for o in abt if o["delivery_id"] not in del_by])
report("video_segment.delivery_id in delivery_report", [o["segment_report_id"] for o in vsm if o["delivery_id"] not in del_by])
report("ad_limits.scope_id in case_scopes", [l["limit_id"] for l in lims if l["scope_id"] not in sc_by])
report("ad_limits.ad_id in ads", [l["limit_id"] for l in lims if l["ad_id"] not in ad_by])
media_missing = [(a["ad_id"], a["media_path"]) for a in ads if a["media_path"] and not os.path.exists(os.path.join(DS, a["media_path"]))]
report("ads.media_path exists on disk (non-empty paths)", media_missing)
print("   ads with empty media_path:", [(a["ad_id"], a["campaign_id"], a["ad_source"], a["brand"]) for a in ads if not a["media_path"]])
on_disk = set()
for root, _, files in os.walk(os.path.join(DS, "media")):
    for f in files:
        on_disk.add(os.path.relpath(os.path.join(root, f), DS).replace(os.sep, "/"))
referenced = {a["media_path"] for a in ads if a["media_path"]}
report("media files on disk referenced by an ad", sorted(on_disk - referenced))

all_case_ids = set(req_by) | set(sreq_by)
report("sample/scored case_id overlap (should be empty)", sorted(set(req_by) & set(sreq_by)))
report("case_scopes.case_id (non-null) in requests", sorted({s["case_id"] for s in scopes if s["case_id"] and s["case_id"] not in all_case_ids}))
report("every scored request has >=1 scope", sorted(c for c in req_by if not any(s["case_id"] == c for s in scopes)))
report("every sample request has >=1 scope", sorted(c for c in sreq_by if not any(s["case_id"] == c for s in scopes)))
report("sample_output case_ids == sample request case_ids", sorted(set(r["case_id"] for r in souts) ^ set(sreq_by)))
report("request.campaign_id has a campaign ad", sorted({r["campaign_id"] for r in reqs + sreqs if not any(a["campaign_id"] == r["campaign_id"] for a in ads)}))

print("\n== Duplicates")
report("duplicate case_id in marketing_requests", [k for k, v in collections.Counter(r["case_id"] for r in reqs).items() if v > 1])
report("duplicate case_id in sample requests", [k for k, v in collections.Counter(r["case_id"] for r in sreqs).items() if v > 1])
report("duplicate case_id in sample_output", [k for k, v in collections.Counter(r["case_id"] for r in souts).items() if v > 1])
report("duplicate outcome (delivery,event,reported_on)", [k for k, v in collections.Counter((o["delivery_id"], o["event"], o["reported_on"]) for o in outs).items() if v > 1])
report("duplicate secondary (delivery,metric,reported_on)", [k for k, v in collections.Counter((o["delivery_id"], o["metric"], o["reported_on"]) for o in secs).items() if v > 1])
report("delivery in >1 ab arm/comparison", [k for k, v in collections.Counter(o["delivery_id"] for o in abt).items() if v > 1])
dup_lim = collections.Counter((l["scope_id"], l["ad_id"], l["effective_on"]) for l in lims)
report("duplicate ad_limits (scope,ad,effective_on)", [k for k, v in dup_lim.items() if v > 1])
dup_lim2 = collections.Counter((l["scope_id"], l["ad_id"]) for l in lims)
print("   ad_limits (scope,ad) pairs with >1 row:", sum(1 for v in dup_lim2.values() if v > 1), "of", len(dup_lim2))
dup_seg = collections.Counter((v["delivery_id"], v["segment_start_ms"], v["segment_end_ms"], v["reported_on"]) for v in vsm)
report("duplicate video segment (delivery,start,end,reported_on)", [k for k, v in dup_seg.items() if v > 1])
dup_seg2 = collections.Counter((v["delivery_id"], v["segment_start_ms"], v["segment_end_ms"]) for v in vsm)
print("   video segment (delivery,start,end) with >1 reported_on:", sum(1 for v in dup_seg2.values() if v > 1))
# delivery content duplicates (same scope, ad, date)
dd = collections.Counter((d["scope_id"], d["ad_id"], d["delivery_date"]) for d in dels)
print("   deliveries sharing (scope, ad, date):", [(k, v) for k, v in dd.items() if v > 1][:30], "total:", sum(1 for v in dd.values() if v > 1))
ds = collections.Counter((d["scope_id"], d["ad_id"]) for d in dels)
print("   (scope, ad) pairs with >1 delivery:", sum(1 for v in ds.values() if v > 1), "of", len(ds))

print("\n== Cross-consistency")
# scope without deliveries
used_scopes = {d["scope_id"] for d in dels}
print("scopes with no delivery:", [(s["scope_id"], s["case_id"], s["region"], s["eligible"], s["max_spend_usd"]) for s in scopes if s["scope_id"] not in used_scopes])
# null-case scopes
nulls = [s for s in scopes if s["case_id"] is None]
print("null-case scopes:", len(nulls))
for s in nulls:
    ds_ = [d for d in dels if d["scope_id"] == s["scope_id"]]
    print("  ", s["scope_id"], s["country"], s["region"], s["platform"], s["channel"], "| deliveries:", [(d["delivery_id"], d["ad_id"], ad_by[d["ad_id"]]["ad_source"], ad_by[d["ad_id"]]["brand"]) for d in ds_])
# peer ads: which scopes do they run in
print("peer ads and their deliveries' scope case_ids:")
for a in ads:
    if a["ad_source"] == "peer":
        ds_ = [d for d in dels if d["ad_id"] == a["ad_id"]]
        print("  ", a["ad_id"], a["campaign_id"], a["brand"], a["media_path"], "| deliveries:", [(d["delivery_id"], d["scope_id"], sc_by[d["scope_id"]]["case_id"]) for d in ds_])
# campaign ads delivered in scopes whose case has a different campaign
mism = []
for d in dels:
    s = sc_by[d["scope_id"]]; a = ad_by[d["ad_id"]]
    if s["case_id"]:
        camp = (req_by.get(s["case_id"]) or sreq_by.get(s["case_id"]))["campaign_id"]
        if a["campaign_id"] != camp:
            mism.append((d["delivery_id"], d["ad_id"], a["campaign_id"], a["ad_source"], s["scope_id"], s["case_id"], camp))
report("delivery ad.campaign_id == scope case's campaign_id", mism)
# ad_limits scope/ad pairs that never delivered
pairs = {(d["scope_id"], d["ad_id"]) for d in dels}
nd = [(l["limit_id"], l["scope_id"], l["ad_id"]) for l in lims if (l["scope_id"], l["ad_id"]) not in pairs]
print("ad_limits rows whose (scope, ad) pair has no delivery:", len(nd), nd[:40])
# ad_limits scope belongs to case with ad's campaign
lm = []
for l in lims:
    s = sc_by[l["scope_id"]]; a = ad_by[l["ad_id"]]
    if s["case_id"]:
        camp = (req_by.get(s["case_id"]) or sreq_by.get(s["case_id"]))["campaign_id"]
        if a["campaign_id"] != camp: lm.append((l["limit_id"], l["ad_id"], a["campaign_id"], s["case_id"], camp))
    else:
        lm.append((l["limit_id"], "null-case scope", l["scope_id"]))
report("ad_limits ad.campaign == scope case campaign", lm)
# ab arms: both arms share comparison and case?
by_cmp = collections.defaultdict(list)
for r in abt: by_cmp[r["comparison_id"]].append(r)
bad_cmp = []
for c, rows in by_cmp.items():
    arms = {r["arm_id"] for r in rows}
    cases = {sc_by[del_by[r["delivery_id"]]["scope_id"]]["case_id"] for r in rows}
    meta = {(r["changed_element"], r["held_fixed"], r["reported_on"]) for r in rows}
    if arms != {"arm_01", "arm_02"} or len(cases) != 1 or len(meta) != 1:
        bad_cmp.append((c, sorted(arms), sorted(map(str, cases)), len(meta)))
print("comparisons not exactly 2 arms / single case / uniform metadata:", len(bad_cmp))
for b in bad_cmp: print("  ", b)
arm_sizes = collections.Counter((len([r for r in rows if r['arm_id']=='arm_01']), len([r for r in rows if r['arm_id']=='arm_02'])) for rows in by_cmp.values())
print("arm delivery-count patterns (arm_01, arm_02):", dict(arm_sizes))
# video segment deliveries: ad media types
vt = collections.Counter()
for v in {x["delivery_id"] for x in vsm}:
    a = ad_by[del_by[v]["ad_id"]]
    vt[os.path.splitext(a["media_path"])[1] or "(none)"] += 1
print("video_segment deliveries by ad media extension:", dict(vt))
# deliveries with video_starts but non-video media
vs_bad = collections.Counter()
for d in dels:
    ext = os.path.splitext(ad_by[d["ad_id"]]["media_path"])[1] or "(none)"
    vs_bad[(ext, d["video_starts"] is not None)] += 1
print("deliveries by (media ext, has video_starts):", dict(vs_bad))
# outcome report availability by delivery
od = collections.Counter(o["delivery_id"] for o in outs)
print("deliveries by number of outcome rows:", dict(collections.Counter(od.values())))
missing_out = [d["delivery_id"] for d in dels if d["delivery_id"] not in od]
print("deliveries with no outcome rows:", len(missing_out), missing_out[:20])
sd = collections.Counter(o["delivery_id"] for o in secs)
missing_sec = [d["delivery_id"] for d in dels if d["delivery_id"] not in sd]
print("deliveries with no secondary rows:", len(missing_sec), missing_sec[:60])
print("deliveries by number of secondary rows:", dict(collections.Counter(sd.values())))
# reported_on before delivery_date?
early_o = [(o["report_id"], o["delivery_id"], del_by[o["delivery_id"]]["delivery_date"], o["reported_on"]) for o in outs if o["reported_on"] < del_by[o["delivery_id"]]["delivery_date"]]
early_s = [(o["report_id"], o["delivery_id"], del_by[o["delivery_id"]]["delivery_date"], o["reported_on"]) for o in secs if o["reported_on"] < del_by[o["delivery_id"]]["delivery_date"]]
report("outcome reported_on >= delivery_date", early_o)
report("secondary reported_on >= delivery_date", early_s)
early_l = [(l["limit_id"], l["effective_on"], l["reported_on"]) for l in lims if l["effective_on"] < l["reported_on"]]
print("ad_limits with effective_on < reported_on:", len(early_l), "; effective_on > reported_on:", sum(1 for l in lims if l["effective_on"] > l["reported_on"]), "; equal:", sum(1 for l in lims if l["effective_on"] == l["reported_on"]))
