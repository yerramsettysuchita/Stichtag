# STICHTAG benchmarks

## Phase 1C: rules only (2026-12-12)

Rules-only pipeline (no LLM), closing Phase 1 (Phase 1C, 2026-12-12). Every row was produced in this turn by the command shown, run from the repository root with Python 3 and `-X utf8`.

| benchmark | result | command |
|---|---|---|
| Official sample score | **37/37** cases fully correct | `python code/score_samples.py` |
| Gold score, blind cases only | **46/50** cases fully correct. The 4 misses are the creative-compliance cases case_93, case_64, case_639 and case_188; each matches once the hand judgment `compliant_ads` is supplied | `python code/score_samples.py` |
| Independent gold score (separate subagent, never saw our rules) | **5/10** cases fully correct. Allocations 10/10 and unallocated 10/10. The 6 field misses are 5 half-cent values (D22 rounding) and 1 status label (case_642, `partial_window` vs `pending`); see GOLD_DERIVATIONS.md | `python code/score_samples.py` |
| Per-field accuracy, official | allocations 37/37 · unallocated 37/37 · metric values 1072/1072 · statuses 540/540 · meets_limit 270/270 · other metric fields 1628/1628 | `python code/score_samples.py` |
| Per-field accuracy, blind gold | allocations 46/50 · unallocated 48/50 · metric values 424/424 · statuses 212/212 · meets_limit 106/106 | `python code/score_samples.py` |
| Per-field accuracy, independent gold | allocations 10/10 · unallocated 10/10 · metric values 91/96 · statuses 47/48 · meets_limit 24/24 · other metric fields 144/144 | `python code/score_samples.py` |
| Invariant failures | **0** in 500 scored rows; **0** in 37 sample rows. Informational: the published sample_output.csv has 1 (case_01, uncited outcome-report_08, AUDIT Errata E1) | `python code/check_invariants.py --official` |
| Counterfactual cutoff property | **passed**: 20 cases, 30 decision changes, 0 on a day with no record crossing the cutoff | `python -m pytest code/tests/test_cutoff.py -q -s` |
| Compliance group counts | **66** cases: text 22 · metadata 4 · vision 40. ffmpeg extracted all **321/321** sample frames from the **16** vision-group videos; 3 test frames are kept in `code/gold/frames/` | `python code/tools_dev/compliance_manifest.py`, then `python code/tools_dev/frame_check.py` |
| Full 500-case runtime | **2.2 s** wall time for one cold process. All 500 ran, 0 crashed, 0 unsealed ledgers, contract check OK | `python code/rules_report.py --out <tmp.csv>` |
| Frozen baseline | `code/baselines/rules_baseline.csv` (500 rows), sha256 **`a6e56df3d1e4da9285d2bfd21b1797639244779cc51b06e786717a878855ba40`**. A rerun today matches it byte for byte (0 of 500 cases changed) | `sha256sum code/baselines/rules_baseline.csv`; `python code/compare_baseline.py` |
| Test suite | **14 passed**: 10 traps, the counterfactual test and 3 tool-surface tests | `python -m pytest code/tests -q` |

## Phase 2 setup

Setup: local Ollama on an RTX 4060 (8 GB). qwen3:8b (text, think off, temperature 0, seed 42, num_ctx 8192) and qwen2.5vl:7b (vision). All calls are cached by content, so a rerun replays the same answers.

Scores count a case as correct only if every field of the expected answer matches: allocations, unallocated budget and every decision-metric field. Gold labels are hand-derived (`code/gold/`). The compliance labels are development reference labels made by Claude from the actual media; they are never read at runtime.

## Phase 2A: agent loop (measured 2026-12-12 21:30 → 2026-12-13 00:51, before the audit fixes D44–D52)

### Allocation scores
| set | deterministic rules | agent |
|---|---|---|
| official samples (37) | 37/37 | **37/37** |
| hand-derived gold (57 then) | 53/57 | **55/57** |
| blind gold only (50) | 46/50 | **48/50** |
| independent gold (10): allocations | 10/10 | 10/10 |
| independent gold (10): fully correct | 5/10 | 5/10 |

- **Agent gold misses.**
  - **case_93:** the vision judge rejected the correct ad, the agent fell back, and the old fallback funded the wrong ad. Since D47 a fallback without a judgment funds nothing.
  - **case_639:** the vision judge approved two ads that show another store's address.
- **Independent-gold misses.** All five are metric-only: four D22 rounding cases and the case_642 status label you chose to keep.

### Baseline diff
`compare_baseline.py --subset` compares the agent with the frozen rules baseline; 3 of 63 scored cases changed:

| case | change | why |
|---|---|---|
| case_47 | `isolates_single_change` false → true | D30 quote-aware fix (approved) |
| case_64 | ad_131 → ad_132, $120 | creative judgment; matches the dev label and gold |
| case_188 | ad_33 $150 → ad_34 $118, $32 unallocated | creative judgment; matches gold |

### Compliance agreement with the dev labels (66 cases)
| group | agreement |
|---|---|
| text (F18, F20) | 13/22 |
| metadata | 4/4 |
| vision | 28/40 |

Typical misses:
- **Text:** qwen3 reads the named creative too literally and rejects every ad. In case_572 it rejected ad_131, whose copy walks a first campaign from draft to published.
- **Vision:** in case_639 it misses the other store's address; in case_93 it rejects the dark device hero.

Vision descriptions: 369 frames and images described, 0 malformed.

### Spec extraction (all 537 questions)
- **Field agreement with the regex extractor:** 7389/8055 = 91.7% on the first answer; 7913/8055 = **98.2%** after one re-ask.
- **Questions agreeing on every field:** 418/537 = 77.8%.
- **Rejected fields:** 6 as malformed, 103 by grounding.
- **Kept the regex value:** 33.

### Claim check (agent run, 100 cases)
- 38 claim checks ran.
- Labels: 37 supported, 17 contradicted, 50 unverifiable.
- 10 cases have at least one contradicted claim record. None of those records backs a funded pair.

### Agent statistics (100 cases: 37 samples and 63 gold)
- **agent_led_success_rate:** 98/100 = **98.0%**.
- **Fallback reasons:** 2. In both cases, 3 plan attempts were rejected as `compliance_unresolved`, because the vision judgment returned no compliant ad: case_93 (dark device hero) and case_638 (Panchvati crop).
- **Per case:**
  - tool calls: 2.7 on average;
  - plan attempts: 1.07;
  - LLM calls: 5.3;
  - model seconds: 31.5;
  - tokens: 6,487 in and 763 out.
- **Tool use:** extract_spec 100, plan_allocation 107, check_claims 38, decide_compliance 13, get_compliance_evidence 8.

## Phase 2B: grounded writer on the 37 samples

### Before the audit fixes (2026-12-13 00:55)
- **Verifier pass:** 1/37 on the first answer, 19/37 after one retry. Writer fallback (template): 18.
  - The templates all pass the verifier.
- **Main violation:** "number N in evidence.detail is not in the facts" (83 of 103 after the retry). These were IDs like "Ad_139" read as numbers; fixed in D50.
- **Seconds per case:** writer 32.5. Writer tokens per case: 8,785 in and 1,020 out.
- **Allocations and metrics:** still 37/37.

### After the fixes: placeholder writer with slots and slimmer facts (D58, D59), measured 2026-12-13 02:23
| measure | before (00:55) | after (02:23) |
|---|---|---|
| verifier pass, first answer | 1/37 | **26/37** |
| verifier pass after one retry | 19/37 | **29/37** (78%; the gate needs 90%) |
| writer fallback (template) | 18 | **8**, all 8 templates pass the verifier |
| seconds per case, agent and writer | 32.8 | **13.4** |
| writer tokens per case, in / out | 8,785 / 1,020 | **5,479 / 341** |
| samples correct on allocations and metrics | 37/37 | 37/37 |

Five cases side by side (after):
- **case_01** (template fallback).
  - Published: "Use Boston text. The video is cheaper per order but misses the uninstall limit. In Seattle, the text ad’s uninstall report arrives Jun 8, a day late for this decision. Keep the Seattle video and try the order-ahead phone shot as its opener."
  - Ours: "Fund ad_13 in Seattle (scope_29) with $110: cost per outcome 6.0, seven day uninstall rate 3.33%. Fund ad_12 in Boston (scope_110) with $55: … ad_13 in Boston gets nothing: fails the limit: seven_day_uninstall_rate 12.0% vs <= 10.0%. $15 stays unallocated because the funded placements are capped and no other qualifies. A settled pending result or a limit breach would change the plan."
- **case_02** (model text with slots).
  - Published: "Chicago’s 30-request line came from an ineligible audience. Use ad_04 there, with 19 eligible requests and a 5% rejection rate. Keep the approved New York placement."
  - Ours: "Fund ad_04 in scope_40 with $77: it passes the 8% limit at 5%, while ad_05 fails at 20%. $17 stays unallocated because ad_04 is capped. If ad_05 settles within the limit, it can take that money."
- **case_32** (template).
  - Published: "Use the one-cup oolong still at $2 per fulfilled pickup and 2% cancellations. The test also changed flavor, so cup count needs its own test. …"
  - Ours: "Fund ad_102 in Los Angeles (scope_123) with $40: cost per outcome 2.0, paid pickup cancellation rate 2.0%. ad_101 … gets nothing … A settled pending result or a limit breach would change the plan."
- **case_34** (template).
  - Published: "Hold the rollout and test the pickup selector as the opener. The selector drew 29 CTA clicks across 549 starts at that point (5.28 per 100), versus 0.71 in the opening. …"
  - Ours: "ad_13 in Seattle gets nothing: capped: scope_125 spend cap is $0. A settled pending result or a limit breach would change the plan."
- **case_636** (template).
  - Published: "Keep ad_139. It passes the 6% verification failure limit, while cheaper ad_142 fails at 8.33%. The signed rollout cap leaves enough for two $25 test arms and $10 to spare."
  - Ours: "Fund ad_139 in Northeast (scope_327) with $90: cost per outcome 4.21, workflow verification failure rate 5.0%. ad_142 … fails the limit … $60 stays unallocated … A settled pending result or a limit breach would change the plan."

**Gap to the published text.** The published rationales pick the one or two deciding facts and add a next step. The template lists every pair, and its numbers are not in the sample style ("6.0" where the samples write "$6"). The template formatting will be fixed after the run; the code is frozen while the overnight chain runs.

## Independent gold round 2 and status vote (D63)
| measure | result |
|---|---|
| cases (29 templates, each solved by 2 of 3 fresh subagents) | 30 |
| both subagents agree with the engine's decision | 29/30 |
| both agree with each other but not the engine (bug candidates) | 0 |
| subagents disagree with each other (ambiguous) | 1: case_643 |
| metric rows where both differ from the engine | 5: case_442 ×2 and case_532 ×2 (projected plan values vs confirmed history), case_643 (pending vs partial_window) |
| status rows voted (3 votes each) | 52; majority agrees with the engine on 50; case_642 and case_643 voted `pending` 3–0 vs `partial_window` |

## Rounding sources (D62)
- **Searched:** 3,613 computed ratios, 58 of them exactly on a half-cent; 597 texts with 30 decimal tokens.
- **Hits:** 0 deciding. 2 coincidental (ad-limit_761 and ad-limit_765 contribution figures). D22 stands.

## OpenRouter gates (anthropic/claude-haiku-5.5, 6 workers), 2026-12-13
| gate | threshold | 10:15 (reasoning on, spec skipped; discarded) | 10:25 (reasoning off) | 10:45 (D71–D72 fixes) |
|---|---|---|---|---|
| text compliance | – | 22/22 | 19/22 | **22/22** (repeat run 21/22) |
| metadata compliance | – | 3/4 | 2/4 | **4/4** (repeat 4/4) |
| vision compliance | ≥ 34/40 (85%) | 14/40 | 27/40 | **32/40** (repeat 33/40): fails |
| official samples, allocations and unallocated | 37/37 | 37/37 | 37/37 | **37/37** |
| blind gold | ≥ 46/50 and no correct-to-wrong | 47/50, 3 correct-to-wrong | 47/50, 3 correct-to-wrong (case_75, 132, 305) | **49/50**, 1 correct-to-wrong (case_75): fails |
| writer pass after one retry | ≥ 90% | – | 31/37 (83.8%) | **34/37 (91.9%)**: passes |
| agent-led cases | – | 101/101 | 101/101 | 101/101 |
| spend so far | ≤ $4 stop | $0.18 | $0.55 | **$0.95** |

**Details at 10:45:**
- **Run-to-run agreement** (second compliance run with no cache reads, routing pinned to Anthropic): 62/66 identical judgments (text 21/22, metadata 4/4, vision 37/40). All 917 judgment calls were served by Anthropic. About 6% of judgments vary between cold runs.
- **Regression check:** of the 42 cases that agreed overnight (local), 5 disagree now: case_236, 303, 456, 612, 614.
- **Verified twice** (D72): 12 empty approvals were re-judged at medium effort.
  - 8 were confirmed empty.
  - In 4 the second judgment disagreed and the critic decided. It recovered case_376, 513 and 536; for case_614 it kept the empty approval.
- **Policy by group** (decision agreement with the dev labels): the model judgment beats the rules path in every group (text 22 vs 12, metadata 4 vs 3, vision 32 vs 17). So the 12:00 rule (D73) gives `text=model,metadata=model,vision=model`.
- **Speed:** agent and writer 3.7 s per case with 6 workers. Writer tokens per case: 9,645 in, 621 out.
- **Spec agreement on the 500** (Haiku, LLM spec on every request):
  - fields 98.4% on the first answer, 99.8% after the re-ask;
  - cases with every field agreeing: 76.6% first, 96.4% after the re-ask;
  - no grounding rejections;
  - regex kept after the re-ask: 18 fields (wants_test 16, shared_caps 2);
  - the must-be-zero metric found in exactly case_382 and case_429.

## Day run on OpenRouter (anthropic/claude-haiku-5.5), 2026-12-13 10:49–11:34
| stage | result | spend (ledger, cumulative) |
|---|---|---|
| full run of 500 | 500 rows, contract OK; 497 agent-led (3 fell back on the spend-file bug and were rerun); 53 template rows; 4,115 model calls (2,604 new), 8.10M input and 0.96M output tokens, all served by Anthropic; 5.7 s of model time per case | $2.67 (the run itself $1.01) |
| critic proof (samples and gold) | decisions correct 100/100 before and after; turned wrong: none; turned right: none | $2.91 |
| refine (284 flagged) | round 1: 105 approved, 179 revised and kept; round 2: 39 approved, 140 revised and kept; decisions changed 2 + 2; 1 case still failing (case_329, an infrastructure fallback), so refine did not rewrite output.csv | $3.85 |
| clean-ups | refine's rows applied; case_267, 312, 329 rerun with the agent (all agent-led); writer rerun on template rows: **74 → 5** | $3.93 (step: $0.077) |
| Sonnet on the 40 vision cases (3 frames per window) | not completed (OpenRouter HTTP 402 under load, three times); partial: 17/19 against Haiku 19/19 on the same cases, no gains; Haiku kept | $4.12 (Sonnet $0.99 in all) |
| final audit of output.csv | 0 of 500 rows fail any of the 7 checks; 284 flagged for review only | – |

**Account check.** OpenRouter account usage $4.1362 of $5.00 against a ledger of $4.1152 (+$0.021); the stop is at a ledger of $4.70.

## Submission run: one clean run of `python code/main.py` (2026-12-13 14:20–14:21)
| measure | result |
|---|---|
| cases, agent-led, fallbacks | 500, 500, 0 |
| template rows | 34 |
| final audit | 0 of 500 rows failing any of 7 checks; evaluator 500 PASS |
| model calls | 4,113 (212 new, 3,901 replayed from the cache); 8.07M input and 0.96M output tokens; all served by Anthropic |
| cost | $0.128 new ($0.00026 per request); cold run $1.285 ($0.0026 per request) |
| wall time | 92 s (6 workers, warm cache) |
| allocation differences against the patched day output | 2, both corrections (case_409, case_304; D86) |
| OpenRouter account usage, all development | $4.2491 of $5.00 |

## Vision escalation and the final submission run (2026-12-13 14:30–14:45)
| measure | result |
|---|---|
| vision agreement, 40 cases: before / with escalation ("either") / with "both" | 32/40 / **37/40** / 31/40; false positives 0 in every variant |
| final run | 500 agent-led; 35 template rows; final audit 0 failing; evaluator 500 PASS (risk 40 HIGH, 331 MEDIUM, 129 LOW) |
| allocation changes vs the 14:20 run | 6, all from the escalation, all matching the dev labels (case_127, 236, 303, 579, 612, 625) |
| cost | $0.0129 new (20 calls); escalation measurement $0.04; cold run $1.340; account $4.3190 of $5.00 |
| tests | 79 passed in the repository; in fresh checkouts 79 passed in 4 of 5 runs (1 unidentified flaky failure once) |
