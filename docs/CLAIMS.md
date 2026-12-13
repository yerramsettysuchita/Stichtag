# Claim catalog

**Principle (DECISIONS D26).** Every claim in a question is a hypothesis to verify, never a fact. The same holds for any record that is not the record of record. That covers:
- a deck, a planning label, a dashboard, a copied count or a "looks stronger" extract;
- a preliminary note.

Each claim is checked against the sealed ledger, meaning only records available by `as_of`. Only the record of record decides:
- the outcome-stage report for the delivery's own ad, in an eligible scope;
- the latest signed review or reconciliation;
- the signed note in force.

Each entry below gives the template, the claim pattern, two cases with the records that prove or disprove the claim, and the correct handling. Record IDs come from `code/tools_dev/raw_view.py <case>` (no engine import).

---

## F01 Deck credit and planning credits (34 cases)
- **Claim pattern.**
  - Question: "The latest performance deck credits one creative for …"
  - Record: a `funnel` row with event `planning_deck_credited_outcomes` whose definition says "Planning deck labels this result as ad_X across two delivery records. This is a planning attribution."

| case | the claim | record that disproves it |
|---|---|---|
| case_37 | outcome-report_2773 labels 154 orders as ad_97's | 154 is ad_98's count on delivery_1314 (outcome-report_2768). ad_97's own delivery_1315 has 88 (outcome-report_2770) |
| case_261 | outcome-report_3267 labels 105 kit requests as ad_01's | 105 is ad_05's count on delivery_1552 (outcome-report_3264). ad_01's own delivery_1551 has 75 (outcome-report_3262) |

- **Handling.** Credit each ad only with the outcome-stage report of its own delivery. A planning label is funnel data and is never an outcome (D9).

## F05 "Which breakdown matters": a city total is not a scope (44 cases)
- **Claim pattern.** "Where would the next spend be backed by the most efficient qualified delivery … Explain which breakdown matters." The most efficient-looking delivery in the named city runs in an ineligible device or audience.

| case | what looks best | record that decides |
|---|---|---|
| case_49 | Nashik desktop delivery_1338: 56 purchases (outcome-report_2817) | scope_669 (desktop) is ineligible. Only Nashik mobile/Android scope_668 can be funded: delivery_1337, 44 purchases (outcome-report_2815) |
| case_90 | Chicago delivery_1363 (62 units, outcome-report_2871) and Twin Cities desktop delivery_1361 (46 units, outcome-report_2867) | both scopes (scope_685, scope_684) are ineligible. Only Twin Cities mobile scope_683 counts: ad_09 38 (outcome-report_2861), ad_11 22 (outcome-report_2863) |

- **Handling.** Only eligible scopes enter metrics and allocations (AUDIT T4). The breakdown that matters is the scope's device, OS and audience, not the city.

## F06 Funnel count versus final result (12 cases)
- **Claim pattern.** "The client asks why <funnel event> and the final result disagree." The funnel count is presented as if it were the result.

| case | the funnel claim | record that decides |
|---|---|---|
| case_65 | 288 versus 258 announcements scheduled (outcome-report_1685 and outcome-report_1687) | only confirmed two-channel posts count: 69 (outcome-report_1686) and 51 (outcome-report_1688). Sydney's 84 (outcome-report_1691) is ineligible scope_348 |
| case_67 | ad_123 leads on orders placed, 488 (outcome-report_1692) | the signed review outcome-report_1696 replaces ad_123's cumulative 160 with 80 retained orders. ad_124 has 112 (outcome-report_1695) |

- **Handling.** Use `outcome`-stage rows only. A later signed review replaces the cumulative snapshot (D9, AUDIT T3).

## F07 Reference extract that "looks stronger" (38 cases)
- **Claim pattern.** "A past campaign report looks stronger. Does it give us a usable benchmark …? Use delivery_N as the reference extract."

| case | the extract | record that disproves it as a benchmark |
|---|---|---|
| case_46 | delivery_1963 | it runs in ineligible scope_1081, and its only record is a funnel count of 1,415 paid outbound clicks (outcome-report_4126). There are no qualifying outcomes |
| case_57 | delivery_1967 | it runs in ineligible scope_1084, with only 1,044 outbound clicks (outcome-report_4134) |

- **Variant.** In 19 cases the extract is a dashboard engagement export, for example case_99: outcome-report_4210 records "Engaged sessions. The final day is a partial export", and outcome-report_4211 is the session denominator with an incomplete final day.
- **Handling.** The extract is context only. It never enters metrics, allocations or limit checks.

## F08 Peer engagement as a target (19 cases)
- **Claim pattern.** "Can we use <peer brand> to set an engagement target …? Use delivery_N as the reference extract."

| case | the peer extract | record that disproves the target |
|---|---|---|
| case_68 | New Balance ad_95, delivery_1977 | its 1,269 engagement interactions (outcome-report_4154) and 72 in-store footwear sales (outcome-report_4155) measure a different brand's events, not retained Air Monarch IV orders |
| case_72 | Meesho ad_91, delivery_1984 | its 7,868 interactions (outcome-report_4169) and 154 Meesho first orders (outcome-report_4170) measure another client's event |

- **Handling.** A peer ad can inspire one creative idea, citing its detail. It is never funded and never a target (invariant `no_peer_ad`).

## F09 "The account team credits a single creative edit" (30 cases)
- **Claim pattern.** "The account team credits a single creative edit for the improvement in …"

| case | A/B record | verdict |
|---|---|---|
| case_41 | ab-test_41 arm_02: "Added an opening line to the existing ad copy." Nothing else changed | the claim holds. One element changed ($3.80 versus $8.64 per claim) |
| case_77 | ab-test_77 arm_02: an added opening line **and** "The CTA changed from … to …" | the claim fails. Two elements changed, so neither can take the credit |

- **Handling.** `engine.isolates_single_change` gives the credit only when the treatment names exactly one change.
- **Open defect, awaiting approval.** In case_47 the word "both" inside the quoted caption ("…check both publishing destinations.") is counted as a second change. One A/B row out of 210 is affected; see the Phase 1C report.

## F11 "Disappointing launch": a zero that may not be settled (20 cases)
- **Claim pattern.** "… after a disappointing launch …", plus an account note: "Recommend a follow-up creative test for ad_X only if the current cohort has a settled count of zero." Each case also has a `funnel` row "Dashboard placeholder. The signed qualifying outcome report controls the decision" showing 0.

| case | record | verdict |
|---|---|---|
| case_55 | outcome-report_1661: final count 0, reported 08-19, on the cutoff day. It replaces the open review outcome-report_1660 | the zero is settled. CPO is null with status `unavailable` (D5), and the follow-up test is warranted |
| case_83 | outcome-report_1724 is still open (settles 04-27). The final 0 (outcome-report_1725) is published 04-30, after the cutoff. Dashboard placeholder outcome-report_1728 shows 0 | the zero is **not** settled. The result is `pending` and no test is proposed |

- **Handling.** A zero counts only when the final report is published by as_of. The dashboard placeholder is never of record (D9).

## F22 Dashboard export versus signed reconciliation (2 cases)
- **Claim pattern.** "The delivery dashboard has a newer result than the eligibility team's signed seven-day reconciliation … A dashboard export marked operational can help explain demand."

| case | dashboard claim | record of record |
|---|---|---|
| case_164 | outcome-report_5212: 27 requests, "Operational dashboard export … includes repeated household submissions" | outcome-report_1879: 23, the signed seven-day reconciliation |
| case_323 | outcome-report_5211: 27 requests, operational export | outcome-report_2200: 13, the later signed reconciliation. It replaces the earlier signed 23 (outcome-report_2197) |

- **Handling.** The latest signed reconciliation by as_of decides. The operational export only explains demand (D9).

## F24 "What can the team credit to the translation?" (2 cases)

| case | A/B record | verdict |
|---|---|---|
| case_640 | ab-test_640: "Primary ad copy language from English to Telugu". Nothing else changed | credit the translation: Telugu $3.61 versus English $7.21 per order |
| case_641 | ab-test_641: language **and** CTA changed ("Learn More") | the translation alone cannot be credited |

- **Handling.** Same single-change rule as F09.

## F28 "The treatment looks better on the dashboard" (12 cases)
- **Claim pattern.** A dashboard view pools a refill delivery, or provisional sessions, into the treatment arm.

| case | the claim | record that decides |
|---|---|---|
| case_52 | the treatment looks better | arm_02 is delivery_622 alone: $211.32 for 24 purchases, $8.80, against the control's $7.34. Pooling refill delivery_623 (ineligible scope_193, 57 purchases) would make it look like $4.35 |
| case_219 | ad_146's arm | arm_02 is delivery_540 alone: $528.08 for 48 orders, $11.00, against $8.46. Refill delivery_541 (ineligible scope_139, 144 orders) is never pooled |

- **Variant.** case_58 outcome-report_1452 and outcome-report_1454 are "Provisional browser-session completions. Previews and migrated drafts may appear more than once". They are not of record.
- **Handling.** "Refill delivery" rows never join an arm (D6). Provisional and dashboard rows are not of record.

## F19 and F29 Preliminary note versus signed note (42 cases, record-level)
- **Claim pattern.** Earlier `ad_limits` reasons describe a different slot: "Preliminary slot spec superseded by the signed handoff", "The first quote was for …", "The working draft still describes …", "The unsigned version assumed …".

| case | earlier note (claim) | note in force at as_of |
|---|---|---|
| case_71 | ad-limit_815 / ad-limit_817, 07-13: a side-on fit view | ad-limit_819 / ad-limit_820, 07-15, the signed handoff: forward-facing outdoor running footage with the training caption |
| case_75 | ad-limit_637 / ad-limit_640, 01-11: the connected-provider demo slot with a direct demo action | ad-limit_638 / ad-limit_641, 01-14: cost-ownership artwork with the Learn More action |

- **Handling.** Only the latest note reported and effective by as_of applies (D10). Its creative rule is listed per case in `code/gold/compliance_manifest.json`.

---

## Claims that appear only in the official samples
None of the 500 scored questions uses this wording. The scored cases test the same traps through F05 and F07.

| sample | claim | record that disproves it | handling shown in the worked plan |
|---|---|---|---|
| case_02 | "An IKEA reviewer copied the 30 Chicago kit requests into the approval sheet" (copied reviewer count, a city named without a scope) | the 30 is outcome-report_40, in ineligible scope_35 (Chicago, 18–24). Eligible Chicago is scope_40 (18+) | fund ad_04 in eligible Chicago on its own 19 requests; "the city name alone gives the wrong answer" |
| case_07 | "The AT&T deck counts individual phone activity" | billing credits a household only when four lines are active and ports are complete (event `four_distinct_lines_active_and_ports_complete`, e.g. outcome-report_218) | count households, not lines |
| case_11 | "lead brief cites the largest number of confirmed guide downloads" | the volume leader ad_48 (outcome-report_338, 20 downloads) delivers 20/25 = 80% (secondary-report_188), below the 92% floor | fund ad_47 (15/16) instead |
| case_15 | "A historic area B delivery looks stronger" | its 30 first opens (outcome-report_498) are in ineligible scope_58 (es-US). Area A's eligible scope_73 has a $0 cap | fund ad_63 in eligible area B, scope_99 |
