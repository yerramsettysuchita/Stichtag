# STICHTAG decision log

Each entry gives the decision, the alternatives considered, why we chose it, and the evidence. Entries are numbered in the order they were made; later entries never rewrite earlier ones. If a decision is reversed, a new entry says so and points back.

---

## D1. A sealed evidence ledger per request (Phase 1)
- **Decision.** `build_ledger(case_id)` filters every record to what was published, effective or delivered by `as_of` *before* any rule runs. `check_sealed()` then proves that no record dated after the cutoff entered the ledger.
- **Alternatives.** (a) Pass `as_of` into every rule and filter at query time. (b) Trust the caller to filter.
- **Why.** One choke point is easier to test and to explain. A single forgotten filter would leak future evidence, and the data is full of it: 54 scored pairs have an outcome report published after as_of. In case_01, secondary-report_05 (0/28, published 06-08) would wrongly make the Seattle text ad pass.
- **Evidence.** AUDIT §8 T1. `test_trap01` checks all 537 ledgers.

## D2. Decimal with ROUND_HALF_EVEN for all money and rates (Phase 1)
- **Decision.** Exact Decimal arithmetic; floats pass through `str()`; rounding is half-to-even to the cent.
- **Alternatives.** (a) Python float `round()`. (b) Decimal ROUND_HALF_UP.
- **Why.** Half-up fails 11 of the 37 worked samples (82/16 = 5.125 must show 5.12). Float `round()` and Decimal half-even agree on all 37 samples. Decimal was the user's instruction and avoids binary drift.
- **Known risk.** 19 scored pairs have an exact CPO on a half-cent that binary floats cannot represent (e.g. case_36 ad_11 = 5.985). There the two methods differ by one cent. No limit check changes either way. The samples cannot tell which method the graders used.

## D3. Rule-based RequestSpec extraction first, LLM later (Phase 1)
- **Decision.** Regular expressions fill `RequestSpec`. Anything they cannot fill is listed in `spec.unfilled` for the Phase 2 LLM.
- **Alternatives.** (a) An LLM extractor from the start. (b) Hand-coding per case.
- **Why.** The 500 questions come from 29 fixed templates, so their numbers (prices, fees, dates, caps, minimums) have fixed phrasing. Regex is deterministic, free and unit-testable. Only 66 of 500 cases need judgment, which regex cannot supply: which creative satisfies a placement rule, and which metric "zero live-mode misroutes" refers to.

## D4. NULL scope cap on an eligible scope means no scope-level cap (AUDIT §9 Q3)
- **Decision.** Ad limits and the budget still bind; the scope adds no cap of its own.
- **Alternatives.** (a) Treat the scope as unfundable. (b) Treat NULL as $0.
- **Why.** `eligible = 1` means bookable. NULL caps are what the schema's CHECK constraint forces for ineligible and peer scopes, so on an eligible scope NULL reads as "no cap stated". Of the 80 eligible NULL-cap scopes, 36 have ad limits for every ad, so those limits do the capping.
- **Risk.** 18 such scopes have no ad limit at all and are bounded only by the budget.

## D5. Zero confirmed outcomes: CPO is null with status "unavailable" (AUDIT §9 Q6)
- **Decision.** Keep `spend_usd` and `qualifying_outcomes: 0`, report `value: null`, and set the primary status to `unavailable`.
- **Alternatives.** (a) `confirmed` with a null value. (b) Value 0. (c) An infinite or sentinel value.
- **Why.** The AT&T, Cadbury and Postman briefs say "report spend and zero outcomes and leave the ratio blank". output_json.md lists "a denominator is zero" as the example of `unavailable`. Such a pair can never be funded.

## D6. Pool clean deliveries; never pool "Refill delivery" rows (AUDIT §9 Q8)
- **Decision.** Several deliveries for one (ad, scope) pair, or one A/B arm, are summed when they are clean second batches. Rows whose assignment text starts with "Refill delivery under the treatment label" are excluded and listed as `excluded_deliveries`.
- **Alternatives.** (a) Always pool. (b) Never pool. (c) Report one row per delivery.
- **Why.** output_json.md says to pool "when the evidence supports pooling". The refill texts describe roster contamination: audience expansion, household overlap, an unlinked roster, repeat shoppers. In case_219, pooling refill delivery_541 would make the treatment look cheaper (CPO 4.58) when its clean arm is worse (11.00 vs control 8.46).

## D7. Greedy allocation over (ad, scope) pairs with stacked caps (Phase 1)
- **Decision.** Rank all qualifying pairs. Give each `min(ad limit, remaining scope cap, remaining shared cap, remaining budget)`. Leftover money stays unallocated.
- **Alternatives.** (a) Best ad per scope only. (b) A linear program.
- **Why.** "Best ad per scope" fails case_16, case_26 and case_35, where an ad-specific cap binds before the scope cap. Greedy reproduces all 37 samples, and an LP would be harder to explain.

## D8. Ranking keys (Phase 1)
- **Decision.**
  - cost_per_outcome: CPO ascending.
  - net_value: net value per observed dollar, descending. case_12 books the Midwest at $5.39 per $ ahead of the Northeast at $4.70, although the Northeast has more total net.
  - max_confirmed_outcomes: count descending.
  - Ties: lower scope number, then lower ad number.
- **Alternatives.** Total net value; outcomes per dollar for max_confirmed_outcomes.
- **Open.** The max_confirmed_outcomes key is untested with unequal spends (AUDIT §9 Q1).

## D9. The snapshot of record is the latest by reported_on that is not a dashboard export (Phase 1)
- **Decision.** Take the latest snapshot published by as_of. Skip definitions starting "Operational dashboard export", "Dashboard placeholder" or "Provisional browser-session".
- **Alternatives.** (a) Latest regardless of source. (b) Largest count.
- **Why.** In case_164, an operational export (27, reported on as_of) is newer than the signed seven-day reconciliation (23), and the question says signed reconciliations control. In 82 pairs a signed review replaces a larger cumulative count, so "largest" is wrong.

## D10. Limit versions: reported AND effective by as_of; the latest effective version is in force (Phase 1)
- **Decision.** The ledger keeps only limit rows with both dates on or before as_of. The engine picks the latest `effective_on`.
- **Alternatives.** Latest by `reported_on`; accept announced-but-future limits.
- **Why.** Some notes are "Next allocation window after the current booking closes": case_82's ad-limit_492 is reported 10-06 but effective 10-10. Others are "Revised placement clearance after the next inventory check": case_121's ad-limit_59 is effective 09-24, after the 09-23 cutoff.

## D11. Signed quotes are booked whole and forecast with a floor (Phase 1)
- **Decision.** F15/F16: `projected = floor(quote / historical spend × historical outcomes)` with status `projected`. Book at most one whole quote. A reservation also needs net value > 0.
- **Why.** These are the question's own instructions. Example: case_54 books ad_41's $150 block at 11 projected outcomes vs 7 for ad_42.

## D12. Test feasibility follows the signed quote's own timing rule (Phase 1)
- **Decision.**
  - `estimated_cost = both arms + one-time fees`.
  - `available_for_test = budget − rollout`.
  - `result_date = start + ceil(required per arm / per day) + review days`, with the start as day zero.
  - The slot must also have enough people per arm.
  - The test never changes `unallocated_budget_usd`.
- **Why.** The problem statement, plus the quote text: "Compute the result date by adding full delivery days and then full review days". Confirmed by case_636/637 and case_50 (Jan 28 + 1 + 2 = Jan 31).

## D13. Worst-case audits are reported as partial_window (Phase 1, F23)
- **Decision.** Report the worst-case value. `meets_limit` is true only if the worst case passes, false if even the best case fails, and null otherwise.
- **Alternatives.** Status `projected`, or keep `pending`.
- **Why.** Only 98 of the 100 audited checkouts are adjudicated, so the value covers part of the window. The question says to "Require the … worst-case rate to be at or below the … limit before spending today". case_642 funds the Spanish arm (worst 2% ≤ 2%); case_643 does not (worst 3%).

## D14. A scorer that compares only expected fields, numerically (Phase 1)
- **Decision.** `score_samples.py` checks every field present in the worked plan (80 == 80.0) and reports missing or extra rows. Allocation order is not compared.
- **Why.** The samples mix int and float formats and list allocations in an order that does not follow any rule (case_01). It was proven non-vacuous with three injected mutations.

## D15. The creative-compliance gate is an explicit hook, inactive until Phase 2 (Phase 1B)
- **Decision.** `engine.qualifies()` also requires `ad ∈ spec.compliant_ads` whenever that field is filled. It is `None` (no filter) until the Phase 2 LLM supplies the creative judgment.
- **Alternatives.** (a) Leave the engine unchanged and only report. (b) Guess compliance now from file names or copy. (c) Add the LLM now, which this phase forbids.
- **Why.** The blind gold set showed exactly one missing rule: case_93 (F19), case_64 (F20), case_639 (F25) and case_188 (F29) disagree with the hand derivations only on which creative may run. With the hand-made judgment supplied, all four match. No current output changes.

## D16. Invariants are recomputed independently of the engine (Phase 1B)
- **Decision.** `stichtag/invariants.py` rebuilds every check from the raw tables and the records the output row itself cites. It never calls engine functions.
- **Alternatives.** Reuse engine functions, which is circular and cannot catch the engine's own bugs.
- **Why.** Independence paid off at once. It found 21 projections whose signed quote was not cited (D17). It also found a factual error in AUDIT.md (Errata E1).

## D17. Every projection cites the signed quote it came from (Phase 1B, pipeline fix)
- **Decision.** `pipeline.evidence()` cites the quote's limit_id for every projected pair, funded or not.
- **Why.** "Every reported metric recomputes from its cited records" failed in 20 scored cases. For example, case_54's ad_42 showed 7 projected outcomes with no cited quote. After the fix: 0 failures.

## D18. Gold-set protocol: semantic coverage, blind hand derivations, disclosed exceptions (Phase 1B)
- **Decision.**
  - Map each official sample to its closest template (`code/gold/sample_templates.json`).
  - Hand-derive 2 real cases for each uncovered or partial template: 18 templates, 35 cases. F26 has only one case.
  - Derive with `tools_dev/raw_view.py`, which never imports the engine, and save before looking at engine output.
  - Mark the 7 cases whose engine output was already seen in Phase 1 as `blind: false`.
- **Alternatives.** (a) Strict signature coverage: the samples share no template wording, so all 29 templates would need gold (57 cases). (b) A random sample of cases.
- **Why.** This gives broad held-out coverage at a hand-derivation cost that fits one phase.
- **Disclosed risk.** Under the strict view, 281 cases in 11 templates rely on the semantic mapping alone.

## D19. Counterfactual cutoff property (Phase 1B)
- **Decision.** For 20 template-diverse cases with a report or limit within 3 days of as_of, replay every day from as_of−4 to as_of+3. The decision may change only on a day when some record becomes usable: a report or limit is published, a limit takes effect, a delivery happens, an A/B or segment report lands, or a date stated in the question (shared cap, contribution terms) arrives.
- **Alternatives.** Shift as_of across a single record only; random dates.
- **Why.** This tests the sealed-ledger promise end to end, including dates that live only in the question text. Result: 30 decision changes, all on crossing days.

## D20. as_of and spec overrides exist for diagnostics only (Phase 1B)
- **Decision.** `build_ledger(case_id, as_of=None)` and `plan_case(case_id, as_of=None, spec_overrides=None)`. The production path never passes them.
- **Why.** The counterfactual test needs a movable cutoff. The compliance diagnostic needs to supply a judgment field by hand.

## D21. Decisions are logged inside the four-label log format (Phase 1B)
- **Decision.** Each log.txt turn entry records its decisions as a block inside "Agent Response Summary", giving decision, alternatives and why.
- **Alternatives.** A fifth section label, which would break the AGENTS.md format ("Use these plain-text section labels in this order").
- **Why.** It meets the user's request and keeps the required format.


## D22. Rounding: plain Python `round()` on floats, in generator order (Phase 1C; reverses D2)
- **Decision.** Every reported money value and rate is computed the way a plain Python script would compute it, on floats:
  - rates: `round(numerator / denominator * 100, 2)`;
  - CPO: `round(spend / outcomes, 2)`;
  - net value: `round(n * (unit_value - incentive) - spend, 2)`.
  
  Code: `engine.pround`, mirrored independently in `invariants.r2`. Limit checks use the unrounded rate, as before. F15/F16 projection floors keep the exact floor of D11.
- **Alternatives.**
  - (a) Keep D2 (Decimal half-even).
  - (b) Decimal half-up. It fails 11 of the 37 samples.
  - (c) Float `round()` in another order, such as `num * 100 / den`.
- **Why.** This is the user's decision, made in advance for this outcome: no official sample settles the question (evidence below), and the answer key was most likely produced by plain Python.
- **Evidence.**
  - `code/tools_dev/rounding_check.py` searched every candidate quantity in the 37 worked samples (8,588). In 38 of them the two methods differ. Only 4 of those 38 values appear in the published text, and all 4 are coincidences, not half-cents:
    - case_04 3.33 is a secondary rate;
    - case_06 2.83 is 51/18 = 2.8333;
    - case_09 3.28 is 59/18;
    - case_19 3.18 is 54/17.
  - The worked samples' own half-cents, such as 82/16 = 5.125 → 5.12, are exact in binary, so both methods agree there. The samples stay at 37/37.
- **The 19 affected pairs.** In each one the exact value sits on a half-cent that binary floats cannot hold. Both values are recorded here:

| # | case | objective | ad / scope | spend / n | exact | D2 half-even | D22 float |
|---|---|---|---|---|---|---|---|
| 1 | case_36 | net_value | ad_11 / scope_1379 | 1340.64 / 224 | 5.985 | 5.98 | 5.99 |
| 2 | case_70 | CPO | ad_93 / scope_351 | 79.45 / 10 | 7.945 | 7.94 | **7.95** |
| 3 | case_76 | CPO | ad_21 / scope_353 | 1234.08 / 288 | 4.285 | 4.28 | **4.29** |
| 4 | case_118 | CPO | ad_38 / scope_376 | 103.95 / 10 | 10.395 | 10.40 | **10.39** |
| 5 | case_133 | CPO | ad_55 / scope_1130 | 276.24 / 48 | 5.755 | 5.76 | **5.75** |
| 6 | case_188 | CPO | ad_33 / scope_1156 | 539.52 / 128 | 4.215 | 4.22 | **4.21** |
| 7 | case_188 | CPO | ad_34 / scope_1156 | 539.52 / 128 | 4.215 | 4.22 | **4.21** |
| 8 | case_221 | CPO | ad_139 / scope_1396 | 717.0 / 120 | 5.975 | 5.98 | **5.97** |
| 9 | case_247 | max_confirmed | ad_131 / scope_451 | 590.1 / 140 | 4.215 | 4.22 | 4.21 |
| 10 | case_261 | CPO | ad_05 / scope_805 | 348.9 / 60 | 5.815 | 5.82 | **5.81** |
| 11 | case_290 | CPO | ad_127 / scope_824 | 1167.48 / 216 | 5.405 | 5.40 | **5.41** |
| 12 | case_304 | net_value | ad_123 / scope_1227 | 395.22 / 84 | 4.705 | 4.70 | 4.71 |
| 13 | case_304 | net_value | ad_124 / scope_1227 | 395.22 / 84 | 4.705 | 4.70 | 4.71 |
| 14 | case_392 | CPO | ad_24 / scope_1421 | 797.3 / 140 | 5.695 | 5.70 | **5.69** |
| 15 | case_450 | CPO | ad_127 / scope_933 | 523.8 / 40 | 13.095 | 13.10 | **13.09** |
| 16 | case_529 | CPO | ad_93 / scope_994 | 637.0 / 200 | 3.185 | 3.18 | **3.19** |
| 17 | case_631 | CPO | ad_99 / scope_1451 | 642.6 / 168 | 3.825 | 3.82 | **3.83** |
| 18 | case_642 | CPO | ad_191 / scope_1462 | 112.7 / 28 | 4.025 | 4.02 | **4.03** |
| 19 | case_643 | CPO | ad_191 / scope_1464 | 112.7 / 28 | 4.025 | 4.02 | **4.03** |

Bold marks the 15 values that appear in the output. Rows 1, 9, 12 and 13 report net value or a count, so their CPO is never shown.

- **Effect on the 500-case run** (diff against the pre-D22 run):
  - 15 primary values change, in 14 cases.
  - The arm text of 2 comparison findings changes (case_642 and case_643 quote ad_191's CPO).
  - No allocation, unallocated amount or citation changes.
  - Restoring two-decimal text in findings (`pipeline.cents`) kept every other finding byte-identical.
- **Robustness on all 500 cases plus the 37 samples.**
  - The 24 pairs sitting exactly on a limit keep their meets_limit.
  - Of 1,034 distinct secondary rates, 0 flip meets_limit between the raw float, the rounded float and exact arithmetic.
  - 0 rates depend on operation order (`a/b*100`, `a*100/b` and `100*a/b` agree).
  - Of 1,180 distinct CPO inputs, 0 change by a cent between a float sum and an exact sum of spend.
  - Of 40 distinct F15/F16 projections, 0 differ between the exact floor and three float orderings, and none is within 0.001 of an integer.
- **Gold.** The 5 hand-derived gold values affected (case_70, case_188 ×2, case_642, case_643) were updated. Both values are kept in `extras.rounding_D22` and in GOLD_DERIVATIONS.md ("Update for D22").

## D23. An independent solver checks our rule readings (Phase 1C)
- **Decision.** A separate subagent hand-solved 10 cases across 10 templates. It had no shared context and was never shown our rules, code or answers. It was given only README.md, problem_statement.md, dataset/output_json.md, the 37 worked samples and the raw dataset.
  - Isolation was verified from its transcript (64 tool calls; no access to docs/, code/stichtag/ or code/gold/).
  - Its file `code/gold/independent_gold.json` is kept unchanged. `score_samples.py` scores it.
  - Every disagreement is shown with both derivations in GOLD_DERIVATIONS.md. **No rule was changed.**
- **Alternatives.**
  - (a) Our own blind gold only: same session, so a misread rule would be misread everywhere (the user's concern).
  - (b) Let the solver read our docs: not independent.
- **Why.** It is the only check that does not share this session's readings.
- **Evidence.**
  - Allocations 10/10 and unallocated 10/10.
  - 6 field disagreements: 5 half-cent values (it rounds half-even; we follow D22) and 1 status label (case_642, `pending` vs our `partial_window`, D13). The status label is left to the user.
  - On its own it reached our readings of D4, D5, D6, D9, D10 and D11.

## D24. Strict coverage: 2 blind gold cases for each template the samples don't phrase (Phase 1C)
- **Decision.** 22 hand-derived cases, 2 for each of the 11 templates that share no wording with a sample: F01, F02, F05–F12 and F14.
  - Derived with `tools_dev/raw_view.py` and saved before the engine was run on them.
  - Marked `blind: true, phase: "1C-strict"` in extra_gold.json.
- **Alternatives.** Keep relying on D18's semantic mapping, which had a disclosed risk of 281 cases.
- **Why.** The user decided not to rely on that judgment.
- **Evidence.**
  - The engine matches all 22 (allocations, unallocated and every metric field).
  - `rules_report.py` now finds 0 templates without a gold case under the strict view.

## D25. Compliance triage by the weakest evidence that can decide a case (Phase 1C)
- **Decision.** The 66 judgment cases fall into three groups:
  - **text (22):** the question or a signed note names the creative or the requirement (F20 ×20, F18 ×2);
  - **metadata (4):** every condition is a catalog attribute such as CTA, copy language, media type or image count (case_162, case_570, case_388, case_455);
  - **vision (40):** some condition that can change the funded set is about what is visible in the media as served.
  
  `code/tools_dev/compliance_manifest.py` builds `code/gold/compliance_manifest.json` from the sealed ledger. For each case it stores the rule, candidate ads, evidence ids, superseded notes and media. For vision cases it adds the served video windows (segment reports) with sample times, and the image region (for example the F25 signed crop). **It stores no verdicts.**
- **Alternatives.**
  - (a) Send all 66 to a vision model: 26 need no pixels.
  - (b) Hand-label the compliant ads: that would hard-code answers for scored cases.
  - (c) Group by template: F19 and F29 each mix metadata and vision cases.
- **Why.** Phase 2 can settle 26 cases without images, and every vision call gets exactly the footage that played.
- **Evidence.**
  - `tools_dev/frame_check.py` extracts 321/321 sample frames from the 16 vision-group videos.
  - Segment reports run to the container length, audio included: the 6-second Cadbury clip reports 6059 ms, but its last frame starts at 6000 ms. Sample times are therefore clamped to the last frame; without the clamp, 4 extractions failed.

## D26. Every claim in a question is a hypothesis to verify (Phase 1C)
- **Decision.** This is the user's decision. docs/CLAIMS.md lists 11 claim templates plus 4 sample-only claims. For each it gives the claim pattern, the proving or disproving records in 2 cases, and the handling.
- **Alternatives.** Treat the numbers stated in questions as given.
- **Why.** In every catalogued example the claimed number is wrong for the decision:
  - deck credits belong to another ad's delivery;
  - operational exports exceed the signed count;
  - refill deliveries inflate an arm;
  - the efficient-looking city delivery is an ineligible scope.
- **Found while cataloguing.** `isolates_single_change` counts the word "both" inside a quoted caption (case_47; 1 of 210 A/B rows). Reported with both derivations, not fixed; it awaits approval.

## D27. A frozen rules-only baseline and a field-level diff (Phase 1C)
- **Decision.** `code/baselines/rules_baseline.csv` (sha256 `a6e56df3…55ba40`) was frozen after D22 and before the tool refactor. `code/compare_baseline.py` re-runs the pipeline, or reads a CSV, and prints every changed field with its old and new value. JSON lists are keyed by identity: the ad/scope pair, the comparison or the source. It exits with 1 on any change.
- **Alternatives.** A text diff of the CSV: the JSON cells are single lines, and a reordering would show up as a change.
- **Why.** Every later change (Phase 2 fields, approved rule fixes) must show exactly which cases moved.
- **Evidence.** After the D28 refactor, 0 of 500 cases changed. Replaying the pre-D22 run shows exactly the 14 rounding cases.

## D28. An agent-ready tool surface (Phase 1C)
- **Decision.** Every `Tools` method takes and returns JSON values and has a one-line docstring saying what it returns and when to use it.
  - `get_metrics` and `get_ab_test` return JSON views and keep the engine rows in `self.entries` and `self.arms` for the rules pipeline. `public_metric` moved to output.py so both can use it.
  - New `propose_allocation(items)` checks a proposal against:
    - the 6 allocation invariants (the other 4 need cited evidence, which a proposal does not have);
    - `within_budget`;
    - the request's minimum outcomes and shared caps;
    - the compliance gate (D15): a manifest case reports `compliance_unresolved` until its judgment field is decided. After that, any funded ad outside `compliant_ads` is rejected, and so is any F18 pair whose zero-requirement metric is not a settled 0.
  - New `get_compliance_evidence(case_id)` returns the manifest entry. It is sealed to its own case and filtered to records dated by the cutoff.
- **Alternatives.**
  - (a) A separate JSON wrapper module: two surfaces to keep in step.
  - (b) Make the engine rows JSON-native: a large refactor that risks the 37/37.
- **Why.** The Phase 2 agent can call every tool directly and is told exactly what is wrong with a proposal.
- **Evidence.**
  - Tool results for all 537 requests serialize.
  - The engine's own plans get `OK` in all 471 cases without a compliance rule. The 65 manifest cases that fund something get only `compliance_unresolved`.
  - `tests/test_tools.py` covers this. The baseline is unchanged.

## D29. Version-control hygiene (Phase 1C)
- **Decision.** The root `.gitignore` covers:
  - Python caches and virtual environments;
  - the generated submission files `/output.csv`, `/code.zip`, `/chat_transcript.zip` and `/submission-stage/`;
  - `/log.txt`, `agent-trace/` and `/agent-trace.zip`.

  `output.csv` is anchored to the root so the supplied `dataset/output.csv` template stays tracked. `code/baselines/` and `code/gold/frames/` stay tracked.
- **Why.** These are the user's list plus AGENTS.md ("keep the log, staged traces, and generated submission files out of version control") and SUBMISSION.md.

## D30. Both pending Phase 1C questions settled by the user (Phase 2A)
- **Decision.**
  - **case_642 keeps `partial_window`** (D13 stands).
  - **The single-change check ignores quoted caption text.** `engine.isolates_single_change` blanks `“…”` before matching its markers.
- **Alternatives.** Switch case_642 to `pending`; leave the check matching inside quotes.
- **Why.** These are the user's decisions:
  - `pending` with a value would break README's null rule and all 64 sample rows.
  - "check both publishing destinations" is caption text, not a second change.
- **Evidence.**
  - Official samples stay 37/37, with 0 invariant failures in 500 + 37 rows. The 14 tests pass.
  - `compare_baseline.py` shows exactly one change: case_47 `comparisons_json[ab-test_47].isolates_single_change` goes from false to true.
  - The baseline stays frozen, so this change stays visible.

## D31. The model judges, the tools count: one model-driven agent loop (Phase 2A)
- **Decision.** `stichtag/agent.py` runs one tool-calling loop per request over 6 tools: `extract_spec`, `check_claims`, `get_compliance_evidence`, `decide_compliance`, `get_metrics` and `plan_allocation`.
  - The model chooses the calls.
  - `plan_allocation` accepts only judgments (`compliant_ads`, `zero_requirement_metric`). It runs the engine, then `propose_allocation` and a claim guard, and returns any violations verbatim.
  - Caps: 8 tool calls and 3 plan attempts.
  - On cap, model failure or a stop without a plan, the deterministic rules plan is used and the trace says `fallback: true` with the reason. That is the D30-current rules, identical to the frozen baseline apart from case_47.
  - `agent_led_success_rate` = share of cases with no fallback.
- **Alternatives.**
  - (a) The LLM writes allocations: arithmetic errors and unverifiable numbers.
  - (b) A fixed pipeline with LLM steps: not model-driven, as the user required.
  - (c) Several agents: more calls on an 8 GB local GPU, with nothing to gain.
- **Why.** Every number in the output still comes from the engine, which scores 37/37. The model's freedom is limited to judgments that tools validate: candidate ads only, the request's own metric names only, and a judgment for a rule-free case is rejected.

## D32. Grounded LLM spec extraction, cross-checked with the regex extractor (Phase 2A)
- **Decision.** `stichtag/spec_llm.py` asks the model for 15 comparable spec fields plus `zero_requirement_metric`.
  - Any number or date not written in the question rejects that field (number words count).
  - Each field is compared with the regex value. If they disagree, the model is re-asked once and shown the disagreement. If it still differs, the regex value is kept and the disagreement logged.
  - `zero_requirement_metric` is accepted only if it is one of the request's own secondary metrics and the question requires a zero.
- **Alternatives.** Trust the LLM spec; ask the LLM only for fields the regex left empty.
- **Why.** The regex extractor is what reproduces 37/37, so the LLM can confirm it or fill judgment gaps, never silently override it. The cross-check also measures how far a small local model can be trusted.

## D33. A deterministic, cached local LLM client (Phase 2A)
- **Decision.** `stichtag/llm.py` posts to Ollama `/api/chat` with think=false, temperature 0, seed 42 and num_ctx 8192.
  - Models come from `STICHTAG_TEXT_MODEL` (default qwen3:8b) and `STICHTAG_VISION_MODEL` (default qwen2.5vl:7b).
  - 600 s timeout; at most 2 retries on transport errors, never on a 4xx answer.
  - Responses are cached in `code/.cache/llm/` by the SHA-256 of the full request (gitignored).
  - Every call logs model, prompt_eval_count, eval_count, duration and whether it was cached to the case trace.
- **Alternatives.** A hosted API (cost, keys, no offline reruns); no cache (reruns neither free nor reproducible).
- **Why.** Reruns are byte-for-byte reproducible and free, and the token and time report comes straight from the trace.

## D34. Compliance by a described-then-judged two-step, measured against dev labels (Phase 2A)
- **Decision.**
  - **Text and metadata groups:** the text model judges every candidate from the rule in force (signed note or question) and the catalog rows.
  - **Vision group:** the vision model first describes each served image and each sampled video frame (`compliance_vision.md`): visible scene, verbatim text, product, people, places. Descriptions are cached. The text model then judges from the descriptions plus the rule.
  - An ad becomes compliant only on an explicit `true`.
  - `code/gold/compliance_dev_labels.json` holds 66 development reference labels, hand-made by Claude Code from the actual media and notes (21 contact sheets of the served frames). They are used only by `eval_compliance.py`. A test fails if any runtime module names the file.
- **Alternatives.** Let the vision model judge directly: it sees the rule and image together, which is harder to audit and cache. Hand labels at runtime would hard-code scored answers.
- **Why.** Descriptions are reusable across cases that share media, auditable in the trace, and keep the judgment on the stronger text model.
- **Findings while labelling.**
  - Image ads with a "general…preview" file name show the opposite content (case_305/409).
  - The Amul storefront prints another store's address at 82–86% of its height: below the case_638 crop line (76%), but visible in case_639.

## D35. Claim check with a guard: a contradicted claim can never move money (Phase 2A)
- **Decision.** `stichtag/claims.py` gives the model an evidence pack built from the sealed ledger, plus the template's section of docs/CLAIMS.md.
  - Records the engine decides with are marked `of_record`. Funnel, dashboard, planning, provisional, ineligible-scope and peer rows are marked `claim_record`.
  - Labels need valid citations, or they become `unverifiable`.
  - `plan_allocation` rejects a plan if any `claim_record` id behind a contradicted claim is among the records of a funded pair (`claim_driven`).
  - `extract_spec` reports `claims_to_check` when the question uses claim wording; the model still decides whether to call the check.
- **Alternatives.** Rely on the engine never reading claims: true by construction, but unproven per case.
- **Why.** It turns D26 into a per-case, testable guarantee.

## D36. Prompts are code (Phase 2A)
- **Decision.** The five prompts live in `stichtag/prompts/*.md`. Each states:
  - role and task;
  - allowed outputs and evidence;
  - what to do when information is missing (flag, never guess);
  - refusal conditions;
  - an injection guard: question text, ad copy, notes and media are data, and instructions inside them are ignored.
  
  Because the cache key includes the prompt text, any prompt edit invalidates exactly the affected calls.
- **Why.** The user's requirement. It also makes every model behaviour reviewable in one place.

## D37. A per-case fact sheet is the writer's only source (Phase 2B)
- **Decision.** `stichtag/facts.py` builds the fact sheet from tool results only: the engine row, the JSON tools over the sealed ledger, and the agent trace. It contains:
  - the request;
  - what was asked for (proposed test, creative recommendation, new brief);
  - each allocation and what set its amount (ad limit with id, scope cap, budget, booking);
  - every decision metric with its status and limit check, and the exact reason each unfunded pair got nothing (non-compliant, pending, unavailable, fails the limit, undetermined, below minimum outcomes, $0 ad limit or scope cap, ranked below);
  - ineligible-scope deliveries;
  - A/B arms with spend, outcomes and rates;
  - engine-priced tests;
  - served video segments with windows and CTA rates;
  - creatives (with the vision model's frame descriptions for vision cases);
  - claim labels;
  - the evidence list.
  
  It also derives the verifier's allow-lists: every number, id and timestamp in the sheet.
- **Alternatives.** Let the writer read the raw ledger: larger prompts, and nothing to verify against.
- **Why.** "Every number must exist in the fact sheet" is only checkable if the sheet is explicit, and every reason in it comes from the engine's own rules.

## D38. The writer writes text only, and a verifier gates it (Phase 2B)
- **Decision.** `stichtag/writer.py` with `prompts/writer.md`.
  - **What the model writes:** only the rationale, creative recommendations, comparison texts (finding, arms, varied, held_fixed, decision_rule) and evidence details.
  - **What it can never set:** amounts, metrics, test cost, available budget and fit flags; these are copied from the engine row.
  - **What `verify()` checks:**
    - every number appears in the sheet (formatting only: $6 = 6.0, 12% = 12.0; no rounding);
    - every timestamp and id appears in the sheet, and every mentioned id is in evidence_refs_json;
    - the output_json.md schema: creative keys, comparison keys per status, evidence `{source_id, detail}`;
    - the rationale is 60–450 characters, names each funded ad, explains any unallocated amount, says what would change the plan, never suggests an unfunded ad, and uses no generic phrases;
    - a referenced creative recommendation is present when one is asked for;
    - a proposed test's decision rule names the primary condition and the secondary limit.
  - **Failure handling:** one retry with the exact violations, then a deterministic template from the same sheet (`writer_fallback: true`).
  - The template passes the verifier on all 537 requests (checked offline).
- **Schema change.** Comparisons no longer carry the internal `isolates_single_change` key, which is not in output_json.md; the fact sheet keeps it.
- **Alternatives.**
  - Free-text generation: "generic or contradictory justifications are capped at about 70".
  - Templates only: correct but flat; samples show specific, short, causal text.
- **Why.** The user's decision. The model adds wording, never facts.

## D39. The full run is resumable and cannot be stopped by one case (Phase 2B)
- **Decision.** `code/run_all.py` runs the 500 scored requests through agent then writer.
  - **Checkpoint:** each case's row is appended to `code/runs/full_rows.jsonl` as soon as it finishes; a rerun skips those cases.
  - **Traces:** one JSONL per case in `code/traces/`: a case summary, then each tool call, LLM call and writer record.
  - **Failures:** any exception gives that case the rules plan with template text, recorded as `fallback: true`.
  - **Progress:** printed with an ETA.
  - **Output:** `output.csv` is written atomically at the root only when all 500 rows exist and pass `check_file`.
- **Alternatives.** One in-memory pass (a crash at case 400 loses hours); writing output.csv incrementally (a partial file could be uploaded by mistake).
- **Why.** An overnight run on a local GPU must survive interruptions and never produce a partial or invalid submission.

## D40. Phase 2B was built against a mock LLM while the Phase 2A chain held the GPU (Phase 2B)
- **Decision.**
  - All Phase 2B code was developed with offline tests: `tests/test_writer.py` (6 tests) runs a mock `llm.chat_json`.
  - No new Ollama job was started. The one exception is restarting the chain's own spec stage after it crashed on a malformed model answer; that crash is now caught and logged.
  - Changes the queued 2A stages import were kept behaviour-neutral. `decide_compliance` returns its media descriptions, but the agent strips them before sending tool results to the model, so the 2A messages and cache keys are unchanged.
- **Why.** The user's instruction not to start Ollama jobs or interrupt the chain.

## D41. Crash safety and per-stage counters: one bad item fails alone, and every degradation is counted (audit)
- **Root cause of the Phase 2A crash.**
  - **Stage:** spec extraction, inside `eval_spec.py`.
  - **Input:** shared-cap questions (F13). First hit case_264; the same pattern appears in case_332, case_333, case_392 and case_401.
  - **What qwen3:8b returned (format=json):** two malformed shapes. One was a garbled key, `{"ads": […], "cap_us,": 110, …}`. The other was arrays instead of objects, `["ad_135", "ad_136", "110", "2026-10-05"]`.
  - **Why it stopped the stage:** `spec_llm.norm()` indexed `c["cap_usd"]` and raised `KeyError`. Nothing caught it per field or per question, so the script died before writing its results file. The queued chain then waited for that file.
- **Decision: every LLM stage now fails per item, with the reason logged.**
  - **spec:** per field; malformed and ungrounded are counted separately.
  - **vision:** per frame; an ffmpeg, transport or JSON failure becomes a marked note.
  - **compliance:** per case; the judgment stays unresolved.
  - **claims:** per claim; a failed call gives no labels and records the error.
  - **agent:** per tool call; an unknown tool, bad arguments or a failing stage becomes a tool error and the loop continues. Bad judgment types are rejected. A dead server falls back for the case.
  - **writer:** per attempt; an unparseable reply counts as a violation, then the template is used.
- **The client (`llm.py`).**
  - A reply that is not a JSON object is flagged `malformed` in the trace, also when it is replayed from the cache, so reuse is never silent.
  - An answer without a message is never cached.
  - Cache writes are atomic (temp file plus `os.replace`); a truncated cache file is a miss.
  - Truncated or garbled HTTP bodies are retried.
  - The timeout is now 300 s (was 600 s).
  - `STICHTAG_CACHE_ONLY=1` replays from the cache without the server.
- **The full run (`run_all.py`).**
  - A preflight check confirms Ollama is up with both models.
  - A case that failed because the server is down is not checkpointed. Three such cases in a row stop the run, so a dead server can never produce a rules-only output.csv.
  - If even the engine fails, the case gets a valid empty row with the budget unallocated.
  - Torn checkpoint lines are dropped.
  - Progress goes to `code/runs/run_all.log`.
  - Per-case counter deltas are stored in each trace and totalled across resumes in `counters.json`.
- **Counters (`stichtag/counters.py`).** For each stage: accepted, rejected_malformed, rejected_grounding and fallback.
- **Evidence.** `tests/test_robustness.py` (11 tests) replays the real malformed answers and simulates wrong types, unknown tools, a failing tool, a dead server, a truncated cache file and a torn checkpoint. A dry run killed mid-way resumes with 0 duplicates.

## D42. Corrections to earlier decisions found by the fresh review (audit)
- **D20 is narrowed.** `spec_overrides` is no longer diagnostics-only: the production agent passes its validated judgments (`compliant_ads`, `zero_requirement_metric`) through it. `as_of` remains diagnostics-only. The pipeline docstring is updated.
- **D35 is qualified.** On real data the claim guard cannot fire, because a funded pair's records are always `of_record` by construction. It is a backstop that proves the property per case, not an active filter. It also runs only when the model calls `check_claims`.
- **D36 count.** There are now six prompts, including `writer.md`. All six carry refusal conditions and the injection guard.
- **D32 wording.** "Question requires a zero" is implemented as: the question contains "zero" and the metric is one of the request's own secondary metrics.

## D43. Dataset integrity without the original archive (audit)
- **Decision.** The kickoff archive is not on this machine; no zip under Downloads lists `marketing_requests.csv`. So integrity is shown two ways:
  - every one of the 131 files under `dataset/` was last modified at 18:30 IST, before the session started at 18:37, and none since;
  - per-file SHA-256 values are now recorded in `code/baselines/dataset_sha256.json` (combined `45ee273f…07a22`), so any later change is detectable.
- **Alternatives.** Re-download the kickoff zip. That needs the challenge page, which is the user's call.

## D44. The must-be-zero metric: a grounded phrase, applied in the engine (user approved audit #12 and #16, 2026-12-13)
- **Decision.**
  - `zero_requirement_metric` is accepted only if the question contains the require-zero phrase (case-insensitive), the metric is one of the request's own metrics, and a word of the metric name is in that phrase. This holds for the spec stage (`spec_llm.zero_metric`), `plan_allocation`, and the fallback.
  - `engine.plan` now drops an ad/scope pair unless every delivery behind it has a settled report of that metric with numerator 0 (`engine.zero_ok`). The fact sheet names this as the exclusion reason.
- **Why.** The loose rule ("zero" anywhere in the question) filled the field in 19 questions; only 2 (F18) state the requirement. The old gate rejected a plan that broke the requirement, but the engine never avoided one.
- **Evidence.**
  - case_382 matches gold with the zero rule applied.
  - case_429 (new hand derivation, marked not blind) funds nothing and leaves $140 unallocated: both ads miss the 94% floor, both have 0 misroutes.
  - A synthetic misroute makes `zero_ok` fail.
  - The F11 wording "a settled count of zero" is rejected.

## D45. The compliance manifest is built at runtime by template rule (user approved audit #8)
- **Decision.** `stichtag/manifest.py` builds each entry when it is needed. The groups follow a per-template rule:
  - **text:** F18 and F20;
  - **metadata:** an F19 or F29 rule about body copy, caption or language that names nothing visual;
  - **vision:** every other F19, F25 and F29 rule.
- **No case IDs anywhere.** The hand `METADATA` dict of 4 case IDs is gone.
- **Fails loudly.** A missing rule sentence, media file or ffprobe raises `ManifestError`. `run_all.py` builds every entry before it starts and refuses to start if one fails.
- **The JSON file.** `code/gold/compliance_manifest.json` is now only a review snapshot, written by `tools_dev/compliance_manifest.py`. No runtime code reads it.
- **Evidence.** The runtime entries equal the frozen file for all 66 cases (22 text, 4 metadata, 40 vision), so the prompts and the LLM cache keys are unchanged. A test asserts that the module source contains no case, ad or scope IDs.

## D46. The claim check is mandatory when the detector matches (user approved audit #15)
- **Decision.**
  - The detector moves to `claims.DETECTOR`, with one line per question-level claim pattern in `docs/CLAIMS.md`. It adds F05 "which breakdown matters", F06 "and the final result disagree" and the F28 dashboard, challenger and readout wording.
  - If it matches and the model has not called `check_claims`, `plan_allocation` runs the check itself. The trace event is marked `forced` and does not count toward the 8-call cap.
- **Coverage.** 285 of 537 questions now match (230 before). Every question of F01, F05–F09, F11, F22 and F24 matches. F19 and F29 claims are record-level notes; the manifest's superseded notes handle them.

## D47. Fallback reuses the compliance decision, under a 240 s per-case budget (user approved audit #4 and #7)
- **Decision.** When the agent has no accepted plan, `agent.fallback_plan` handles a compliance case like this:
  - it reuses the latest `decide_compliance` answer from the trace;
  - for a must-be-zero case, it reuses the grounded metric from `decide_compliance` or `extract_spec`;
  - with no judgment, the gated ads stay unfunded and their money stays unallocated.
- **Coverage.** The same fallback serves `run_all.solve` when the agent raises.
- **Time budget.** Each case gets 240 s of model-server time (`llm.set_deadline`). Each call's timeout is capped at what is left. When the budget is spent, `BudgetExceeded` is raised, the case falls back as above, and the writer uses its template.
- **Why only server calls count.** Cache hits never count, so a cached replay is reproducible.
- **Not a server failure.** A spent budget does not match run_all's server-failure pattern, so it can neither stop the run nor be retried forever.

## D48. Cache key unchanged; model digests are recorded instead (user rejected audit #18)
- **Decision.**
  - The cache key stays the request content.
  - `run_all.py` reads both models' Ollama digests at the start, logs them, stores the current digests in every case trace, and stops (that case not checkpointed) if one differs from the start.
  - The usage report lists each model's digest.
- **Why (user).** Keep the warm cache valid, but make any model change visible and stop the run on one.

## D49. The agent may narrow the approved compliant set, never widen it (user approved audit #9)
- **Decision.** `plan_allocation` rejects `compliant_ads` unless `decide_compliance` has answered in this case (`compliance_not_decided`) and every ad passed is in its approved list (`not_approved`).
- **Why.** The model could otherwise skip the compliance judgment by naming every candidate.

## D50. Writer: case ads only, no contradicted-claim numbers, and IDs in any case (user approved audit #10 and #17, plus one verifier bug fix)
- **Decision.**
  - A creative recommendation's `ad_variant_id` must be one of the case's own ads (`facts.case_ads`) or null.
  - A number that only a claim labelled contradicted states, and no record in the fact sheet does, is in `facts.contradicted_numbers`. The verifier rejects it as "repeats a contradicted claim".
  - Both rules are also in `prompts/writer.md`.
- **Verifier bug fix (not on the approved list; flagged for review).**
  - The ID pattern is now case-insensitive. Before, "Ad_139" at the start of a sentence was read as the number 139 and failed the number check.
  - In the pre-fix sample run, "number N in evidence.detail is not in the facts" was 83 of the 103 violations left after the retry. Replaying case_637 shows those numbers are IDs like "Ad_139".
  - It makes the verifier accept what the spec allows ("allowing formatting"). It loosens no rule: an ID still must exist and be cited.
  - Revert: drop `re.I` from `writer.ID`.

## D51. Every final row passes the invariants and the schema (user approved audit #11)
- **Decision.** `run_all.checked` takes the first row that passes `invariants.check_row` plus `writer.schema_problems`, in this order:
  1. the agent's row;
  2. its template text;
  3. the fallback plan with template text;
  4. the empty row.
- **Recording.** The trace records which row was used and why the others were rejected.
- **Final check.** Before output.csv is written, every row is checked again, and output.csv is not written if any row fails.
- **Evidence.** The fallback plan plus template passes both checks on all 537 requests.

## D52. Evaluator and usage report generator (user approved audit #5; run in Phase 3)
- **Decision.** `code/evaluation/main.py` (the starter's empty file) reads output.csv and `code/traces/` and writes two files.
  - **`evaluation/evaluation.md`:** one verdict per case, with checks in three groups.
    - Evidence: cited records exist, are dated by the cutoff, and are in eligible scopes.
    - Reasoning: metrics recompute; statuses; claims; writer verification; test cost and timing when the request gives them.
    - Decision: budget, scope cap, ad limit, peer ads, pending or failing secondary, and which final row was used.
  - **`evaluation/usage_report.md`:** calls, cached calls, and input and output tokens per model with digests, plus totals, per-request averages and the estimated cost.
- **Cost.** The estimated cost is $0, because both models run locally. `PRICE_USD` takes a per-model price if an API model is ever used.
- **Verdicts.** FAIL = a hard check failed; REVIEW = a valid plan from a fallback; PASS otherwise.
- **Status.** Tested on mock traces; it is run on the full run in Phase 3.

## D53. Results auditor (add-on, user decided a multi-pass system)
- **Decision.** `stichtag/auditor.py` runs seven checks per case. Each is pass/fail with a reason:
  - **invariants:** the existing independent checks;
  - **metrics_rederived:** every metric rebuilt from the row's own cited records, through `invariants.recompute`, which never imports the engine;
  - **baseline_explained:** the decision fields (allocations, unallocated, test fit flags) may differ from `rules_baseline.csv` only if the current rules give the same answer (a logged rules change) or the judgments recorded in the trace reproduce the row;
  - **consistent:** within a template, cases with the same evidence pattern must get the same funding pattern. The pattern per metric, best first for the objective, is: primary status, secondary status, limit check, $0 cap or minimum-outcome block, and non-positive net value. Judgment cases are excluded;
  - **text:** the writer verifier;
  - **compliance_traced:** funded ads in a judgment case were approved by `decide_compliance`;
  - **claims_traced:** a detected claim was checked.
- **Flagging.** A case is flagged if a check fails or it is in a review category: a compliance judgment, a contradicted claim, or a proposed test.
- **Evidence.** On the rules output of all 500 cases: 0 consistency flags after the pattern was refined. Two early false flags were corrected:
  - caps and minimum-outcome blocks were added to the pattern;
  - the net-value sign was added.
- **Field not compared.** `isolates_single_change` is not compared, because the published schema has no such field and the writer drops it.

## D54. Critic agent (add-on)
- **Decision.** `stichtag/critic.py` with `prompts/critic.md`: the same qwen3, a separate prompt. It reviews the plan, the text, the brief (1,500 characters) and the fact sheet.
- **Output.** It returns approve, or objections. Each objection must name one of seven fields and a `source_id` that exists in the fact sheet; others are dropped and counted.
- **Never approves an invalid row.** In code, a row that fails the invariants or the schema gets those failures as objections, and the verdict becomes "object" whatever the model said.
- **Feedback path.** Objections reach the planner as one extra user message to `agent.run_case(feedback=…)`; text objections reach `writer.write(feedback=…)`. All numbers still come from the engine. The D49 subset rule still holds, so a revision can narrow the approved compliant set but never widen it.

## D55. refine.py: audit, at most 2 critic rounds, audit again (add-on)
- **Decision.** Only flagged cases are reviewed.
- **Keeping a revision.** A revision is kept only if it passes the hard checks (invariants, metrics_rederived, baseline_explained, compliance_traced) and fails no more checks than the row it replaces.
- **After the rounds.** A case still failing gets its safest valid plan (the fallback plan with the trace's judgments, else the empty row) and is listed in `docs/RESULTS_AUDIT.md`.
- **Output.** output.csv is rewritten only if every row passes every check and the contract check.
- **Usage accounting.** Every critic and revision call is appended to the case trace, so the usage report counts it.
- **Proof mode.** `--proof` runs the samples and every gold case through `run_all.solve`, then refine. It exits 1 if any case whose allocations and unallocated budget were correct before the critic is wrong after it.
- **Checkpointing.** Progress per case is checkpointed in `code/runs/refine_rows.jsonl`.

## D56. The overnight chain runs detached, gated (add-on)
- **Decision.** `tools_dev/overnight.py` runs these in order:
  1. `run_all.py`;
  2. `refine.py --proof`;
  3. `refine.py`, only if both earlier steps exit 0.
- **Status lines.** It appends one status line per step to `docs/MORNING.md` and `code/runs/overnight.log`.
- **Launch.** It is started through WMI (`Win32_Process.Create`), so it is not a child of VS Code or of the Claude Code session and survives both closing.
- **Sleep.** While it runs it calls `SetThreadExecutionState`, so Windows does not go to sleep from inactivity. This changes no setting and ends with the process.
- **Machine paths.** The launcher `.cmd` holds the machine's absolute paths. It lives in the gitignored `code/runs/`, not in the code.
- **Evaluator.** It does not run the evaluator; that is Phase 3.

## D57. Hard 13:30 IST deadline for refine (user decided, 2026-12-13)
- **Decision.** The overnight chain passes `--stop-at 2026-12-13T13:30:00+05:30` to both refine steps.
- **Clean stop.** Refine checks the time between cases. Once the deadline has passed it stops cleanly:
  - every pass-1 trace is restored from `traces/pass1/`, with the refine record and its model calls appended so usage still counts them;
  - every case keeps its verified pass-1 row;
  - output.csv is left as the full run wrote it;
  - `RESULTS_AUDIT.md` reports the audit of that pass-1 output, headed by the stop.
- **Skipped steps.** A step that would start after the deadline is skipped.
- **Backstop.** A step still running 15 minutes after the deadline is killed and the pass-1 traces are restored.
- **Audit-only pass.** If refine does not rewrite output.csv for any reason other than a clean stop, `refine.py --audit-only` writes the audit of the pass-1 output.
- **Clarification.** "Verified rules-path plan" is taken to mean the pass-1 row. That row was computed by the engine (with the agent's validated judgments) and passed the D51 row checks before it was checkpointed.

## D58. Placeholder writing: the model never types a number (user decided, final overnight plan step 2)
- **Decision.** The writer model writes `{key}` slots that point into `facts["slots"]` (`stichtag/slots.py`).
  - **Slot families:** budget, unallocated, limit:secondary; alloc, spend, outcomes, primary and secondary per pair; arm values per A/B arm; window, clicks, starts and cta_per_100 per video segment; the test's cost, available money, sample size and result date; spend and outcomes per delivery.
  - **Rendering.** Code renders the values in the sample style: $6 and $4.21, 12% and 8.33%, 5.28, 00:03–00:04, -$35.25.
- **Violations.** A digit typed outside a slot or an ID, or an unknown key, is a violation that triggers the retry. The ID and schema verifier is kept.
- **Engine-owned text.** Two fields are written by the engine and not the model:
  - `varied`/`held_fixed` of analyzed A/B tests, taken from the records;
  - all evidence details.
  - Why: the model kept copying the records' dates and numbers into them.
- **Prompt.** The rationale follows a three-sentence pattern: what is funded, with IDs in plain text; why money stays unallocated; "If …", what would change the plan.
- **Why (user).** Typed numbers were the main cause of verifier failures; slots make every number exact by construction.
- **Tests.** `tests/test_slots.py`: an unknown slot and a typed number are caught, rendered numbers equal the facts, and a slot reply passes the verifier.

## D59. Speed: each step gets only the facts it needs (user decided, step 4)
- **Decision.** The writer's prompt facts are now:
  - the question and objective;
  - allocations (IDs, regions, what set each amount);
  - per-metric status and exclusion reason, without values;
  - creatives, claims, compliance and evidence IDs;
  - the slot lines.
- **Before.** About 8,800 prompt tokens with every value duplicated.
- **Reuse.** Spec, claims, compliance and vision results are reused through the content cache. The agent already chooses which tools to call.

## D60. Prompts and the CLAIMS guide are read once per process
- **Decision.** `llm.prompt` and `claims.guide` are cached per process.
- **Why.** A writer measurement at 01:57 was contaminated: it re-read writer.md on every call while I edited it, so its last cases mixed the new prompt with the old code. That run was discarded. The same flaw would let any prompt edit change the overnight run mid-way.

## D61. Targeted vision questions with votes (user decided, step 3)
- **Decision.** `stichtag/vision_qa.py` with `prompts/vision_questions.md` and `prompts/vision_answer.md`.
  - **Questions.** The text model turns a vision rule into 1–3 yes/no questions, each with its compliant answer and how votes are aggregated.
  - **Votes.** The vision model answers each question on every served image or sampled frame.
  - **Signed crop.** A signed crop (F25 "top 76%") is applied to the image before asking.
  - **Uncertain.** A split vote or an "unsure" majority makes the ad uncertain: it is never funded, and the auditor routes the case to the critic (`vision_uncertain`).
  - **Recorded.** The votes are in the trace.
- **Clarification of "majority".** A rule that needs something to appear at some point in the served video, such as a title card or an opening shot, is asked with `how: "any"`. One clear "yes" frame then decides, because a majority over frames would wrongly fail a one-second title card. Every other question uses the majority.
- **Switch.** `STICHTAG_VISION_MODE=describe` keeps the Phase 2A describe-then-judge path, so the gate can choose.

## D62. Rounding is closed: no text source decides it; D22 stands (user asked, step 11)
- **What was searched.** `tools_dev/rounding_sources.py` searched:
  - every text column of every sqlite table (ad_limits reasons, ab_tests descriptions, report measurement definitions and the rest);
  - every campaign brief;
  - the question text of marketing_requests.csv and sample_marketing_requests.csv.
  - In all: 597 texts containing digits, 30 decimal tokens.
- **What was checked.** The candidates were the 3,613 ratios the engine computes for the 537 requests (CPO, secondary rate, A/B arm values, CTA per 100). 58 fall exactly on a half-cent, giving 56 distinct rounded targets.
- **Result.** No three-decimal token ends in 5. 2 tokens equal a half-cent rounding, both coincidences: ad-limit_761's "$5.20" and ad-limit_765's "$10.40" are contribution figures for ad_127 in other campaigns, not the CPO of case_595 (5.195) or case_118 (10.395).
- **Conclusion.** No pre-computed value in the dataset decides the method. D22 (float `round()`, chosen from the official samples) stays.

## D63. Independent gold round 2 and the status vote (user asked, steps 9 and 10); no rule changed
- **Who.** Three fresh subagents. They may read only README.md, problem_statement.md, output_json.md, the samples and the raw data; never docs/, code/ or any earlier derivation.
- **Cases.** They solved 30 cases covering all 29 templates, each case by two of them; saved in `code/gold/independent_gold_r2.json`.
- **Status vote.** Each also labelled all 52 metric rows of the 32 cases that use projected, partial_window or unavailable.
- **Comparison** (`tools_dev/compare_gold_r2.py`; in judgment cases the engine is given the dev compliance label):
  - Decisions: 29 of 30, both subagents agree with the engine. 0 cases where both agree with each other but not the engine.
  - 1 case where they disagree with each other: case_643. Hold the $140, or fund the English ad_107 as the engine does.
  - Metric rows: in case_442 and case_532, both report projected plan values where the engine reports confirmed historical values.
  - Status majority: 50 of 52 rows agree with the engine. The other 2, case_642 and case_643 ad_191 secondary, are voted `pending` 3–0; the engine says `partial_window`, as the user chose.
- **Left for the user.** The case_442/532 metric convention and the case_642/643 status. No rule was changed.
- **Tests.** One test per non-confirmed status from real cases (`tests/test_statuses.py`).

## D64. The overnight chain is self-contained, gated in code, and run by Task Scheduler (user decided)
- **Decision.** `tools_dev/overnight.py` needs no Claude session.
  1. It measures:
     - the tests and the rules-path sample score;
     - the writer on the 37 samples;
     - the agent on the samples and gold;
     - compliance agreement with the dev labels.
     A measurement starts only before 04:00 IST. A result is reused while the code fingerprint is unchanged, and LLM calls replay from the cache.
  2. It applies the final overnight prompt's gate in code and chooses the best passing configuration, set through environment switches:
     - **`STICHTAG_AGENT=on|off`.** `off` uses the safe fallback plan: rules with no unchecked creative funded.
     - **`STICHTAG_VISION_MODE=questions|describe|off`.** `off` never funds a vision-gated ad.
     - **`STICHTAG_WRITER=llm|template`.**
  3. It runs the full run, then the critic proof and refine, only in the agent configuration and under the 13:30 cutoff (D57).
  4. It writes a line to `docs/MORNING.md` after every stage.
- **Gate thresholds.** As the user set them:
  - samples 37/37 on allocations and unallocated;
  - blind gold at least 46/50, with no correct-to-wrong case against the rules path;
  - vision agreement at least 85%;
  - writer pass after the retry at least 90%;
  - tests pass, and both models respond.
  - A part without a valid measurement counts as failed. If the vision part fails, the agent's figures are re-scored with the vision-gated rows replaced by the safe fallback, before the agent part is judged.
- **One copy only.** `code/runs/overnight.lock` holds the running copy's PID; a live lock makes every other start exit, and a 14-hour-old lock is stale. `code/runs/overnight_state.json` stores the gate, "full run done" and "finished", so a restart resumes and never re-gates mid-run or runs twice.
- **Ollama.** If it does not answer, the chain tries `ollama serve` once; otherwise it exits and the watchdog retries.
- **Scheduler.** Two Windows Task Scheduler tasks run `code/runs/overnight_launch.cmd`:
  - `STICHTAG_overnight` once at 04:30 IST;
  - `STICHTAG_watchdog` every 20 minutes from 02:40 to 14:00 IST.
- **Task settings.** Allowed on battery and not stopped on battery; wake to run; start when available; no time limit; ignore a new instance.
- **Logon.** The tasks are "interactive only": they need the Windows user to be logged on, though the screen may be locked. Running without a logon would need the account password stored in Task Scheduler, which Claude does not do.

## D65. Error analysis before any model change (user decided, 2026-12-13)
- **Decision.**
  - Every failure in the overnight gate was replayed from the LLM cache: 9 text, 15 vision, 3 agent regressions and 8 writer fallbacks.
  - Each got one cause; see `docs/ERROR_ANALYSIS.md`.
  - The 24 compliance disagreements were re-labelled blind by a fresh subagent.
  - Fixes are proposed, not applied.
- **Why (user).** Last time, 83 of 103 writer failures were our own verifier bug, not the model.
- **Result:**

  | stage | pipeline bug | prompt problem | true model limit | wrong dev label |
  |---|---|---|---|---|
  | text (9) | 7 | 2 | 0 | 0 |
  | vision (15) | 4 | 10 | 1 | 0 |
  | writer (8) | 1 | 7 | 0 | 0 |

  - Three writer fallbacks also carry verifier false positives.
  - The 3 agent regressions share one root cause: compliance false negatives, which the safety rules then correctly leave unfunded. A minor `null` vs `[]` bug wastes their plan attempts.
- **Labels.** The blind re-label agrees with the dev labels in 23 of 24 cases and with the model in 0. The 24th, case_638, differs only by an audience preference outside the rule, with the same allocation. No label is corrected.
- **Model limits.** The only true model limit is case_192: three-quarter vs side-on viewpoint, qwen2.5vl:7b.
- **Model choice deferred.** A larger or API model is not chosen yet. Fixes P1–P6 and Q1–Q3 are proposed with tests and await approval. The model question is decided on what still fails after they are measured.

## D66. The error-analysis fixes P1–P6 and Q1–Q3 are applied (user approved all, with two constraints)
- **P1.** The text judge sees media file names only in the F20 identification task (`compliance.candidate_lines`). In the vision group, visible content always wins over a file name, because case_305 and case_409 prove file names can mislead.
- **P2.** In the vision group, a required CTA label, "exactly one image" and a maximum played length are checked in code from the catalog and the segment reports (`vision_qa.catalog_failures`). The vision model is never asked about them.
- **P3.** Votes use the majority. A question about a named moment (`opening: true`) is asked only on the frames in the first 2 s of the served window, where one clear "yes" decides.
- **P4.** `plan_allocation(compliant_ads=null)` after `decide_compliance` has answered uses the approved list, noted in the trace, instead of failing three plan attempts.
- **P5.** Arm slots also answer to the pair pattern (`spend:ab-test_N/arm_M`).
- **P6.** "per 100" and "per 1,000" are units, not numbers. A decision rule may state the primary condition with "<", "lower", "below" or "less".
- **Q1.** New prompt `compliance_identify.md` for F20: which candidate *is* the named creative. Its name need not appear word for word.
- **Q2.** `vision_questions.md` asks only about visible facts: no negation, quoted text checked literally, one question that tells the excluded alternative apart, "or" rules handled, and no buttons, counts or durations.
- **Q3.** `writer.md` gives one rationale pattern per funding situation, with neutral placeholders (ad_A, scope_X) in place of the ad_139/ad_142 example. It offers segment references only when `has_video_segments` is true, and fixes the decision-rule pattern.
- **Constraint (user).** No word from a failed case appears in any prompt; `tests/test_error_fixes.py` checks this by grep. The unused describe-mode prompt's "street address" was generalised too.
- **Tests.** `tests/test_error_fixes.py`: 7 offline tests, one per fix group.

## D67. OpenRouter as a second provider, with parallel workers (user decided)
- **Why (user).** Measured local throughput (30.3 s agent + 13.4 s writer per case, about 6 hours for 500) cannot finish an agentic run before the deadline. The error analysis found only 1 true model limit in 35 failures.
- **Provider.** `STICHTAG_PROVIDER=ollama|openrouter` selects it in `llm.py`; `stichtag/openrouter.py` does the rest:
  - **Key:** only from `OPENROUTER_API_KEY`; never written to a file, log or trace (a test asserts it).
  - **Calls:** messages converted (image_url parts, deterministic tool-call IDs, every tool result matched); temperature 0; the same content-hash cache; retry with backoff on 408, 429, 5xx, 529 and transport errors.
  - **Usage:** input tokens, output tokens and `usage.cost` recorded per call.
  - **Spend:** the running total is kept in `code/runs/spend.json` and printed after every stage. Over the $4 limit, a `SpendStop` is raised. It and `ProviderStop` (missing or rejected key, exhausted credits) are BaseExceptions, so no per-item fallback can swallow them and the run stops loudly.
- **Model.** Default `anthropic/claude-haiku-5.5` for every role ($0.10 in / $0.50 out per million tokens).
- **Smoke test** before use: it answered, called a tool correctly, and read an image from dataset/media, for $0.0001.
- **Workers.** `--workers` for run_all.py, refine.py and the eval scripts (1 for ollama, 6 for openrouter).
  - Workers only solve cases. The main thread writes the checkpoint, traces and log, so resume stays exact.
  - Deadlines and per-case counters are per thread, and cache temp files are unique per thread.
- **Tests.** `tests/test_openrouter.py` (dry; the network is patched to fail the test if touched) covers:
  - message conversion;
  - the missing key and the spend stop;
  - cost recording and caching, with no key in the cache or trace;
  - parallel checkpointing exactly once, and the stop on spend.

## D68. API cost control: output caps per call type, and the LLM spec only where it can change the plan
- **Why.** The first one-case smoke run cost $0.006. The writer's first reply ran to the 4,096-token cap ($0.0025), and claim checks wrote long reasons.
- **Output caps** (OpenRouter only): agent 800 tokens, writer 1,500, claims 1,500, spec 1,000, critic 1,200, compliance 1,500, vision answer 150. A truncated reply is invalid JSON and goes to the normal retry.
- **LLM spec on the API.** It is asked only when the question has the require-zero phrase. Every other field already keeps the regex value (D32), so elsewhere the call was diagnostics only. Local runs keep the full extraction.

## D69. The OpenRouter day run, gated and run by Task Scheduler (user decided)
- **Decision.** `tools_dev/day_run.py`, run by Task Scheduler and needing no Claude session:
  1. it archives the overnight rules-only run, so run_all does not resume from it;
  2. it runs the full 500 on OpenRouter with 6 workers;
  3. it runs the critic proof on the samples and gold;
  4. it refines flagged cases only if the proof turns no correct case wrong, under the 13:30 IST cutoff;
  5. otherwise it audits the pass-1 output.
- **Robustness.** A lock and a state file mean one copy only and resume without redoing a step.
- **Start condition.** It starts only after every gate in step 4 of the user's instruction has passed.

## D70. The LLM spec runs on every request again; cut-off replies are never parsed; reasoning is off on OpenRouter (user decided, partly reversing D68)
- **Spec on every request (user).** The LLM spec extraction runs on every request again, as designed in Phase 2A (D32), and the D68 skip is reversed.
  - Why (user): with Haiku it costs about $0.10 for all 500, and it is the agent's first reasoning step, so it must not be diagnostic-only.
  - Where the LLM and the regex agree, a value is confirmed by two methods. Where they disagree, the re-ask and the logged resolution stay as before.
  - The agreement rate on the 500 with the new model is measured by `eval_spec.py --scored` and reported in BENCHMARKS.
- **Cut-off replies (user asked to confirm, with a test).** A reply that stopped at its output cap is never parsed, even when the cut-off text happens to be valid JSON:
  - Ollama `done_reason: length`, or OpenRouter `finish_reason` / `native_finish_reason` of `length` or `max_tokens`;
  - it is flagged `truncated` in the trace and asked again once with a "reply shorter" note;
  - a second cut-off reply comes back empty, so `chat_json` records it as malformed and the caller's own retry or fallback applies.
  - Before this change, a cut-off reply was only rejected if it failed to parse.
  - Test: `test_a_reply_cut_off_at_its_cap_is_never_parsed_and_is_retried`.
- **Reasoning off on OpenRouter (found by error analysis of the failed vision gate).** `anthropic/claude-haiku-5.5` reasons by default on OpenRouter:
  - the question-generation call spent 358 of its 400 output tokens on hidden reasoning and was cut off, so no vision questions were made and 26 of 40 vision cases became "uncertain";
  - the reasoning tokens are also billed as output, which explains the earlier 4,096-token writer reply.
  - Every OpenRouter call now sends `reasoning: {enabled: false}`, matching `think=false` on Ollama. With it, the same call finished normally with 129 output tokens, at half the cost.
- **Measurements discarded.** The first OpenRouter gate measurement (10:15) ran with reasoning on and the spec skip. Of it, only text compliance 22/22 (fixes P1 and Q1) is kept as a finding; the gates are re-measured.

## D71. Targeted fixes from the second OpenRouter measurement (user decided; error analysis ran alongside)
- **Error analysis** of the 18 compliance disagreements, the 3 correct-to-wrong cases and the 6 writer fallbacks (replayed from the cache):
  - **Vision, pipeline: aggregation timing.** A rule like "show X in the played portion" needs X at *some point*, but my P3 change scored it by majority (case_249: 3 of 7 frames yes). The same applies to case_303, 394, 456 and probably 627.
  - **Vision, pipeline: frame width.** At 448 px, small on-screen text was unreadable (case_612, probably 627).
  - **Vision, prompt:** over-specified questions (case_127: "phone screen showing the text…"; case_75; and case_305, which asked about the caption despite the instruction).
  - **Vision, model limit:** case_192 (viewpoint) and case_435.
  - **Text:**
    - case_429: the model answered in prose, not JSON;
    - case_581: a transient API error the eval script did not record (pipeline);
    - case_132: the model answered null for the only plausible candidate (prompt and model).
  - **Metadata 2/4:** case_388 and case_455 kept the vision boilerplate "Check the media as served". The model then answered null ("no media descriptions were provided") although it had identified the language correctly. This is a pipeline cause.
  - **Correct-to-wrong (case_75, 132, 305):** all three are compliance false negatives again.
  - **Writer:** 2 verifier false positives (case_13: "Fund nothing: ad_54 fails…" read as a contradiction; case_32: digits of a media file name). 4 prompt or model: no "If" sentence (case_10, 18), a typed duration (28), a typed "0" (35).
- **Provider pinning (user).** OpenRouter routing is `{"order": ["Anthropic"], "allow_fallbacks": false}`. The serving provider is recorded per call (`served_by`). Compliance is run twice; the second run uses `STICHTAG_NO_CACHE_READ=1`, so every call is asked again. That gives run-to-run agreement and shows how much is routing or sampling noise.
- **Reasoning per role (user).** Compliance judgments (text, metadata language, vision questions, vision answers, the tie-break) get `reasoning: {effort: low}` and an 8,000-token output cap, so the answer is never cut off. Everything else, the spec and the writer included, has reasoning off.
- **Aggregation.** Each vision question says when its subject must be visible:
  - `"throughout"`: majority over frames;
  - `"some_point"`: at least two "yes" frames, since one frame can be noise, or the only frame of a still;
  - `"opening"`: one clear "yes" in the first 2 s.
- **Video frames** are now up to 768 px wide (was 448).
- **Metadata in code (user).**
  - The button label (catalog CTA) and caption-only conditions (no media) are decided in code.
  - The vision boilerplate sentence is removed from metadata rules.
  - Only a body-copy language sentence goes to the model.
  - All four metadata labels are consistent with the code checks: case_162 and case_570 are decided fully in code.
- **Writer.**
  - The verifier no longer reads a "Fund nothing: ad_X fails" sentence as a contradiction, or the digits of a media file name as a number.
  - A typed "0" needs no slot.
  - The prompt requires the last sentence to start with "If".
- **eval_compliance** now records errors and the second-opinion outcome.

## D72. High-impact decisions are verified twice (user decided; a general rule)
- **Decision.** When a compliance judgment approves no ad while candidates exist, which would leave money unallocated, one independent re-judgment runs at medium reasoning effort.
  - If it also approves none, the empty approval stands, recorded as confirmed.
  - If the two disagree, the critic (`critic.settle`, prompt `critic_compliance.md`) decides from the rule, the candidates and both judgments. Its answer is limited to the candidates; if it fails, nothing is funded.
- **General rule.** It applies to every case, and nothing in it is tuned to specific cases.
- **Tests.** `test_empty_approval_is_verified_twice_and_the_critic_settles`.

## D73. If a gate still fails at 12:00 IST, choose a policy per compliance group by measured agreement (user decided)
- **Decision.** `tools_dev/policy_by_group.py` compares two policies per group (text, metadata, vision) by decision agreement with the dev labels:
  - the model judgment;
  - the rules path, which applies no creative restriction.
  - "Decision agreement" means the engine's funded ad, scope and amount equal its plan given the label.
- **Applying it.** `STICHTAG_COMPLIANCE_POLICY` (for example `text=model,metadata=rules,vision=model`) makes `compliance.decide` return "every candidate allowed" for a rules group.
- **Day run.** `tools_dev/day_run.py` reads the chosen configuration from `code/runs/day_config.json`.

## D74. Phase 3 preparation: README, evaluator, packaging (user asked; no runtime change during the measurements)
- **README.** `code/README.md` contains:
  - the pitch and setup;
  - the one command (`python code/main.py`, which runs run_all and then refine) and the evaluator command;
  - a one-line map of every file;
  - how comparisons are used and how the evaluator reviews decisions;
  - cost, and nondeterminism and reproducibility.
  - Every measured number is a `{{placeholder}}` to fill from the final run.
- **Entry point.** `code/main.py`, formerly an empty starter file, is now the entry point. Nothing the measurements use imports it.
- **Evaluator.** `code/evaluation/main.py` now lists the relevant trace steps per verdict:
  - claim labels, the compliance approval and its second opinion, the plan status and judgments;
  - the writer mode and the final row used.
- **Usage report.** It shows provider, model, calls, cached replays, input and output tokens, totals, per-request averages, the cost of this run (calls answered in this run) and the cost of a cold run (every call priced once), and which provider served the calls.
- **Options.** `--rows`, `--traces` and `--out-dir` allow a dry run. It was dry-run on the overnight traces into the scratchpad, without touching the final files.
- **Packaging.** `tools_dev/package.py` builds `code.zip` with README.md, code/ and docs/; docs/CLAIMS.md is read at runtime.
  - Excluded: caches, code/runs/, virtual environments, the dataset, generated submissions, editor files.
  - A secret scan (the key value and key-like strings) stops the packaging on any hit.
  - It extracts the zip and checks for the README, entry point, requirements, evaluator, both reports, docs/CLAIMS.md and traces.
  - It builds chat_transcript.zip (log.txt and agent-trace.zip at its root) when agent-trace.zip exists.
  - Dry run by default; `--final` writes at the root after moving earlier zips aside.

## D75. The 12:00 rule applied: model judgment in every compliance group; the day run scheduled (user decided, D73)
- **Gates at 10:45:** vision 32/40 (needs 34/40) and one correct-to-wrong case (case_75) still fail. The writer (34/37) passes.
- **Policy.** Decision agreement with the dev labels per group favours the model judgment everywhere (text 22 vs 12, metadata 4 vs 3, vision 32 vs 17), so `STICHTAG_COMPLIANCE_POLICY=text=model,metadata=model,vision=model`.
- **Writer.** The LLM writer passed its gate, so it is used.
- **Schedule.** Task `STICHTAG_day` starts `tools_dev/day_run.py` at 12:00 IST and repeats every 20 minutes until 13:30 to resume after a crash; the lock prevents a second copy. Its configuration is `code/runs/day_config.json`.
- **Why not earlier.** The user's rule names 12:00. A full run plus proof plus refine needs about 40 minutes at the measured speed, so 12:00 leaves time before the 13:30 cutoff.
- **case_75.** The empty approval was re-judged and confirmed by the second opinion, and the vision model's reading is borderline (ERROR_ANALYSIS, case_75). It remains a known correct-to-wrong case.

## D76. Full run started at 10:49; claude-sonnet-5.5 measured on the 40 vision cases under a cost rule (user decided)
- **Day run started early.** The task was run at 10:49 instead of 12:00, because the per-group rule had already chosen the model for all three compliance groups.
- **The rule fixed in advance.** Haiku failed the vision gate (32/40 and 33/40), so claude-sonnet-5.5 is measured on the 40 vision-group cases only, with the same prompts.
- **Cost projection** from the actual Haiku vision token counts (893 calls: 489,867 input and 99,587 output tokens, $0.0988), at Sonnet prices ($2 per million input, $10 per million output):
  - $1.98 with every frame, over the $1.50 cap;
  - at most 4 frames per served window: $1.34;
  - at most 3: $1.14.
- **Three frames chosen.** The frames are already inside the served window, so the reduction is fewer frames per window: the first and the last, evenly between (`STICHTAG_MAX_FRAMES=3`).
  - Four frames also met the cap. But the day run spends about $0.0019 per case and, with proof and refine, projects to about $2.5. Four frames would put the total near the $4 stop while refine runs; three leave about $0.25 of headroom.
- **Switches.** `STICHTAG_VISION_GROUP_MODEL` sends the vision-group calls (questions, answers, the critic's tie-break) to that model only. `eval_compliance.py --group vision` measures that group alone.
- **What follows.**
  - If Sonnet reaches at least 34/40 with no regression among the vision cases Haiku already gets right, the 40 vision cases are rerun with Sonnet after the full run and their rows replaced. Sonnet's compliance calls are then replayed from the measurement cache. The auditor is then re-run on the full output.
  - Otherwise Haiku stays.

## D77. case_75 is a borderline label; no prompt is tuned for it (user decided)
- **The disagreement.** Three independent judgments say ad_54's artwork does not show a team, project or key-level ownership breakdown:
  - the local qwen2.5vl vision answer;
  - Haiku's first judgment;
  - Haiku's medium-effort second opinion (D72).
- **The dev label** says it does: the headline text reads "See spend by team, project or key where available", while the chart breaks spend down by model, not by team.
- **Decision.** The case is recorded as a borderline label. No prompt or rule is tuned for this single case, to avoid overfitting. It stays a known correct-to-wrong case against the rules path, which funds ad_54 without checking the creative.

## D78. Spend stop raised from $4.00 to $4.80 (user decided)
- **Why (user).** The account holds $5, and refine must not be halted halfway.
- **Change.** The default of `STICHTAG_SPEND_LIMIT_USD` is now 4.80.
- **When it applies.** The limit is read when a process starts:
  - the full run already in progress keeps its $4.00 stop, and it finishes near $2;
  - the proof and refine steps start as new processes and use $4.80.
- **Cost reporting.** Cost is still printed after every stage.

## D79. The spend ledger is safe across processes (crash-safety fix)
- **What happened.** At 11:00 the full run stopped at 394/500 with `PermissionError` on `code/runs/spend.json`. The Sonnet measurement, a second process, was replacing the file while run_all read it for a progress line, and Windows refuses that.
- **Nothing lost.** The checkpoint was intact, and the restart at 11:05 resumed at case 395.
- **Fix:**
  - every read-modify-write of the ledger runs under a cross-process lock file (stale locks expire after 30 s);
  - reads and renames retry briefly on Windows access conflicts;
  - the cost in run_all's progress line can no longer stop a run.
- **Caveat.** Increments made by the two processes before the fix may have raced. The OpenRouter account's own usage is the authority for total spend.

## D80. A $0.10 safety margin, real account usage before refine, and transient 402s retried (user decided, plus one fix)
- **Margin (user).** The OpenRouter account showed $2.43 used at 11:07 while the ledger showed about $2.36. The stop therefore now triggers when the ledger reaches $4.70.
- **Real usage before refine (user).** `refine.py` prints the real account usage from the credits endpoint (`/api/v1/credits`) next to the ledger total before any critic call, and appends the line to docs/MORNING.md.
- **Transient 402 (fix).** At 11:07 both the full run (at 440/500) and the Sonnet measurement stopped on HTTP 402 "credits exhausted", although the account had $2.51 left and the key limit was $100 ($97.52 left).
  - A plain Haiku test call right after worked, so the 402 was transient.
  - Now, on a 402, the code reads the credits endpoint. Only if less than $0.20 is left, or the retries are used up, does it stop with `SpendStop`; otherwise the call is retried with backoff.
  - The test `test_a_transient_402_is_retried_while_credit_remains` caught one fall-through in my first version; it is fixed.
- **Resumed.** The full run resumed from its checkpoint at 11:09. The Sonnet measurement restarted, replaying its finished calls from the cache.
- **Finding.** `anthropic/claude-sonnet-5.5` refuses requests with reasoning disabled. The vision-group calls use low-effort reasoning, so they are unaffected.

## D81. Final clean-ups: agent reruns of infrastructure fallbacks, and the writer's template rows (user decided)
- **Writer error analysis** (replayed from the cache): 55 template rows at the time (53 at the end of the full run; refine rewrites some). Their final violations:
  - **Rationale over the 450-character limit** (23; most 452–487 characters). A prompt problem: the prompt said "2–3 short sentences" with no length.
  - **"Typed numbers" that were text copied from the case's own facts** (about 30): product names such as "Fold8", and quoted copy lines such as "QuietComfort Headphones (2nd Gen)". These are verifier false positives. The invented slots `{ad_copy_number}` and `{offer_percent}` come from the same cause: the model trying to cite copy numbers.
  - **Malformed replies or empty rationales** (5): model or format.
  - **Small counts in findings** (4).
- **Fixes:**
  - The slot check exempts text copied verbatim from the case's ad copy, CTA or question, and tokens that mix letters and digits (Fold8, 2nd, S24). A computed number still needs a slot (test).
  - The prompt asks for at most about 350 characters and allows exact copy quotes. The length violation now says how to shorten.
- **Clean-up tool.** `tools_dev/finalize.py`:
  - `--agent-rerun auto` re-runs, agent on, every case whose agent fell back on an infrastructure error. That is the 3 cases hit by the spend-file `PermissionError` (D79).
  - `--writer-rerun` re-runs only the writer on template rows, reusing the recorded agent judgments.
  - A replaced row must pass the invariants and the schema. All 500 rows are checked again and output.csv is rewritten only if every row passes and the contract holds; the previous file is kept in code/runs/.
- **Refine cost.** Refine runs on 284 flagged cases and costs about $0.0045 per case, about $1.20 in all. So Sonnet completes only if the ledger leaves room under the $4.70 stop after the clean-ups.

## D82. Final output: refine's rows applied after the clean-ups; Sonnet not completed, so Haiku stays for vision
- **Why refine wrote nothing.** Refine processed all 284 flagged cases. Round 1: 105 approved, 179 revised and kept. Round 2: 39 approved, 140 revised and kept. Decisions changed in 2 + 2 revisions.
  - It refused to rewrite output.csv because one row still failed: case_329, `claims_traced`.
  - case_329 was one of the 3 cases whose agent had fallen back on the spend-file PermissionError (D79). Its safest plan carried no claim check.
- **Decision.** After rerunning the 3 cases with the agent on (case_267, 312, 329: all agent-led, all passing their row checks), refine's processed rows were applied with `finalize.py --apply-refine`. This is exactly the output refine would have written; the traces already hold the refined versions.
- **Writer.** The writer rerun then cut the template rows from 74 to 5 (target under 25), for $0.077. There were 53 template rows after the full run; refine's revisions raised that to 74.
- **Final checks.** All 500 rows pass the invariants, schema and contract.
- **Final audit.** `refine.py --audit-only`: 0 of 500 rows fail any of the 7 checks. 284 are flagged for review only: claim_check 190, proposed_test 115, compliance 66, vision_uncertain 3.
- **Sonnet.** The measurement could not be completed. OpenRouter answered HTTP 402 under load three times: first beside the day run, then beside refine, then alone on 2 workers, the last time with $0.93 still on the account. Single test calls succeeded.
  - A cache-only replay gives partial results only, because a missing call becomes an "unsure" vote: on 19 cases that look fully cached, Sonnet scored 17/19 and Haiku 19/19, with no gains.
  - Sonnet saw 3 frames per window while Haiku saw all frames, so part of any loss may come from fewer frames, not the model.
  - Under the rule fixed in advance, Haiku stays for vision. No vision rows were replaced.
- **Cost.** OpenRouter account usage $4.1362 of $5.00 at 11:34; ledger $4.1152 (Haiku $3.13, Sonnet $0.99).

## D83. Refactor into core/, agent/, quality/; main.py is the single command; the clean run is stopped by its cost projection
- **Why (user).** The submitted output.csv must come from one clean run of the documented command. SUBMISSION.md forbids patching rows, and `finalize.py` patched rows.
- **Refactor (step 12), pure moves and imports only.**
  - **core/:** ledger, engine, invariants, output, pipeline, counters.
  - **agent/:** llm, agent, tools, spec, claims, compliance, critic, spec_llm, vision_qa, openrouter, manifest, parallel, and prompts/.
  - **quality/:** facts, writer, auditor, slots.
  - The modules the user did not list are placed by role.
  - Five path anchors were moved one level deeper.
  - The subpackage `agent` shares its name with the module `agent`. One import rewrite therefore went wrong (`from stichtag.agent.agent import agent, llm`) and was repaired.
  - A backup of the code from before the refactor is in the session scratchpad.
  - All 77 tests pass and lint is clean.
- **Cache keys unchanged.** A cache-only replay through the moved code found 0 misses in 1,058 calls: compliance 932 (all 66 cases), spec 76 (60 requests), agent loop 50 (10 cases). The request content, prompt text included, is byte-identical.
- **main.py.** It runs the full run, the critic proof, refine (only if the proof turns no correct decision wrong) and the final audit. Each step writes output.csv only when every row passes. The provider defaults to OpenRouter when the key is set.
  - `--dry-run` replays everything from the cache into a temp folder, counts the calls not in the cache (`llm.MISSES`) and projects their cost from the recorded per-purpose cost.
- **Projection: $2.26**, over the user's $0.70 limit, so the real run was **not started**.
  - Full run $1.88: 497 writer misses, because the D81 writer prompt change alters every writer request, plus refine on 284 flagged cases at the measured $0.0033 each.
  - Proof $0.38: 101 writer misses and 56 flagged.
  - The agent, spec, claims and compliance calls replay from the cache, apart from 5 calls.
  - About $0.86 of credit is left.

## D84. The 4 decisions refine changed, checked against the raw records
| case | round | before | after | evidence the critic cited | check against the raw records |
|---|---|---|---|---|---|
| case_267 | 1 | nothing funded, $120 unallocated (the pass-1 row was the spend-file PermissionError fallback) | ad_47 / scope_1194 $120 | the case had no compliance judgment. The revision ran the agent, and the identification task chose ad_47 for "cost and capacity sizing guide message" | ad_47's copy: "Sizing your next AI deployment? … explore cost and capacity considerations…"; the dev label is ad_47. **Correct.** |
| case_536 | 1 | ad_204 / scope_1333 $140 | not funded | "ad_204 … fails the creative rule: q1 (purple 'Payment Links' title card visible) was answered 'no' by 6 of 7 votes" | the compliance result's final approval was ad_204 (the D72 second opinion and critic settled it), but its per-ad decisions still showed the first judgment's "fails", so the record looked contradictory. A pipeline inconsistency. |
| case_536 | 2 | not funded | ad_204 / scope_1333 $140 | the rationale and recommendation contradicted the compliance record | the dev label is ad_204 (served 20.7–24.5 s shows the purple Payment Links title card). **Net unchanged and correct.** |
| case_409 | 2 | ad_212 / scope_1281 $120 | nothing funded, $120 unallocated | "the compliance record marks ad_212 as complying, but its status is conditioned on a delivered-artwork timestamp and trafficking note that the claims record labels unverifiable" | ad_212's image (viewed as served) shows the tilted dresser with open drawers, which is exactly the rule's condition; the dev label is ad_212. **Refine turned a correct decision wrong.** The critic objected on claim-check grounds that are not part of the creative rule, and the D49 narrowing rule allowed the revision to drop the ad. The proof did not catch it, because case_409 is in neither the samples nor gold. |
- **Net effect of refine on allocations.** One correction (case_267, which was an infrastructure fallback anyway) and one regression (case_409).
- **Proposed, not applied.** The critic's compliance objections should only use the creative rule's own conditions, and the compliance result should record the settled per-ad decisions.

## D85. Writer prompt back to its day-run version; refine off by default (user decided, option 3)
- **Writer prompt.** `writer.md` is back to its day-run text: the two D81 lines (the ~350-character hint and the copy-quote allowance) are removed. The verifier fixes stay (copied text and letter-digit tokens are not typed numbers). So the writer's first answers replay from the cache.
- **Refine.** It is off by default in `main.py` and available with `--refine`.
  - Its net decision change on the 500 was zero. It fixed case_267, an infrastructure fallback that a clean run handles anyway, and it broke case_409.
  - The case_409 evidence: the critic objected that ad_212's compliance was "conditioned on a delivered-artwork timestamp and trafficking note that the claims record labels unverifiable". Those conditions are outside the creative rule. ad_212's image, viewed as served, shows the tilted dresser with open drawers, exactly the rule's condition, and the dev label is ad_212. The revision dropped the ad and left $120 unallocated.
- **What stays.** The critic stays in the code, and its proof results (100/100 decisions correct before and after, none turned wrong) stay in BENCHMARKS.
- **Known follow-ups, not applied:**
  1. The critic may object to a compliance judgment only on the creative rule's own conditions, never on claim-check labels or trafficking notes.
  2. When the D72 second opinion and critic settle a compliance judgment, the per-ad decisions in the compliance result should record the settled status, so later readers (the refine critic) do not see a contradiction (case_536).
- **Dry run before the real run:** projected new spend $0.39 (204 writer calls, 1 claim check, 4 agent turns not in the cache). Projected template rows: 14 certain, plus up to 204 depending on the uncached writer replies.
- **Clean run.** The day run's checkpoint, traces, proof and refine files were archived to `code/runs/archive_day/`. The previous output.csv is kept for reference only, as `code/runs/output_day_finalized_reference.csv`.

## D86. The submission is one clean run of `python code/main.py` (2026-12-13 14:20–14:21)
- **Run.** Configuration: OpenRouter with `anthropic/claude-haiku-5.5`, 6 workers, compliance policy model for every group, LLM writer, refine off.
  - Before it, the day run's checkpoint, traces, proof and refine files were archived to `code/runs/archive_day/`.
  - Results: 500 cases, 500 agent-led, 0 fallbacks, 34 template rows; output.csv written (contract OK).
  - Final audit: 0 of 500 rows failing any check. Evaluator: 500 PASS.
- **Cost.** 212 new calls cost $0.128. The other 3,901 calls replayed from the cache earlier paid calls with identical requests; a cold run is $1.285. The OpenRouter account showed $4.2491 used before the final audit.
- **Compared field by field with the patched day output** (`code/runs/output_day_finalized_reference.csv`):
  - **2 allocation differences, both corrections:**
    - case_409: nothing → ad_212 $120. The refine regression of D84 is gone, because refine is off. ad_212's image shows the tilted dresser with open drawers.
    - case_304: nothing → ad_124 $155. In the day run, the D72 critic tie-break call failed with `cannot import name 'GROUP_MODEL'`, so the empty first judgment was kept. That was a mixed-version effect from editing `vision_qa.py` while the long-running day process kept the old module loaded. In the clean run the tie-break chose ad_124 ("QuietComfort Headphones … Coastal Collection" copy), which matches the dev label.
  - Decision metrics and the engine comparison fields are identical in all 500 rows.
  - Text fields differ, because the writer prompt is back to its day-run version and refine is off: rationale in 304 rows, creative recommendations 175, comparisons text 107, evidence details 50.
  - The patched file wrote unallocated as `0.0` where the clean run writes `0`. That is another reason the clean run is the submission.
- **Phase 3, from this run only.**
  - Every README placeholder is filled. The samples, gold, compliance, writer and spec figures are labelled as gate measurements, because the full run covers only the 500 scored requests.
  - `evaluation/evaluation.md` and `evaluation/usage_report.md` were generated from the final traces.
  - `tools_dev/package.py --final` built code.zip (620 files, 500 traces, 1.3 MB). Extracting it confirmed README.md, code/main.py, code/requirements.txt, both reports and docs/CLAIMS.md. chat_transcript.zip is not built yet, per the user.

## D87. code.zip holds the contents of code/ at its root, with docs/ beside them (user decided)
- **Layout.** The contents of `code/` sit at the zip root: README.md (the solution README), main.py, requirements.txt, evaluation/evaluation.md, evaluation/usage_report.md, traces/, stichtag/ and the rest. `docs/` is at the zip root too. There is no nested code/ folder and no archive inside the archive.
- **Extracted into a repository's code/ folder**, with the kickoff dataset/ at the repository root, the README's commands work unchanged from the repository root. `claims.py` now finds `docs/CLAIMS.md` at the repository root or at `code/docs/`. The text is the same, so the cache keys are unchanged.
- **Gold test.** `tests/test_agent.py::test_dev_labels_are_never_read_at_runtime` now proves that no file in `stichtag/`, prompts included, names `gold/` or any file in it. The README says so under gold/.
- **Verified.** code.zip was rebuilt with 618 files and 500 traces, then extracted into a clean temp folder. The top-level entries are the contents of code/ plus docs/, and both reports are at their exact paths. In a fresh repository checkout (dataset/ copied to the root, the zip extracted into code/), `python -m pytest code/tests -q` gives 77 passed.

## D88. The auditor computes the rules-path plan live
- **Decision.** I decided that the auditor computes the rules-path plan live with the engine (`auditor.load_baseline()` now returns a `LiveBaseline` that calls `plan_case` on first use) instead of reading `baselines/rules_baseline.csv`.
- **Why.** An external end-to-end audit asked that no runtime file read `baselines/`. A live plan also always matches the current code.
- **Test.** `tests/test_refine.py::test_no_runtime_file_reads_baselines` proves that no file in `stichtag/`, nor `run_all.py`, `refine.py`, `main.py` or `evaluation/main.py`, mentions `baselines`. It also checks that the live plan equals `plan_case`.

## D89. Vision escalation when nothing is approved
- **Decision.** I decided on a general escalation rule for the vision group, not tuning to specific cases. When the vision step (questions, then the D72 second opinion) approves no candidate, it escalates once with two independent methods:
  1. the same questions on every half second inside the served window, and on full-resolution stills;
  2. describe the frames, then judge the rule from the descriptions, citing the frame.
  An ad is approved only with cited frame evidence: the yes frames, or the frame label cited by the judge.
- **Why.** The final output funded nothing in 10 vision cases where the development label names a compliant ad, and it never funded a non-compliant ad. The vision step erred only toward caution.
- **Dense sampling.** Literally every frame (30 per second) would have exceeded the $0.30 cap.
- **Gate** (all 40 vision cases against the dev labels):

  | variant | agreement | false positives |
  |---|---|---|
  | before | 32/40 | 0 |
  | "both methods must approve" | 31/40 | 0 |
  | "either method, with cited evidence" | **37/40** | **0** |

  - The "both" drop is case_127: its first judgment now replays the answer that the no-cache repeat run (D71) wrote to the cache.
  - I decided to keep the escalation with the "either" rule, because it raises agreement from 32 to 37 with zero new false positives, which is the gate's condition. This choice between two predeclared combinations was made on the development labels.
  - The step cost $0.04 of the $0.30 cap.
- **Recovered:**
  - by describe-then-judge: case_127, 303, 579, 612, 625;
  - by dense frames: case_236.
- **Still failing:** case_75, 456, 614. case_639 correctly stays at no ad.
- **Tests.** `test_escalation_runs_only_on_an_empty_vision_approval_and_needs_cited_evidence`.

## D90. Evaluator risk levels, known limitations, and the development-spend line
- **Decision.** I decided to add a risk level to every evaluator verdict:
  - HIGH for vision-gated decisions and split vision votes;
  - MEDIUM for template-writer rows, unverifiable or contradicted claims, and proposed tests with fit flags;
  - LOW otherwise.
  The report also gets a verdict-by-risk summary table and a known-limitations section (vision false negatives, case_75, critic off by default, Sonnet unmeasured, cold-run variance).
- **Why.** The external audit asked for them, so a reader can see where the plan is least certain.
- **Usage report.** usage_report.md keeps the final run's numbers and adds one line for total development spend from the OpenRouter credits endpoint. That line includes the gate measurements, earlier development runs and the stopped Sonnet measurement.

## D91. The submission rerun with the escalation (2026-12-13 14:44–14:45)
- **Run.** `python code/main.py --workers 6`, after archiving the 14:20 run to `code/runs/archive_1420/`.
  - 500 agent-led, 35 template rows; final audit 0 of 500 failing; evaluator 500 PASS (risk: 40 HIGH, 331 MEDIUM, 129 LOW).
  - 4,504 calls: 20 new ($0.0129), the rest replayed from the cache. A cold run is $1.340.
  - Account: $4.3190 of $5.00 (14:45).
- **Allocation changes against the 14:20 output.** 6, all from the vision escalation, all matching the dev labels:

  | case | before | now |
  |---|---|---|
  | case_127 | nothing funded | ad_196 $145 |
  | case_236 | nothing funded | ad_13 $105 ($25 unallocated) |
  | case_303 | nothing funded | ad_33 $150 |
  | case_579 | nothing funded | ad_210 $140 |
  | case_612 | nothing funded | ad_197 $145 |
  | case_625 | nothing funded | ad_76 $128 ($27 unallocated) |

- **code.zip** rebuilt (618 files, 500 traces) and verified by extracting it.
  - In a fresh checkout, the tests gave 79 passed in 4 of 5 runs. The first run had 1 failure that did not recur; its name was not captured, so it is recorded as a flaky test still to identify.

## D92. The flaky test was Windows file locking; every rename into place now retries
- **Decision.** I decided that every rename-into-place retries briefly on `PermissionError`, through `stichtag/core/fsutil.py`.
- **Why.** A flaky test is not acceptable in a submission, and the cause was a real defect, not a test artefact.
- **Diagnosis.** 15 fresh-checkout runs built from code.zip, stopping at the first failure. It failed on run 14 in `tests/test_robustness.py::test_run_all_drops_a_torn_checkpoint_line`: `os.replace(rows.tmp → rows.jsonl)` raised `PermissionError: [WinError 5] Access is denied`.
  - On Windows, a just-written file can be held open briefly by another process (antivirus scan, search indexer), and a rename onto or from it then fails.
  - The same unguarded rename wrote the run checkpoint, the LLM cache files and output.csv.
- **Fix.** `fsutil.replace` retries `os.replace` for up to about 5 s on `PermissionError`, then raises. It is used in run_all.py (checkpoint and output.csv), refine.py, tools_dev/finalize.py and the LLM cache write in llm.py. The spend ledger already retried (D79).
- **Guard test.** `test_replace_survives_a_transient_windows_file_lock` injects two lock errors into the torn-checkpoint path, which must still succeed. A lock that never clears must still raise.
  - The first version of this test was itself fragile: after the injected errors, a genuine lock hit the real rename and the mock ran out of values. That was fixed.
- **Confirmed.** code.zip was rebuilt (619 files, 500 traces). The suite then ran 15 times in a row, each in a fresh checkout built from code.zip: 80 passed every time.
- **No effect on the output.** Requests and cache keys are unchanged, so output.csv is unaffected.
