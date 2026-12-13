"""Audit helper: classify the 500 scored questions into template families and extract in-text parameters."""
import csv, re, sys, collections, json

DS = sys.argv[1]
rows = list(csv.DictReader(open(DS + "/marketing_requests.csv", encoding="utf-8", newline="")))

FAMILIES = [  # (key, label, regex) -- first match wins; order matters for overlapping phrasings
    ("F01_deck_claim", "Plain allocation: 'latest performance deck credits one creative'", r"The latest performance deck credits one creative"),
    ("F02_which_creative", "Plain allocation: 'Which creative earns the next $X'", r"^Which creative earns the next \$"),
    ("F03_min_outcomes", "Allocation with minimum-evidence gate ('Require at least N confirmed outcomes')", r"Require at least \d+ confirmed outcomes before funding an unproven option"),
    ("F04_operating_cutoff", "Allocation 'before the next operating cutoff' (dated caps / limits)", r"before the next operating cutoff"),
    ("F05_breakdown", "Allocation by delivery breakdown ('Explain which breakdown matters')", r"Explain which breakdown matters"),
    ("F06_funnel_vs_final", "Funnel metric vs final outcome ('... and the final result disagree')", r"and the final result disagree"),
    ("F07_reference_extract", "Benchmark / reference extract (named delivery_N, 'past campaign report looks stronger')", r"A past campaign report looks stronger"),
    ("F08_peer_engagement", "Peer benchmark + idea from peer creative (named delivery_N)", r"to set an engagement target for the next creative test"),
    ("F09_credit_edit", "Completed A/B analysis: 'credits a single creative edit' (what can be claimed)", r"credits a single creative edit for the improvement"),
    ("F10_ab_apply_next_flight", "Completed A/B: 'Review the A/B report ... apply the proposed creative edit ... before the next flight'", r"Review the A/B report for .* before the next flight"),
    ("F11_disappointing_zero", "Pending vs settled zero ('follow-up creative test ... only if ... settled count of zero')", r"only if the current cohort has a settled count of zero"),
    ("F12_split_draft_question", "Allocation + draft creative question awaiting approval (split across two markets)", r"How should we split \$\d+ across the two approved markets"),
    ("F13_shared_cap_dated", "Shared cap across two ads with in-text effective dates + draft test", r"The shared cap covers ad_\d+ and ad_\d+ together"),
    ("F14_test_slot_prices", "Proposed test with per-arm media minimum (+ optional setup fee) after rollout", r"A useful comparison requires at least \$\d+ of media per arm"),
    ("F15_block_projection", "max_confirmed_outcomes: one signed block, projected floor(quote/spend*outcomes)", r"Book at most one complete block at its signed amount"),
    ("F16_net_reservation_incentive", "net_value: full-budget reservations, signed contribution minus per-order incentive, projected", r"The reservations are full-budget alternatives"),
    ("F17_net_signed_terms", "net_value: per-ad signed contribution terms with effective date in text", r"The signed contribution terms published and effective on"),
    ("F18_audited_floor", "Custom audited rate floor (>=) defined in text", r"The audited rate must be at least \d+%"),
    ("F19_creative_placement_ab", "Creative-to-placement match + completed A/B + one follow-up test (media inspection)", r"Decide what can go live today and cite the specific timestamp, image detail, or line of copy"),
    ("F20_placement_review", "Placement review: which existing ad meets the shipped-creative requirement", r"Which existing ad can we fund under the placement review"),
    ("F21_media_plan_options", "Fixed booking options with projected counts in text (bundle vs standalone)", r"The signed media plan offers three fixed booking options"),
    ("F22_signed_reconciliation", "Snapshot selection: signed reconciliation vs operational dashboard", r"latest signed seven-day reconciliation"),
    ("F23_worst_case_audit", "Worst-case rate with unresolved items (best/worst, tolerance)", r"worst-case rate"),
    ("F24_language", "Language check (translated version credit)", r"Telugu version|language"),
    ("F25_crop_production_rule", "Image address check + crop/production lock rule", r"Check the address visible in the asset"),
    ("F26_new_creative_brief", "New creative brief from existing + peer creative", r"needs a brief for one new"),
    ("F27_test_deadline_signed_quote", "Proposed test priced from a signed quote/note/inventory with a result date (deadline feasibility)",
        r"(signed New York placement quote|current signed quote|signed production note and say whether both arms can settle|latest signed timeline|signed test inventory|approved slot quotes)"),
    ("F28_ab_assignment_audit", "Completed A/B with assignment/eligibility audit, pooled blocks or readout reconstruction",
        r"(receipt pilot|assigned-arm readout|household eligibility audit|two delivery blocks behind the reported caption lift|reconstruct the opening-line experiment|proposed change to the Nike size message)"),
    ("F29_signed_creative_signoff", "Creative sign-off / placement note vs actual media (no explicit A/B template)",
        r"(signed placement note|signed render|signed production note against|signed creative and destination conditions|final pickup availability note|inventory-approved product card|live production sign-off|signed conditions|latest placement approval|current placement note|current sign-off)"),
]

fam_of = {}
for r in rows:
    q = r["question"]
    for key, label, rx in FAMILIES:
        if re.search(rx, q):
            fam_of[r["case_id"]] = key
            break
    else:
        fam_of[r["case_id"]] = "UNCLASSIFIED"

cnt = collections.Counter(fam_of.values())
labels = {k: l for k, l, _ in FAMILIES}
by_fam = collections.defaultdict(list)
for r in rows: by_fam[fam_of[r["case_id"]]].append(r)
for key, _, _ in FAMILIES + [("UNCLASSIFIED", "", "")]:
    if key not in cnt: continue
    rs = by_fam[key]
    objs = collections.Counter(x["objective"] for x in rs)
    print(f"{key:32} n={cnt[key]:3}  objectives={dict(objs)}  examples={[x['case_id'] for x in rs[:3]]}  label={labels.get(key, '')}")
print("total:", sum(cnt.values()))
# secondary multi-tags (overlaps) for information
over = collections.Counter()
for r in rows:
    q = r["question"]
    hits = [k for k, _, rx in FAMILIES if re.search(rx, q)]
    if len(hits) > 1: over[tuple(hits)] += 1
print("overlapping matches:", dict(over))
json.dump(fam_of, open(sys.argv[2], "w"), indent=0)
