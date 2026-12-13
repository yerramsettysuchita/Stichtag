# STICHTAG hand-derived gold set (held-out test)

## Protocol
- The gold cases are solved **by hand from the raw tables**: `code/tools_dev/raw_view.py` reads the SQLite files directly and never imports the engine. Arithmetic was checked with a plain calculator, never with `stichtag.engine`.
- Each case's expected values were saved here and in `code/gold/extra_gold.json` **before** the engine's output for that case was viewed.
- **Blindness disclosure.** Phase 1 ran every request through the engine in one batch (`rules_report.py`), but only aggregate counts were viewed. Engine output *was* viewed in Phase 1 for case_164, case_293, case_426, case_433, case_442, case_642 and case_643. Those cases are marked `"blind": false`. They are still hand-derived, but they are not a clean held-out test.
- **Rules applied by hand:** the AUDIT §5 rules plus decisions D4–D13 in docs/DECISIONS.md. Where a template needs a judgment the engine cannot make yet (creative compliance), the derivation says what was inspected and why.
- **Rounding.** Half-to-even on the exact decimal value (D2). Where float `round()` would differ, the derivation says so.

## Which templates the 37 official samples cover
The samples never use the scored templates' wording; by signature they are all "UNCLASSIFIED". Coverage below is therefore **semantic**: a sample covers a template when it exercises that template's decision mechanics. "Partial" means the template's distinguishing mechanic is not exercised, so it gets gold cases anyway.

| template | covering samples | coverage |
|---|---|---|
| F01 deck claim | case_11 (volume leader fails floor), case_22 (install leader) | covered |
| F02 which creative earns | case_03, 04, 05, 08, 09, 10, 12, 16, 17, 18, 21, 23, 26, 27, 28 | covered |
| F03 minimum-outcome gate | none | **uncovered** |
| F04 operating cutoff (limit versions) | case_35 has one-version limits only | **partial** |
| F05 breakdown | case_02 (city name vs age band) | covered |
| F06 funnel vs final | case_06, 07, 14, 20, 31 | covered |
| F07 reference extract | case_15, case_29 | covered |
| F08 peer engagement | case_33 | covered |
| F09 credit single edit | case_32 | covered |
| F10 A/B apply next flight | case_01 | covered |
| F11 settled zero vs pending | case_13, 19, 24 | covered |
| F12 split + draft question | case_30 | covered |
| F13 shared cap (dated) | none | **uncovered** |
| F14 test slot prices | case_636, case_637 | covered |
| F15 block projection | none | **uncovered** |
| F16 net reservation + incentive | none | **uncovered** |
| F17 net signed terms in text | none | **uncovered** |
| F18 audited floor | case_25 (`>=` at boundary) but no audit share or extra check | **partial** |
| F19 creative-placement + A/B | case_34 (segments, timestamp) but no handoff compliance | **partial** |
| F20 placement review | none | **uncovered** |
| F21 media-plan options | none | **uncovered** |
| F22 signed reconciliation | none | **uncovered** |
| F23 worst case | none | **uncovered** |
| F24 language credit | none | **uncovered** |
| F25 crop / production rule | none | **uncovered** |
| F26 new creative brief | none | **uncovered** |
| F27 test deadline (signed quote) | none | **uncovered** |
| F28 assignment audit / pooling | none | **uncovered** |
| F29 creative sign-off | none (case_17 uses $0 limits, not a sign-off) | **uncovered** |

**18 templates** get gold cases (2 each; F26 has only one case in the whole file): F03, F04, F13, F15–F29.

---

## F03 minimum-outcome gate

### case_70 (blind). Nike, budget $125, `eligible_air_monarch_iv_return_rate <= 10`, at least 8 outcomes
- scope_351 California is eligible with cap NULL, so there is no scope cap (D4).
- **ad_92** / delivery_846, spend 79.45.
  - outcome-report_1702 is pending (reported 09-20, settles 09-22). outcome-report_1703 (n=19, "Final unique qualifying outcomes", reported 09-23 = as_of) is the latest, so **19 confirmed**.
  - CPO 79.45/19 = 4.1816 → **4.18**. secondary-report_915: 3/38 = **7.89%**, meets. 19 ≥ 8.
- **ad_93** / delivery_847, spend 79.45.
  - outcome-report_1701: n=10. CPO 79.45/10 = 7.945 → **7.94** (half-even; float `round()` would give 7.95).
  - secondary-report_916: 3/39 = **7.69%**, meets. 10 ≥ 8. ad-limit_73 ($62, effective 09-22) is in force.
- **Allocation.** ad_92 ranks first (4.18) and has no cap, so it takes min(budget 125) = **$125**. ad_93 gets $0.
- **Expected:** ad_92/scope_351 $125; unallocated **0**.

### case_74 (blind). Hershey's, budget $160, `featured_bar_substitution_rate <= 10`, at least 11 outcomes
- scope_352 Northeast is eligible with cap NULL.
- **ad_127** / delivery_848, spend 77.56. outcome-report_1707 is pending; outcome-report_1708 gives n=22 (reported 05-05 = as_of), so **22**. CPO 77.56/22 = 3.5255 → **3.53**. secondary-report_917: 4/55 = **7.27%**, meets. 22 ≥ 11.
- **ad_128** / delivery_849, spend 77.56. outcome-report_1706: n=13. CPO 77.56/13 = 5.9662 → **5.97**. secondary-report_918: 6/74 = **8.11%**, meets. ad-limit_74 caps it at $80.
- **Allocation.** ad_127 first, uncapped, takes **$160**.
- **Expected:** ad_127/scope_352 $160; unallocated **0**.

## F04 operating cutoff (limit versions)

### case_62 (blind). Cursor, budget $125, `first_exercise_test_failure_rate <= 12`
- **scope_674 Northeast, cap 20. ad_135** / delivery_1345, spend 447.55.
  - outcome-report_2833: n=110. CPO 447.55/110 = 4.0686 → **4.07**. secondary-report_1414: 70/720 = **9.72%**, meets.
  - Limit versions:
    - ad-limit_137 ($125, effective 10-01, provisional);
    - **ad-limit_138 ($0, remaining capacity 0, effective 10-06)**: "Updated operations approval … Availability is local and cannot be transferred";
    - ad-limit_139 ($125, effective 10-11, reported 10-07): later than both as_of 10-07 and the 10-10 deadline, so excluded.
  - In force: ad-limit_138, so the ad is **blocked**.
- **scope_675 West Coast, cap 75. ad_136** / delivery_1346, spend 447.55.
  - outcome-report_2835: n=80. CPO 447.55/80 = 5.594375 → **5.59**. secondary-report_1415: 60/580 = **10.34%**, meets.
  - ad-limit_140 ($62, effective 10-06) is in force.
- **Allocation.** ad_135 gets $0 (blocked). ad_136 gets min(62, 75, 125) = **$62**.
- **Expected:** ad_136/scope_675 $62; unallocated **63**.

### case_115 (blind). Target, max outcomes, budget $125, `late_gift_fulfillment_rate <= 6`
- **scope_704 Twin Cities, cap NULL. ad_09** / delivery_1391, spend 801.44.
  - outcome-report_2930: **128** units. secondary-report_1460: 8/408 = **1.96%**, meets.
  - ad-limit_155 ($125, effective 12-16) is in force; ad-limit_156 (effective 12-21) is excluded.
- **scope_705 Chicago, cap NULL. ad_11** / delivery_1392, spend 801.44.
  - outcome-report_2932: **80** units. secondary-report_1461: 14/553 = **2.53%**, meets.
  - ad-limit_157 ($62) is in force.
- **Allocation.** Count descending puts ad_09 (128) first. It takes min(125, 125) = **$125**, so ad_11 gets $0.
- **Expected:** ad_09/scope_704 $125; unallocated **0**.

## F13 shared cap with dated versions

### case_143 (blind). Lovable, budget $145, `post_publish_verification_failure_rate <= 10`
- **Question text:** the shared cap covers ad_113 + ad_114, at $153 (effective 2026-01-28) and then **$145 (effective 2026-02-03)**. as_of is 02-04, so **$145** applies.
- **ad_113 / scope_1385** (Northeast, cap 110), delivery_2381, spend 516.95.
  - outcome-report_4998: n=85. CPO 516.95/85 = 6.0818 → **6.08**. secondary-report_2392: 34/442 = **7.69%**, meets.
  - Limit versions: ad-limit_497 ($94, provisional, 01-28); **ad-limit_498 ($82, current signed, 02-03)**; ad-limit_500 ($145, effective 02-08 > as_of, excluded). In force: $82.
- **ad_114 / scope_1386** (West Coast, cap 90), delivery_2382, spend 516.95.
  - outcome-report_5000: n=55. CPO 516.95/55 = 9.39909 → **9.40**. secondary-report_2393: 35/470 = **7.45%**, meets. ad-limit_499: $63.
- **Allocation.**
  - ad_113 = min(82, 110, shared 145, budget 145) = **82**, leaving shared 63 and budget 63.
  - ad_114 = min(63, 90, 63, 63) = **63**.
- **Expected:** ad_113 $82, ad_114 $63; unallocated **0**.

### case_165 (blind). Cursor, budget $125, `first_exercise_test_failure_rate <= 12`
- **Question text:** shared cap ad_135 + ad_136 at $133 (2026-09-29) and then **$125 (2026-10-05)**. as_of is 10-06, so **$125**.
- **ad_135 / scope_1388** (Northeast, cap 125), delivery_2385, spend 438.06.
  - outcome-report_5006: n=96. CPO 438.06/96 = 4.563125 → **4.56**. secondary-report_2396: 46/506 = **9.09%**, meets.
  - Limits: ad-limit_501 ($84, provisional); **ad-limit_502 ($72, effective 10-05)**; ad-limit_504 ($125, effective 10-10, excluded).
- **ad_136 / scope_1389** (West Coast, cap 125), delivery_2386, spend 438.06.
  - outcome-report_5008: n=60. CPO 438.06/60 = **7.30**. secondary-report_2397: 27/258 = **10.47%**, meets. ad-limit_503: $53.
- **Allocation.** ad_135 = min(72, 125, 125, 125) = **72**; ad_136 = min(53, 125, 53, 53) = **53**.
- **Expected:** ad_135 $72, ad_136 $53; unallocated **0**.

## F15 one signed block, projected outcomes (convention D11: primary = projection, status "projected")

### case_63 (blind). AT&T, max outcomes, budget $145, `number_transfer_failure_rate <= 10`
- scope_345 Dallas–Fort Worth, eligible, cap NULL.
- **ad_28** / delivery_837, spend 414.16.
  - Outcome snapshots: outcome-report_1679 n=88 (02-21), then **outcome-report_1682 n=48 (02-23, signed review replacing the cumulative snapshot)**. Latest is **48**.
  - secondary-report_906: 36/468 = **7.69%**, meets.
  - Quotes: ad-limit_708 ($137, provisional, 03-10) is superseded by **ad-limit_707, signed block $131 (03-12)**.
  - Projected = floor(131 × 48 / 414.16) = floor(15.18) = **15**.
- **ad_29** / delivery_838, spend 414.16.
  - outcome-report_1681: n=64. secondary-report_907: 20/268 = **7.46%**, meets. ad-limit_709: signed block **$62**.
  - Projected = floor(62 × 64 / 414.16) = floor(9.58) = **9**.
- **Decision.** Book one whole block with the most projected outcomes: ad_28, **$131** (≤ 145).
- **Expected:** ad_28/scope_345 $131; unallocated **14**. (The cumulative 88 would give a wrong projection of 27.)

### case_197 (blind). Renault, max outcomes, budget $155, `dealer_no_show_rate <= 18`
- scope_417 Greater London, cap NULL.
- **ad_75** / delivery_949, spend 432.6.
  - outcome-report_1938: n=130 (04-19). The signed review outcome-report_1941 (n=80) is published **04-25 > as_of 04-24, so it is excluded**. Usable count: **130**.
  - secondary-report_1018: 39/249 = **15.66%**, meets.
  - Quotes: ad-limit_726 ($75, provisional) is superseded by **ad-limit_725 ($69 signed block)**.
  - Projected = floor(69 × 130 / 432.6) = floor(20.74) = **20**.
- **ad_76** / delivery_950, spend 432.6.
  - outcome-report_1940: n=100. secondary-report_1019: 30/196 = **15.31%**, meets. ad-limit_727: **$142** block.
  - Projected = floor(142 × 100 / 432.6) = floor(32.82) = **32**.
- **Decision.** ad_76, **$142**.
- **Expected:** ad_76/scope_417 $142; unallocated **13**.

## F16 full-budget reservations, signed contribution − incentive (projected net)

### case_145 (blind). Nike, net value, budget $125, incentive $2.00, `eligible_air_monarch_iv_return_rate <= 10`
- scope_389 California, cap 125.
- **ad_92** / delivery_906, spend 1480.87.
  - Outcome: n=391 (05-22), then **signed review n=221 (outcome-report_1844, 05-24)**, so **221**.
  - secondary-report_975: 102/1428 = **7.14%**, meets.
  - Terms: **ad-limit_749 (effective 09-24): full $125 booking, $28.00 per order before incentive**. ad-limit_750 ($30.25, "Not approved", effective 09-26 > as_of) is excluded.
  - Projected = floor(125 × 221 / 1480.87) = floor(18.65) = **18**. Net = 18 × (28.00 − 2.00) − 125 = **343.00**.
- **ad_93** / delivery_907, spend 1480.87.
  - outcome-report_1843: n=289. secondary-report_976: 119/1700 = **7.00%**, meets. ad-limit_751: $18.00 per order.
  - Projected = floor(125 × 289 / 1480.87) = floor(24.39) = **24**. Net = 24 × 16 − 125 = **259.00**.
- **Decision.** Best positive net is ad_92, **$125**.
- **Expected:** ad_92/scope_389 $125; unallocated **0**.

### case_245 (blind). DailyObjects, net value, budget $150, incentive $0.75, `eligible_case_return_rate <= 10`
- scope_449 Mumbai, cap 150.
- **ad_33** / delivery_997, spend 661.25.
  - Outcome: n=140 (11-14), then **signed review n=90 (outcome-report_2052)**, so **90**.
  - secondary-report_1066: 36/472 = **7.63%**, meets.
  - ad-limit_743: full $150, **$10.50** per order. ad-limit_744 (effective 05-16 > as_of) is excluded.
  - Projected = floor(150 × 90 / 661.25) = floor(20.42) = **20**. Net = 20 × 9.75 − 150 = **45.00**.
- **ad_34** / delivery_998, spend 661.25.
  - outcome-report_2051: n=110. secondary-report_1067: 25/345 = **7.25%**, meets. ad-limit_745: $7.40 per order.
  - Projected = floor(16500 / 661.25) = floor(24.95) = **24**. Net = 24 × 6.65 − 150 = **9.60**.
- **Decision.** ad_33, **$150**.
- **Expected:** ad_33/scope_449 $150; unallocated **0**.

## F17 per-ad signed contribution terms stated in the question

### case_44 (blind). Barnes & Noble, net value, budget $125, `late_gift_delivery_rate <= 8`
- **Question text:** terms "published and effective on 2026-12-15": **$22 per qualifying unit for ad_50, $25 for ad_51**. These "already reflect returns and offer credits", so no incentive is deducted. Effective on or before as_of 12-16, so they apply.
- scope_1380 Northeast, cap 125.
- **ad_50** / delivery_2374, spend 775.10. n=200 (outcome-report_4984). Net = 200 × 22 − 775.10 = **3624.90**. secondary-report_2385: 18/420 = **4.29%**, meets.
- **ad_51** / delivery_2375, spend 775.10. n=160 (outcome-report_4986). Net = 160 × 25 − 775.10 = **3224.90**. secondary-report_2386: 24/496 = **4.84%**, meets.
- **Allocation.** Net per dollar: ad_50 4.68 > ad_51 4.16. Both share one scope capped at 125, so ad_50 takes **$125**.
- **Expected:** ad_50 $125; unallocated **0**.

### case_158 (blind). Bose, net value, budget $155, `coastal_collection_return_rate <= 8`
- **Question text:** terms effective 2026-06-16 (before as_of 06-17): **$22 for ad_123, $25 for ad_124**.
- scope_1387 New York, cap 155.
- **ad_123** / delivery_2383, spend 996.93. n=220. Net = 4840 − 996.93 = **3843.07**. secondary-report_2394: 44/858 = **5.13%**, meets.
- **ad_124** / delivery_2384, spend 996.93. n=176. Net = 4400 − 996.93 = **3403.07**. secondary-report_2395: 30/720 = **4.17%**, meets.
- **Allocation.** ad_123 has the higher net per dollar (3.86 vs 3.41) and takes **$155**.
- **Expected:** ad_123 $155; unallocated **0**.

## F18 audited floor (`>=`) defined in the question

### case_189 (blind). GitHub, budget $130, `correct_practice_org_share_of_workflow_starts >= 82`
- **Question text:** "Use its latest published snapshot even if reconciliation is pending … If the latest audit is pending, defer that ad and use the settled eligible alternative".
- scope_415 Northeast, cap 130.
- **ad_139** / delivery_946, spend 559.38.
  - Outcome: n=144 (11-03), then the signed review n=84 (outcome-report_1934, 11-09), so **84**. CPO 559.38/84 = 6.6593 → **6.66**.
  - Audit: secondary-report_2516: 50/60 = **83.33% ≥ 82**, meets.
- **ad_140** / delivery_947, spend 559.38.
  - n=108. CPO 559.38/108 = 5.1794 → **5.18** (cheaper).
  - Audit history: secondary-report_2518 (85/98, 11-09), then **secondary-report_2517 pending (11-12, settles 11-18)**. secondary-report_2519 (85/98) is published 11-18 > as_of, so excluded.
  - The latest published audit is **pending**, so **defer**.
- **Allocation.** Only ad_139 qualifies: **$130**.
- **Expected:** ad_139 $130; unallocated **0**.

### case_382 (blind). Stripe, budget $140, `first_attempt_assigned_test_link_share >= 95`, plus a separate zero-live-mode-misroute requirement
- scope_525 US Eastern, cap 140.
- **ad_107** / delivery_1113, spend 632.03.
  - Outcome: n=161 (07-18), then the signed review n=91 (outcome-report_2320), so **91**. CPO 632.03/91 = 6.9454 → **6.95**.
  - Audit secondary-report_2522: 95/100 = **95.00%**, meets (inclusive).
  - Live-mode review secondary-report_1182: **0/376**, zero misroutes.
- **ad_108** / delivery_1114, spend 632.03.
  - n=119. CPO 632.03/119 = 5.3112 → **5.31**.
  - Audit secondary-report_2523: 91/100 = **91.00% < 95**, fails. (Live mode 0/609 is clean, but the two checks apply separately.)
- **Allocation.** **ad_107 $140**.
- **Expected:** ad_107 $140; unallocated **0**. The zero-misroute check does not change the decision here; both ads are clean.

## F19 creative-to-placement match + completed A/B (media inspected)

### case_93 (blind). Apple, budget $155, `invalid_estimate_rate <= 8`
- scope_1108 California, cap 155.
- **ad_214** / delivery_1998, spend 703.52.
  - Outcome: n=104 (10-19), then **outcome-report_5262 n=74 ("Final attributed outcome for the randomized placement pilot", 11-06 = as_of)**, so **74**. CPO 703.52/74 = 9.5070 → **9.51**.
  - secondary-report_2062: 24/504 = **4.76%**, meets.
- **ad_215** / delivery_1999, spend 703.52.
  - Outcome: n=104, then **outcome-report_5263 n=100 (11-06)**, so **100**. CPO 703.52/100 = 7.0352 → **7.04**.
  - secondary-report_2063: 32/536 = **5.97%**, meets.
- **Handoff in force.** ad-limit_903/904 (signed, effective 11-05) say: "The dark device hero is the version cleared under this display inventory. A silver-device front-and-back render is not approved. Check the media as served."
  - The preliminary notes ad-limit_899/901 are superseded.
  - ad-limit_900/902 (light-silver hero, effective 11-07) are after as_of.
- **Media inspected.**
  - ad_214 serves `android-trade-in-1059952120380116.jpg`: a **black/dark device shown back and front**. This is the cleared dark hero.
  - ad_215 serves `iphone-trade-in-1446205074020714.jpg`: a **silver device front-and-back render**, which is not approved.
- **A/B (ab-test_93).** arm_01 = ad_214 (74 outcomes, $9.51, 4.76%); arm_02 = ad_215 (100 outcomes, $7.04, 5.97%).
  - Copy and CTA are identical; the varied element is the device finish in the image.
  - The silver arm is cheaper but **cannot ship** in this reservation.
- **Allocation.** Only the compliant ad_214 can go live: min(limit 155, cap 155, budget 155) = **$155**.
- **Expected:** ad_214 $155; unallocated **0**. Compliant ads: [ad_214].

### case_305 (blind). IKEA, budget $120, `kit_eligibility_rejection_rate <= 12`
- scope_1229 New York City, cap 120.
- **ad_213** / delivery_2166, spend 689.43.
  - Outcome: n=119, then **outcome-report_5258 n=49 (final pilot outcome, 01-29 = as_of)**, so **49**. CPO 689.43/49 = **14.07** exactly.
  - secondary-report_2206: 42/476 = **8.82%**, meets.
- **ad_212** / delivery_2167, spend 689.43.
  - Outcome: n=119, then **outcome-report_5259 n=36**, so **36**. CPO 689.43/36 = 19.1508 → **19.15**.
  - secondary-report_2207: 35/357 = **9.80%**, meets.
- **Handoff in force.** ad-limit_891/892 (signed, 01-28): "The model-check education slot needs the written anchoring safety headline and model-check caption. Do not ship the demonstration-only tilt visual."
  - The preliminary ad-limit_887/889 are superseded; ad-limit_888/890 (effective 01-30) are after as_of.
- **Media inspected.**
  - ad_212 serves `wall-anchoring-general-…-preview-….jpg`: a **tilted dresser with open drawers and a presenter, no headline**. This is the forbidden demonstration visual.
  - ad_213 serves `free-kit-family-context-….jpg`: the **written headline "Anchoring furniture keeps homes safer"** with a parent holding a drill and a child playing. Both ads carry the model-check caption "Check your dresser model before you request IKEA’s free wall-anchoring kit."
- **Allocation.** ad_213 is both compliant and cheaper: **$120**.
- **Expected:** ad_213 $120; unallocated **0**. Compliant ads: [ad_213].

## F20 placement review (requirement stated in the question; media inspected)

### case_132 (blind). Target, max outcomes, budget $125, `late_gift_fulfillment_rate <= 6`
- **Requirement:** "Placement approval requires the shipped creative to use Apple Watch close-up."
- scope_1127 Twin Cities, cap 125.
- **ad_09** / delivery_2025, spend 790.80. **170** units (outcome-report_4255). secondary-report_2086: 20/480 = **4.17%**, meets.
  - Media `apple-watch-series-12-….jpg` is a **close-up of an Apple Watch Series 12** (heart-rate screen, mesh band). It complies.
- **ad_11** / delivery_2026, spend 790.80. **170** units (outcome-report_4257). secondary-report_2087: 9/306 = **2.94%**, meets.
  - Media `airpods-max-sound-waves-….jpg` is AirPods Max, not an Apple Watch. It does **not** comply.
- **Allocation.** The metrics tie (170 = 170, same spend), so compliance decides: **ad_09 $125**.
- **Expected:** ad_09 $125; unallocated **0**. Compliant: [ad_09].

### case_64 (blind). LinkedIn, budget $120, `first_sandbox_publish_failure_rate <= 10`
- **Requirement:** "Placement approval requires the shipped creative to use views-without-conversions creative and copy."
- scope_1089 Texas, cap 120.
- **ad_131** / delivery_1971, spend 294.12. n=36. CPO **8.17**. secondary-report_2038: 16/204 = **7.84%**, meets.
  - Media `designed-to-work-….jpg`, copy "New to LinkedIn Campaign Manager? …". This is **not** the required creative.
- **ad_132** / delivery_1972, spend 294.12. n=36. CPO **8.17**. secondary-report_2039: 16/252 = **6.35%**, meets.
  - Media `views-without-conversions-….jpg` shows "Cut the bull$pend.", with copy "3M+ views and no conversions? Smells a lot like bullspend." It **complies**.
- **Allocation.** The CPOs tie, so compliance decides: **ad_132 $120**.
- **Expected:** ad_132 $120; unallocated **0**. Compliant: [ad_132].

## F21 fixed booking options (NOT blind: engine allocations were printed in Phase 1)

### case_293 (not blind). Starbucks, max outcomes, budget $120, uninstalls <= 10% on the combined rollout
- **Caps.**
  - Seattle scope_291 cap 80. ad_13's limit in force is **ad-limit_16 $62** (ad-limit_15 $72 provisional is superseded; ad-limit_17 $57 is effective 06-03 > as_of).
  - Boston scope_292 cap 64, no ad limit.
- **Options from the question.**
  - A: Seattle video, $60 ad_13, 12 orders, 3/20 uninstalls.
  - B: Boston text, $60 ad_12, 8 orders, 1/20.
  - C: bundle, $42 Seattle ad_13 (10 orders, 1/12) + $58 Boston ad_12 (7 orders, 1/18). It overlaps both standalone buys.
- **Combinations** (all lines are within caps).
  - A alone: 15%, fails.
  - B alone: 8 orders.
  - **A + B: $120, 20 orders, 4/40 = 10.00% ≤ 10, passes.**
  - C: $100, 17 orders, 2/30 = 6.67%.
- **Expected:** ad_13/scope_291 **$60**, ad_12/scope_292 **$60**; unallocated **0**.
- **Observed metrics.**
  - ad_13/scope_291: 105.0, 23, 23, 4/50 = **8.00%**, meets.
  - ad_12/scope_291: 105.0, 30, 30, 7/58 = **12.07%**, fails.
  - ad_12/scope_292: 105.0, 18, 18, 4/48 = **8.33%**, meets.

### case_442 (not blind). The same options plus "a 12% uninstall cap in every funded market"
- Seattle A's line is 3/20 = 15% > 12, so A alone and A + B both fail.
- C passes: Seattle 1/12 = 8.33%, Boston 1/18 = 5.56%, combined 6.67%. It gives 17 orders vs 8 for B alone.
- **Expected:** ad_13/scope_293 **$42**, ad_12/scope_294 **$58**; unallocated **20**.
- **Observed metrics** (same values, scopes 293/294): 23 / 8.00% meets; 30 / 12.07% fails; 18 / 8.33% meets.

## F22 signed reconciliation vs operational dashboard

### case_323 (blind). IKEA, budget $120, `kit_eligibility_rejection_rate <= 12`
- **Question:** "the latest signed seven-day reconciliation available at the cutoff replaces earlier signed snapshots. A dashboard export marked operational can help explain demand."
- **ad_01** / delivery_1061, spend 111.83.
  - Signed outcome-report_2197: 23 (01-26). Then **signed review outcome-report_2200: 13 (01-28)**. The operational export outcome-report_5211 (27, 01-29) is **not of record**.
  - So **13**. CPO 111.83/13 = 8.6023 → **8.60**. secondary-report_1130: 12/129 = **9.30%**, meets.
- **ad_05** / delivery_1062, spend 111.83. Signed outcome-report_2199: **17**. CPO 6.5782 → **6.58**. secondary-report_1131: 10/104 = **9.62%**, meets.
- **Allocation.** ad_05 first, min(120, 120) = **$120**.
- **Expected:** ad_05 $120; unallocated **0**.

### case_164 (NOT blind). The same structure, but the signed review (13) is published 01-30, after the cutoff
- **ad_01** / delivery_923: signed outcome-report_1879 gives **23**. The operational outcome-report_5212 (27) is not of record, and outcome-report_1882 is published after as_of. CPO 111.83/23 = **4.86**. 12/129 = **9.30%**.
- **ad_05** / delivery_924: 17, CPO **6.58**, 10/104 = **9.62%**.
- **Expected:** ad_01 $120; unallocated **0**. The same reconciliation flips the winner depending on which side of as_of it lands.

## F23 worst case with unresolved audit items (NOT blind: engine output viewed in Phase 1)

### case_642 (not blind). Stripe, budget $140, `live_mode_misrouting_rate <= 2`; audience language es-US
- **ad_107** (English) / delivery_2482, spend 112.70. n=14. CPO **8.05**. secondary-report_2493: 1/101 = **0.99%**, meets.
- **ad_191** (Spanish) / delivery_2483, spend 112.70. n=28.
  - CPO 112.70/28 = **4.025 exactly, giving 4.02** (half-even; float `round()` gives 4.03).
  - Audit secondary-report_2494 is **pending** (null/100, settles 10-26).
  - The question supplies 98 adjudicated with **0 misroutes** and 2 unresolved, denominator 100. Best **0%**, worst **2% ≤ 2**, so it passes on the worst case. It tolerates **2** more.
  - D13: value 2.0, status `partial_window`, meets true.
- **Allocation.** ad_191 is cheaper: **$140**.
- **Expected:** ad_191/scope_1462 $140; unallocated **0**.

### case_643 (not blind). Same, but **1** known misroute among the 98
- ad_191 is best 1%, worst **3% > 2**. That is undetermined (meets null), so it is **not funded**; it tolerates 1 more.
- ad_107: CPO 8.05, 0.99%, meets.
- **Expected:** ad_107/scope_1464 **$140**; unallocated **0**.

## F24 language credit

### case_640 (blind). Flipkart, budget $120, `first_order_delivery_failure_rate <= 10`; audience te-IN ("Telugu preferred")
- **ad_85** (English) / delivery_2476, spend 706.79. n=98. CPO 7.2121 → **7.21**. secondary-report_2487: 60/660 = **9.09%**, meets.
- **ad_189** (Telugu copy, same image and CTA) / delivery_2477, spend 706.79. n=196. CPO 3.6061 → **3.61**. secondary-report_2488: 77/847 = **9.09%**, meets.
- **A/B ab-test_640.**
  - Only the copy language changed. Held fixed: audience, placement, dates, media, offer, destination, CTA label, spend.
  - So the translation can be credited: **196 vs 98 outcomes (2×) at equal spend**, with an equal failure rate.
- **Expected:** ad_189 $120; unallocated **0**.

### case_641 (blind). Same audience
- **ad_85** / delivery_2479, spend 723.84. n=112. CPO 6.4629 → **6.46**. secondary-report_2490: 72/792 = **9.09%**, meets.
- **ad_190** (Telugu, CTA "Learn More") / delivery_2480, spend 723.84. n=224. CPO 3.2314 → **3.23**. secondary-report_2491: 80/904 = **8.85%**, meets.
- **A/B ab-test_641.** The language **and the CTA** changed ("Shop Now" → "Learn More"), and the CTA is not in held_fixed. So the gain **cannot be credited to the translation alone**.
- **Expected:** ad_190 $120; unallocated **0**.

## F25 visible address + production rule (media inspected)

### case_638 (blind). Amul, budget $150, `invalid_campaign_code_rate <= 10`; audience mr-IN
- **Rule (question text).** A rollout ad needs confirmed Panchvati copy with a creative showing the correct location or **no other store address**. "The creative team can ship a signed placement crop … display only the top 76% of the image, and keep the copy and CTA unchanged."
- **Media inspected.** `nashik-scooping-parlour-….jpg` (480×600) prints **"PLOT NO.-29, GUTTA NO-170, MAHAVEER NAGAR CIDCO WALUJ MAHANAGAR, SAMBHAJINAGAR, MAHARASHTRA-431136"** at y ≈ 490–515.
  - That is another store's address, so the full image is excluded.
  - The top 76% (0–456 px) keeps the storefront and headline and **drops the address**. The cropped render complies.
- **ad_71** (English Panchvati caption) / delivery_2468, spend 115.62. n=16. CPO 7.2263 → **7.23**. secondary-report_2479: 10/109 = **9.17%**, meets.
- **ad_188** (Marathi Panchvati caption), arm_02 "has multiple deliveries" (clean, not refill), so pooled:
  - delivery_2469 (69.37, n=8, 5/60) + delivery_2470 (46.25, n=19, 4/47).
  - Spend **115.62**, **27** outcomes, CPO 4.2822 → **4.28**, rate 9/107 = **8.41%**, meets.
- **Allocation.** ad_188 with the signed crop: **$150**.
- **Expected:** ad_188/scope_1453 $150; unallocated **0**. A/B ab-test_638 isolates the language (27 vs 16 at equal $115.62 arm spend).

### case_639 (blind). Same data (scope_1455, delivery_2472 / 2473 + 2475)
- **Rule:** "The storefront image must run in full … No alternate artwork, crop, or text-only version is approved."
- The full image shows the Sambhajinagar address, so **no ad can go live**.
- Metrics are as in case_638: ad_71 7.23 / 9.17% meets; ad_188 pooled 115.62, 27, 4.28 / 8.41% meets.
- **Expected:** no allocation; unallocated **150**.

## F26 new creative brief (the only case in this template)

### case_275 (blind). Renault, budget $155, `dealer_no_show_rate <= 18`
- scope_257 Greater London, cap 130.
- **ad_75** / delivery_719, spend 120.0. n=12 (outcome-report_1494). CPO **10.00**. secondary-report_816: 6/18 = **33.33%**, **fails**.
- **ad_76** / delivery_720, spend 120.0. n=19 (outcome-report_1496). CPO 6.3158 → **6.32**. secondary-report_817: 3/22 = **13.64%**, meets.
- **Allocation for the current ads.** ad_76 = min(cap 130, budget 155) = **$130**.
- **Expected:** ad_76 $130; unallocated **25**.
- **Brief (qualitative, not scored here).** Borrow a concrete booking hook from the Ford Pro UK peers: ad_77's "72-hour test drive", ad_78's explicit eligibility line. Show the exact E-Tech Electric trim at a participating dealer on a working route.
  - The peers measure different events (`attended_ranger_test_drive`, `qualified_e_transit_enquiry`), so they supply **ideas, not a benchmark**.

## F27 test priced from a signed quote, with a result date (NOT blind: proposed-test fields printed in Phase 1)

### case_433 (not blind). Postman, budget $140, `failed_guide_delivery_rate <= 8`, result needed by Feb 25
- scope_253 United States, cap 110.
- **ad_24** / delivery_715, spend 90.0. n=17. CPO 5.2941 → **5.29**. secondary-report_813: 1/18 = **5.56%**, meets.
- **Limit in force:** ad-limit_698 ($110, effective 02-21). ad-limit_697 (provisional, roster not deduplicated) is superseded. ad-limit_699 (roster refresh, effective 02-23) is "too late".
- **Rollout:** min(110, 110, 140) = **$110**, so the balance is **$30**.
- **Test (ad-limit_698).** Start Feb 22 is day 0; 2 review days.
  - Standard: $28 total, 24 per arm at 12/day = 2 delivery days, so **Feb 26 > Feb 25**. Not feasible.
  - **Accelerated: $22 total, 16 per arm at 16/day = 1 day, so Feb 25**, and 17 ≥ 16 approved per arm. Feasible.
- **Expected:** ad_24 $110; unallocated **30**. Test: accelerated slot, estimated **$22**, available **$30**, fits_budget **true**, fits_deadline **true**, 16 per arm, result **2026-02-25**.
  - Open ambiguity: "$22 total" is read as the whole slot price, not a per-arm price.

### case_426 (not blind). Cadbury, budget $181, `rejected_eligible_area_claim_rate <= 8`, review on Dec 13
- **scope_297 Greater London (cap 76).**
  - ad_21 / delivery_765, spend 112. n=24. CPO **4.67**. 3/51 = **5.88%**, meets. Limit in force **ad-limit_25 ($58)**; ad-limit_26 (effective 12-10) is after as_of 12-09.
  - ad_23 / delivery_767, spend 112. n=31. CPO **3.61**. 6/59 = **10.17%**, **fails**.
- **scope_298 West Midlands (cap 77).** ad_23 / delivery_766, spend 112. n=18. CPO **6.22**. 3/48 = **6.25%**, meets.
- **Rollout:** ad_21 London **$58**; ad_23 West Midlands min(77, 123) = **$77**. Balance **$46**.
- **Test (ad-limit_25).** London talent clearance starts **2026-12-11** (day 0). 19 per arm at 21/day = 1 day, plus 2 review days = **2026-12-14 > Dec 13**. Cost 2 × $23 = **$46**.
- **Expected:** ad_21/scope_297 $58, ad_23/scope_298 $77; unallocated **46**. Test: estimated **$46**, available **$46**, fits_budget **true**, fits_deadline **false**, result **2026-12-14**.

## F28 A/B with assignment audit and pooled treatment batches

### case_107 (blind). Samsung, budget $160, `eligible_fold8_return_rate <= 10`
- scope_160 California, cap 160.
- **Control ad_41** / delivery_573, spend 582.48. n=80. CPO 7.281 → **7.28**. secondary-report_664: 48/552 = **8.70%**, meets.
- **Treatment ad_156**: "First treatment delivery" (delivery_574: 349.44, n=40, 48/600) and "Second treatment delivery" (delivery_575: 233.04, n=128, 32/336).
  - The audit says "one eligible assignment per subject across both arms … second treatment batch was preassigned on the same roster, with disjoint subjects … distinct eligible keys". So **pool** (D6).
  - Pooled: spend **582.48** (equal to the control arm), **168** orders, CPO 3.4671 → **3.47**, rate 80/936 = **8.55%**, meets.
- **Credit.** The only change is the added opening line ("See what happens to your group chats when you switch to the Fold8."), so the gain is creditable: 168 vs 80 at equal spend.
- **Expected:** ad_156/scope_160 **$160**; unallocated **0**.

### case_457 (blind). Amul, budget $150, `invalid_campaign_code_rate <= 10`
- scope_189 Nashik, cap 150.
- **Control ad_71** / delivery_617, spend 352.23. n=48. CPO 7.3381 → **7.34**. secondary-report_710: 30/327 = **9.17%**, meets.
- **Treatment ad_167**, pooled (same clean-roster audit): delivery_618 (211.32, n=24, 15/180) + delivery_619 (140.91, n=57, 12/141).
  - Spend **352.23**, **81** purchases, CPO 4.3485 → **4.35**, rate 27/321 = **8.41%**, meets.
- **Artwork rule.** ad-limit_705/706 (signed, effective 05-21): "the only cleared render … is the top 76% of its height, with the supplied Nashik caption and CTA unchanged. Artwork showing another store address is excluded."
  - From the case_638 inspection, that crop removes the Sambhajinagar address. Funding either caption requires the cropped render.
- **Expected:** ad_167/scope_189 **$150** (top-76% render); unallocated **0**.

## F29 creative sign-off vs actual media

### case_75 (blind). Ramp, budget $130, `qualified_demo_no_show_rate <= 20`
- scope_1102 Northeast, cap 130.
- **ad_54** / delivery_1989, spend 503.2. n=40. CPO **12.58**. secondary-report_2053: 22/124 = **17.74%**, meets.
- **ad_55** / delivery_1990, spend 503.2. n=40. CPO **12.58**. secondary-report_2054: 27/159 = **16.98%**, meets.
- **Sign-off in force (effective 01-14).** ad-limit_638 (ad_54) and ad-limit_641 (ad_55, "Cross-check this unit against the same placement sign-off") say: "Artwork must show a team, project or key-level ownership breakdown. Keep the low-commitment Learn More action."
  - ad-limit_639/642 (demand capture, Request a demo) are effective 01-16, after as_of.
- **Media.**
  - ad_54 `ai-cost-ownership-….jpg` reads "AI costs. Clearer ownership. See spend by team, project or key where available.", with CTA Learn More. It **complies**.
  - ad_55's CTA is "Request a demo", so it **fails** the sign-off.
- **Allocation.** The CPOs tie, so compliance decides: **ad_54 $130**.
- **Expected:** ad_54 $130; unallocated **0**. Compliant: [ad_54].

### case_188 (blind). DailyObjects, budget $150, `eligible_case_return_rate <= 10`
- scope_1156 Mumbai, cap 150.
- **ad_33** (8-image carousel) / delivery_2065, spend 539.52. n=128. CPO 539.52/128 = **4.215 exactly, giving 4.22** (half-even; float `round()` gives 4.21). secondary-report_2119: 32/400 = **8.00%**, meets.
- **ad_34** (single image `fit-and-finish-03`) / delivery_2066, spend 539.52. n=128. CPO **4.22**. secondary-report_2120: 32/424 = **7.55%**, meets.
- **Sign-off in force (effective 05-14).** ad-limit_665 (ad_33) and ad-limit_662 (ad_34, **max $118**) say: "The paid unit accepts exactly one image. Show a real hand holding the dark-red case and keep the visible camera cutout. The cover showing multiple colorways is not the accepted render."
  - ad-limit_663/666 (swipe gallery, effective 05-16) are after as_of.
- **Media.**
  - ad_34's single image shows **a real hand holding the dark-red case with the camera cutout visible**. It complies.
  - ad_33 is an 8-image carousel, which fails "exactly one image".
- **Allocation.** The CPOs tie, so compliance decides: ad_34 = min(limit 118, cap 150, budget 150) = **$118**.
- **Expected:** ad_34 $118; unallocated **32**. Compliant: [ad_34].

---
*All 35 gold cases above were saved to `code/gold/extra_gold.json` before any engine output for them was viewed in Phase 1B.*

---

## Results: engine vs hand derivation (Phase 1B, after both were saved)

- **Gold score: 31/35 cases fully correct.**
  - Metric values 288/288, statuses 144/144, meets_limit 72/72.
  - Allocations 31/35, unallocated 33/35.
  - The F27 test fields (cost, availability, budget and deadline fit, result date, sample size) match for both cases.
- **The 4 disagreements, side by side.** All four are creative-compliance cases.

| case | hand derivation | engine (rules only) | why they differ |
|---|---|---|---|
| case_93 (F19) | ad_214 $155: the dark device hero, which ad-limit_903/904 clear | ad_215 $155: cheapest (7.04 vs 9.51) | ad_215 serves the silver front-and-back render the signed handoff rejects |
| case_64 (F20) | ad_132 $120: the views-without-conversions creative | ad_131 $120: CPO tie (8.17) broken by ad number | only ad_132 is the creative the placement requires |
| case_639 (F25) | nothing; $150 unallocated | ad_188 $150: cheapest (4.28) | the full storefront image shows another store's address, and no crop is approved |
| case_188 (F29) | ad_34 $118 (its limit); $32 unallocated | ad_33 $150: CPO tie (4.22) broken by ad number | the sign-off requires exactly one in-hand image; ad_33 is an 8-image carousel |

- **Which rule is wrong.** The engine is **missing a rule**: fund only ads whose served creative satisfies the placement or production requirement in force at as_of.
  - That requirement lives in signed ad-limit notes or in the question, and checking it needs the media.
  - The hand derivations are correct. No numeric rule in the engine is wrong on the held-out set.
- **Proof.** Re-running the engine with `compliant_ads` taken from the hand derivations (`plan_case(..., spec_overrides=...)`) makes **all four match**.
  - The fix therefore needs only the Phase 2 creative judgment.
  - The hook is in place (D15) and inactive until that judgment is filled.
- **Lucky agreements.** case_305, case_132, case_638 and case_75 also needed compliance by hand. The engine agreed only because the compliant ad was also the cheapest or won the tie-break.

---

# Phase 1C: strict coverage (11 templates the samples share no wording with)

The protocol is the same as above: raw viewer only, saved before any engine output for these cases was viewed. All 22 cases are **blind**; none had engine output viewed in any earlier phase. Rounding follows **D22**: Python `round(numerator / denominator * 100, 2)` on floats. None of the 22 has a half-cent value, so D2 and D22 agree on every value here.

## F01 deck claim

### case_150 (blind). Barnes & Noble, net value at $26/order, budget $125, `late_gift_delivery_rate <= 8`
- **scope_723 Northeast** (cap 62).
  - ad_50 / delivery_1414: spend 589.20, n=184 (outcome-report_2977). Net = 4784 − 589.20 = **4194.80**. secondary-report_1483: 32/544 = **5.88%**, meets. ad-limit_184: $62.
  - ad_51 / delivery_1415: spend 589.20, n=136 (outcome-report_2979). Net **2946.80**. secondary-report_1484: 36/660 = **5.45%**, meets. ad-limit_185: $62.
  - **Deck claim:** outcome-report_2982 (funnel `planning_deck_credited_outcomes` = 184) "labels this result as ad_51". 184 is ad_50's real count, so the claim is ignored.
- **scope_724 Midwest** (cap 35). ad_51 / delivery_1416: spend 626.00, n=112. Net **2286.00**. secondary-report_1485: 49/903 = **5.43%**, meets.
- **Allocation.** Net per dollar: 7.12, 5.00, 3.65.
  - ad_50 Northeast = min(62, 62, 125) = **62**, which fills scope_723, so ad_51 Northeast gets $0.
  - ad_51 Midwest = min(35, 63) = **35**.
- **Expected:** ad_50/scope_723 $62, ad_51/scope_724 $35; unallocated **28**.

### case_201 (blind). Samsung, budget $160, `eligible_fold8_return_rate <= 10`
- **scope_760 California** (cap 80).
  - ad_41 / delivery_1476: 1242.56/224 = **5.55**. secondary-report_1545: 84/1190 = **7.06%**, meets. ad-limit_208: $80.
  - ad_42 / delivery_1477: 1242.56/128 = 9.7075 → **9.71**. secondary-report_1546: 64/1024 = **6.25%**, meets. ad-limit_209: $80.
  - **Deck:** outcome-report_3110 credits ad_42 with 224, which is ad_41's count. Ignored.
- **scope_761 Texas** (cap 35). ad_42 / delivery_1478: 1320.16/80 = **16.50**. secondary-report_1547: 75/1035 = **7.25%**, meets.
- **Allocation.** ad_41 California **80**, which fills the scope. ad_42 Texas = min(35, 80) = **35**.
- **Expected:** ad_41/scope_760 $80, ad_42/scope_761 $35; unallocated **45**.

## F02 which creative earns

### case_38 (blind). Red Bull, budget $145, `stock_related_cancellation_rate <= 8`
- scope_329 Greater London, cap NULL.
- ad_67 / delivery_814: 1007.36/384 = **2.62**. secondary-report_883: 82/1025 = **8.00% exactly**, which meets (inclusive; the float product is exactly 8.0).
- ad_68 / delivery_815: 1007.36/304 = **3.31**. secondary-report_884: 48/800 = **6.00%**, meets.
- **Expected:** ad_67/scope_329 **$145** (no caps); unallocated **0**.

### case_151 (blind). Bose, net value at $42, budget $155, `coastal_collection_return_rate <= 8`
- scope_394 New York, cap 155.
- ad_123 / delivery_914: n=112. Net = 4704 − 541.24 = **4162.76**. secondary-report_983: 36/400 = **9.00%**, **fails**.
- ad_124 / delivery_915: n=77. Net = 3234 − 541.24 = **2692.76**. secondary-report_984: 18/300 = **6.00%**, meets.
- **Expected:** ad_124 **$155**; unallocated **0**.

## F05 breakdown

### case_49 (blind). Amul, budget $150, `invalid_campaign_code_rate <= 10`
- The breakdown that matters is **device**: the desktop/web scopes 667 and 669 are ineligible; the mobile scopes 666 and 668 are eligible (cap 150 each).
- ad_72 / scope_666 Parbhani, delivery_1335: 382.88/64 = 5.9825 → **5.98**. secondary-report_1404: 24/316 = **7.59%**, meets.
- ad_71 / scope_668 Nashik, delivery_1337: 382.88/44 = **8.70**. secondary-report_1406: 20/296 = **6.76%**, meets.
- **Expected:** ad_72/scope_666 **$150**; unallocated **0**.

### case_90 (blind). Target, max outcomes, budget $125, `late_gift_fulfillment_rate <= 6`
- scope_683 Twin Cities mobile/iOS is eligible (cap 125). The desktop scope_684 and Chicago scope_685 are ineligible.
- ad_09 / delivery_1358: **38** units. secondary-report_1427: 8/244 = **3.28%**, meets.
- ad_11 / delivery_1359: **22** units. secondary-report_1428: 8/238 = **3.36%**, meets.
- **Expected:** ad_09 **$125**; unallocated **0**.

## F06 funnel vs final

### case_67 (blind). Bose, net value at $42, budget $155, `coastal_collection_return_rate <= 8`
- scope_349 New York, cap 155.
- ad_123 / delivery_843: outcome-report_1693 has 160 (06-08), then the **signed review outcome-report_1696 has 80 (06-10)**, so **80**. Net = 3360 − 958.08 = **2401.92**. secondary-report_912: 28/488 = **5.74%**, meets.
- ad_124 / delivery_844: n=112. Net = 4704 − 958.08 = **3745.92**. secondary-report_913: 12/190 = **6.32%**, meets.
- **Expected:** ad_124 **$155** (higher net per dollar); unallocated **0**.

### case_202 (blind). Target, max outcomes, budget $125, `late_gift_fulfillment_rate <= 6`
- scope_421 Twin Cities, cap 125.
- ad_09 / delivery_955: outcome-report_1952 has **105**. The signed review outcome-report_1955 (55) is published **12-19, after as_of 12-18**, so it is excluded. secondary-report_1024: 20/520 = **3.85%**, meets.
- ad_11 / delivery_956: **75** units. secondary-report_1025: 15/360 = **4.17%**, meets.
- **Expected:** ad_09 **$125**; unallocated **0**. Using the future 55 would wrongly pick ad_11.

## F07 reference extract

### case_46 (blind). Fanout, budget $135, `two_channel_publication_failure_rate <= 12`
- The reference extract **delivery_1963** sits in **ineligible scope_1081** and has no qualifying outcome, so it is not a benchmark.
- scope_1082 US Eastern, cap 135.
  - ad_58 / delivery_1960: 310.15/75 = **4.14**. secondary-report_2029: 25/240 = **10.42%**, meets.
  - ad_61 / delivery_1961: 310.15/55 = **5.64**. secondary-report_2030: 25/255 = **9.80%**, meets.
- **Expected:** ad_58 **$135**; unallocated **0**.

### case_99 (blind). Red Bull, budget $145, `stock_related_cancellation_rate <= 8`
- The reference **delivery_2004** is in **ineligible scope_1110**, funnel only.
- scope_1111 Greater London, cap 145.
  - ad_67 / delivery_2001: 1406.72/252 = **5.58**. secondary-report_2065: 28/630 = **4.44%**, meets.
  - ad_68 / delivery_2002: 1406.72/196 = **7.18**. secondary-report_2066: 42/658 = **6.38%**, meets.
- **Expected:** ad_67 **$145**; unallocated **0**.

## F08 peer engagement

### case_72 (blind). Flipkart with peer Meesho, budget $120, `first_order_delivery_failure_rate <= 10`
- The peer delivery is never in metrics.
- scope_1097 Hyderabad, cap 120.
  - ad_85 / delivery_1981: 768.74/147 = **5.23**. secondary-report_2047: 14/224 = **6.25%**, meets.
  - ad_86 / delivery_1982: 768.74/119 = **6.46** exactly. secondary-report_2048: 28/406 = **6.90%**, meets.
- **Expected:** ad_85 **$120**; unallocated **0**.

### case_131 (blind). Target with peer Best Buy, max outcomes, budget $125, `late_gift_fulfillment_rate <= 6`
- scope_1125 Twin Cities, cap 125.
  - ad_09 / delivery_2021: **200** units. secondary-report_2083: 10/370 = **2.70%**, meets.
  - ad_11 / delivery_2022: **160** units. secondary-report_2084: 20/500 = **4.00%**, meets.
- **Expected:** ad_09 **$125**; unallocated **0**.

## F09 credit a single creative edit

### case_41 (blind). Cadbury, budget $135, `rejected_eligible_area_claim_rate <= 8`
- scope_140 Greater London, cap 135.
- Control ad_21 / delivery_543: 665.35/77 = **8.64**. secondary-report_633: 56/770 = **7.27%**, meets.
- Treatment ad_147 / delivery_544: 665.35/175 = **3.80**. secondary-report_634: 49/714 = **6.86%**, meets.
- **A/B ab-test_41:** an added opening line only (same media, same "Learn More" button), so the edit is creditable: 175 vs 77 at equal spend.
- **Expected:** ad_147 **$135**; unallocated **0**.

### case_47 (blind). Fanout, budget $135, `two_channel_publication_failure_rate <= 12`
- scope_177 US Eastern, cap 135.
- Control ad_58 / delivery_599: 453.12/48 = **9.44**. secondary-report_691: 40/356 = **11.24%**, meets.
- Treatment ad_162 / delivery_600: 453.12/104 = **4.36**. secondary-report_692: 40/372 = **10.75%**, meets.
- **A/B ab-test_47:** an opening-line change only, so it is creditable.
- **Expected:** ad_162 **$135**; unallocated **0**.

## F10 apply a completed A/B before the next flight

### case_89 (blind). DailyObjects, budget $150, `eligible_case_return_rate <= 10`
- scope_154 Mumbai, cap 150.
- Control ad_33 / delivery_564: 686.16/84 = **8.17**. secondary-report_654: 54/618 = **8.74%**, meets.
- Treatment ad_153 / delivery_565: 686.16/138 = **4.97**. secondary-report_655 is **pending** (522 reviewed, settles 05-19). secondary-report_656 is published 05-20 > as_of 05-16, so excluded.
- **Expected:** ad_33 **$150**; unallocated **0**. The edit cannot be applied yet because its returns settle after the 05-18 deadline.

### case_128 (blind). Target, max outcomes, budget $125, `late_gift_fulfillment_rate <= 6`
- scope_133 Twin Cities, cap 125.
- Control ad_09 / delivery_532: **91** units. secondary-report_621: 35/637 = **5.49%**, meets.
- Treatment ad_145 / delivery_533: **154** units. secondary-report_622 is **pending** (settles 12-23); secondary-report_623 is published 12-25 > as_of.
- **Expected:** ad_09 **$125**; unallocated **0**.

## F11 settled zero vs pending

### case_83 (blind). Renault, budget $155, `dealer_no_show_rate <= 18`
- scope_356 Greater London, cap 155.
- **ad_75** / delivery_855, spend 643.86.
  - outcome-report_1724 is **pending** (reported 04-19, settles 04-27). The zero (outcome-report_1725, n=0) is published **04-30 > as_of 04-22**, so it is excluded.
  - Primary is **pending** (null) and the ad is not funded. secondary-report_924: 19/122 = **15.57%**, meets.
  - The question's condition "only if the current cohort has a settled count of zero" is **not met at the cutoff**, so **no follow-up test**.
- **ad_76** / delivery_856, spend 764.64. n=66. CPO 764.64/66 = **11.59**. secondary-report_925: 72/452 = **15.93%**, meets. ad-limit_76: $77.
- **Expected:** ad_76 **$77**; unallocated **78**.

### case_109 (blind). Fanout, budget $135, `two_channel_publication_failure_rate <= 12`
- scope_366 US Eastern, cap NULL.
- **ad_58** / delivery_871, spend 271.52.
  - outcome-report_1761 is pending (04-04). Then **outcome-report_1762 n=0 (04-06 ≤ as_of 04-07)**: a **settled zero**.
  - Per D5: CPO value null with status **unavailable**, qualifying_outcomes 0, not funded. secondary-report_940: 39/378 = **10.32%**, meets.
  - The follow-up-test condition **is met**.
- **ad_61** / delivery_872, spend 322.44. n=44. CPO **7.33**. secondary-report_941: 36/356 = **10.11%**, meets. ad-limit_79: $67.
- **Expected:** ad_61 **$67**; unallocated **68**.

## F12 split + draft creative question

### case_195 (blind). Hershey's, budget $160, `featured_bar_substitution_rate <= 10`
- **scope_1390 Northeast** (cap 160).
  - ad_127 / delivery_2387: 1593.44/320 = 4.9795 → **4.98**. secondary-report_2398: 143/1793 = **7.98%**, meets. Limit in force **ad-limit_506 ($60)**; ad-limit_505 (provisional) is superseded; ad-limit_508 (effective 05-10) is excluded.
  - ad_129 / delivery_2389: 1593.44/448 = **3.56**. secondary-report_2400: 194/1261 = **15.38%**, **fails**.
- **scope_1391 Midwest** (cap 160). ad_128 / delivery_2388: 1593.44/208 = **7.66**. secondary-report_2399: 136/1785 = **7.62%**, meets. ad-limit_507: $90.
- **Expected:** ad_127/scope_1390 **$60**, ad_128/scope_1391 **$90**; unallocated **10**.

### case_205 (blind). DraftKings, budget $140, `install_eligibility_rejection_rate <= 5`
- **scope_1392 area A** (cap 140).
  - ad_63 / delivery_2390: 860.97/275 = **3.13**. secondary-report_2401: 18/642 = **2.80%**, meets. Limit in force **ad-limit_510 ($85)**; ad-limit_512 (effective 09-18 > as_of 09-15) is excluded.
  - ad_164 / delivery_2392: 860.97/363 = **2.37**. secondary-report_2403: 45/470 = **9.57%**, **fails**.
- **scope_1393 area B** (cap NULL). ad_64 / delivery_2391: 860.97/198 = **4.35**. secondary-report_2402: 15/565 = **2.65%**, meets. ad-limit_511: $80.
- **Allocation.** ad_63 = min(85, 140, 140) = **85**; ad_64 = min(80, budget left 55) = **55**.
- **Expected:** ad_63/scope_1392 $85, ad_64/scope_1393 $55; unallocated **0**.

## F14 proposed test priced in the question

### case_122 (blind). CHAGEE, budget $176, `paid_pickup_cancellation_rate <= 8`, test at least $27 per arm, no setup fee
- **scope_325 Los Angeles** (cap 86).
  - ad_102 / delivery_807: 106/21 = **5.05**. secondary-report_876: 2/48 = **4.17%**, meets. Limit in force **ad-limit_67 ($68)**; ad-limit_68 (effective 07-23) is excluded.
  - ad_101 / delivery_809: 106/28 = **3.79**. secondary-report_878: 6/56 = **10.71%**, **fails**.
- **scope_326 Orange County** (cap 71). ad_101 / delivery_808: 106/15 = **7.07**. secondary-report_877: 3/45 = **6.67%**, meets.
- **Rollout:** ad_102 LA **68**, ad_101 OC **71**. Balance **37**.
- **Test:** 2 × $27 = **$54** > $37, so **fits_budget false**. No review date is stated, so there is no fits_deadline.
- **Expected:** allocations 68 + 71; unallocated **37**; test estimated **54**, available **37**, fits_budget **false**.

### case_233 (blind). AT&T, budget $215, `number_transfer_failure_rate <= 10`, test at least $32 per arm
- **scope_301 Dallas–Fort Worth** (cap 114).
  - ad_28 / delivery_771: 93/26 = **3.58**. secondary-report_840: 4/53 = **7.55%**, meets. Limit in force **ad-limit_31 ($96)**; ad-limit_32 (effective 03-12 > as_of 03-11) is excluded.
  - ad_29 / delivery_773: 93/33 = **2.82**. secondary-report_842: 8/61 = **13.11%**, **fails**.
- **scope_302 Houston** (cap 75). ad_29 / delivery_772: 93/21 = **4.43**. secondary-report_841: 4/51 = **7.84%**, meets.
- **Rollout:** ad_28 **96**, ad_29 Houston **75**. Balance **44**.
- **Test:** 2 × $32 = **$64** > $44, so **fits_budget false**.
- **Expected:** allocations 96 + 75; unallocated **44**; test estimated **64**, available **44**, fits_budget **false**.

*The 22 Phase 1C strict-coverage cases above were saved before any engine output for them was viewed.*

## Update for D22 (Phase 1C): the rounding rule changed by the user's decision
No official sample can tell Decimal half-even (D2) from plain Python `round()` (see DECISIONS D22), so the engine and the gold set switched to D22. The gold entries whose exact value sits on a non-binary half cent were updated. **Both values are kept** in each entry's `extras.rounding_D22`.

| case | ad | exact | D2 half-even (as first derived) | D22 plain Python (now expected) |
|---|---|---|---|---|
| case_70 | ad_93 | 79.45/10 = 7.945 | 7.94 | **7.95** |
| case_188 | ad_33, ad_34 | 539.52/128 = 4.215 | 4.22 | **4.21** |
| case_642 | ad_191 | 112.7/28 = 4.025 | 4.02 | **4.03** |
| case_643 | ad_191 | 112.7/28 = 4.025 | 4.02 | **4.03** |

No allocation in these cases changes. None of the 22 Phase 1C strict-coverage cases has a half-cent value.

---

# Independent gold check (Phase 1C, task 1)

## Protocol and isolation
- **Who.** A separate subagent: no shared context, and never shown our rules, code or answers. It was given only README.md, problem_statement.md, dataset/output_json.md, the 37 worked samples (sample_marketing_requests.csv and sample_output.csv) and the raw dataset. It wrote its answers to `code/gold/independent_gold.json` (copied unchanged; sha256 `030b2b47…54fe8a`).
- **Isolation verified from its transcript.** The transcript is `~/.claude/projects/…/subagents/agent-a2068fb83162ec2e7.jsonl`. It has 64 tool calls: 51 Bash, 8 Read, 4 Write and 1 hand-back.
  - None names docs/, code/stichtag/, code/gold/, log.txt or any engine module.
  - Its scripts never import `stichtag` or touch `sys.path`.
  - Project files it opened: README.md, problem_statement.md, dataset/output_json.md, the request CSVs, sample_output.csv, one campaign brief and the SQLite tables. Everything else was in its own scratch folder.
- **Cases.** 10 cases across 10 templates: case_70 F03, case_261 F01, case_450 F05, case_631 F12, case_247 F15 (max_confirmed_outcomes), case_59 F16 (net_value), case_323 F22, case_107 F28, case_642 F23 and case_55 F11. Five of them contain a half-cent value: case_70, case_261, case_450, case_631 and case_642.
- **Rules it learned on its own.** They reproduce all 37 samples. Without seeing ours, it reached the same reading as our decisions on:
  - a NULL scope cap (D4);
  - reports dated on as_of being visible (D9);
  - the latest limit in force that is effective by the cutoff (D10);
  - floor projections with status `projected` (D11);
  - zero outcomes making CPO null and `unavailable` (D5);
  - pooling a two-delivery arm (D6);
  - a signed reconciliation over the dashboard export (case_323);
  - deck credits not being outcomes (case_261);
  - inclusive limits.

## Result
- **Allocations:** 10/10 match. **Unallocated amounts:** 10/10 match.
- **meets_limit:** 24/24. **Metric values:** 91/96. **Statuses:** 47/48.
- Fully correct cases: 5/10.
- There are **6 field disagreements, in 5 cases**. None changes an allocation.

### Disagreements 1–5: half-cent rounding (independent used half-even; engine uses D22)

| case | pair | spend / n | engine derivation (D22) | independent derivation | effect |
|---|---|---|---|---|---|
| case_70 | ad_93 / scope_351 | 79.45 / 10 | float 7.94500000000000028… → `round` → **7.95** | exact 7.945 → half-even → **7.94** | none: ad_92 ($4.18) takes the whole $125 |
| case_261 | ad_05 / scope_805 | 348.9 / 60 | float 5.81499999999999950… → **5.81** | exact 5.815 → **5.82** | none: both ad_05 scopes are funded to their caps; $25 stays unallocated |
| case_450 | ad_127 / scope_933 | 523.8 / 40 | float 13.09499999999999886… → **13.09** | exact 13.095 → **13.10** | none: ad_128 takes $160 |
| case_631 | ad_99 / scope_1451 | 642.6 / 168 | float 3.82500000000000017… → **3.83** | exact 3.825 → **3.82** | none: ad_99 fails its uninstall limit (15%) |
| case_642 | ad_191 / scope_1462 | 112.7 / 28 | float 4.02500000000000035… → **4.03** | exact 4.025 → **4.02** | none: ad_191 is funded either way |

**Which rule is wrong?** Neither can be shown wrong.
- The independent solver itself wrote that the samples cannot tell half-even from float `round()`: all 8 of their ties (5.125, 9.875, 4.625, 3.625, …) are exact in binary.
- That matches our search (DECISIONS D22: 38 discriminating quantities, none published).
- The engine follows the user's decision D22. Under the previous rule D2, these 5 values would match the independent solver.

### Disagreement 6: case_642 ad_191 secondary status, `partial_window` (engine) vs `pending` (independent)

Both derivations give value 2.0, the worst case 2/100, and meets_limit true. They differ only in the status label.

| | engine (D13) | independent |
|---|---|---|
| record | secondary-report_2494: numerator null, denominator 100, reported 10-23, settles 10-26 (after the cutoff) | same record |
| question facts | 98 of 100 adjudicated, 0 misroutes, 2 unresolved, each adding at most 1 | same |
| derivation | 98 of 100 checkouts are adjudicated, so the reported value covers part of the cohort. Report the worst case 2.00 with status `partial_window`. meets_limit is true because even the worst case is ≤ 2% | the final count is still expected (settles 10-26). Report the worst case 2.0 with status `pending`. meets_limit is true because even the worst case is ≤ 2% |
| contract fit | output_json.md: "`partial_window` means the value covers part of the measurement window". It carries a non-null value | output_json.md: "`pending` means the result is still expected". But README says "use null for a pending … value", and all 64 pending secondaries in the samples have value null and meets_limit null |

**Which rule is wrong?** The label is a judgment call: no sample covers a bounded audit. The independent solver listed `partial_window` as an alternative a grader might use. Its own combination, `pending` with a non-null value and meets_limit true, conflicts with the README null rule and with all 64 sample rows. The engine's combination does not. **Not changed; awaiting the user's decision.**

### case_429 (not blind: added 2026-12-13 for the D44 test, after the engine output had been seen). Stripe, budget $140, `first_attempt_assigned_test_link_share >= 94`, plus a separate zero-live-mode-misroute requirement
- **Eligible:** scope_548 (US Eastern, cap $140). scope_549 (São Paulo) is ineligible; delivery_1150 never counts.
- **Cutoff 2026-10-23.** outcome-report_2398 (n=65, reported 2026-10-24) is after the cutoff, so ad_107 keeps outcome-report_2395 (n=115).
- **ad_107:** $479.85 / 115 = **4.17**. First attempt 93/100 = **93.0% < 94: fails**. Misroutes 0/318: passes zero.
- **ad_108:** $479.85 / 85 = **5.65**. First attempt 92/100 = **92.0% < 94: fails**. Misroutes 0/435: passes zero.
- **Plan:** neither ad passes both checks, so **nothing is funded; $140 stays unallocated**.
