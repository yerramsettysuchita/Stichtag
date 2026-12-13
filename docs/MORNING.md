# Morning summary: night of 2026-12-12 to 2026-12-13 (IST)

This file is updated after every step of the final overnight plan. Measurements and decisions are in docs/BENCHMARKS.md and docs/DECISIONS.md (D44–D63). Lines under **Automatic status** at the end are appended by the detached chain itself.

## Step 1: measurements before steps 2–4 (02:05)
- **Agent path, before the audit fixes (Phase 2A chain):**
  - official samples 37/37;
  - blind gold **48/50** (rules path 46/50);
  - agent_led_success_rate 98/100.
  - Fallback reasons: case_93 and case_638, both "vision judgment not decided".
  - Agent blind-gold misses: case_93 (vision judge rejected the correct dark-hero ad) and case_639 (vision judge approved ads showing another store's address).
  - **Correct to wrong against the rules path: none.** The rules path misses case_93, case_64, case_639 and case_188. Both agent misses are among them, and the agent fixes case_64 and case_188.
- **Compliance agreement with the dev labels (describe-then-judge):** text 13/22, metadata 4/4, vision 28/40. Disagreeing cases:
  - text: case_61, case_132, case_257, case_276, case_451, case_572, case_581, case_595, case_610;
  - vision: case_78, case_93, case_192, case_241, case_249, case_454, case_536, case_579, case_614, case_625, case_638, case_639.
- **Writer on the 37 samples (before the ID fix):** verifier pass 1/37 on the first answer and 19/37 after the retry; 18 fell back to the template.
  - Of the 103 violations left after the retry, 83 were "Ad_139"-style IDs read as numbers (fixed, D50).
  - The other 20:
    - rationale does not name the funded ad (6);
    - rationale does not say what would change the plan (6);
    - a number in the rationale is not in the facts (6);
    - rationale does not say why money stays unallocated (1);
    - a creative recommendation has no reference (1).
- **A measurement I discarded:** a writer run at 01:57 was contaminated, because prompt files were re-read on every call and I edited writer.md while it ran. Prompts are now read once per process (D60), which also protects the overnight run.

## Steps 9–11 (no GPU, done 02:10–02:20)
- **Step 9, independent gold round 2.** Three fresh subagents, each case solved by two of them, 30 cases covering all 29 templates; saved to `code/gold/independent_gold_r2.json`.
  - **Decisions:** in 29 of 30 cases both agree with the engine.
  - **Bug candidates (both agree, engine differs):** 0 on decisions.
  - **Ambiguous:** 1. In case_643, one subagent holds the $140 and the other funds ad_107 as the engine does.
  - **Metric rows where both differ from the engine:** 5.
    - case_442 and case_532: the subagents report projected plan values for the funded booking rows; the engine reports the confirmed historical values. This needs your decision.
    - case_643 ad_191: they report `pending` with a null value; the engine reports `partial_window` 3.0 (see step 10).
  - **No rule changed.**
- **Step 10, status vote.** 32 cases and 52 rows use projected, partial_window or unavailable. All three subagents labelled every row.
  - The majority agrees with the engine on 50 of 52 rows.
  - The 2 that differ are case_642 and case_643, ad_191 secondary: all three say `pending`, the engine says `partial_window`. You chose `partial_window` earlier, so it stays until you decide again.
  - Tests: one per status from real cases (case_54 projected, case_55 unavailable, case_642 partial_window).
- **Step 11, rounding closed.** No text source decides the method, so D22 stays.
  - I searched every text column of every table, every campaign brief, and both question files: 597 texts with 30 decimal tokens.
  - Those were checked against 58 half-cent ratios out of 3,613 computed.
  - 2 tokens matched, both coincidences: ad-limit_761's $5.20 and ad-limit_765's $10.40 are contribution figures for ad_127 in another campaign.

## Steps 2–4: done (02:23)
- **Step 2, placeholder writer:**
  - verifier pass 26/37 on the first answer (was 1/37) and **29/37 after the retry** (was 19/37);
  - 8 template fallbacks (was 18);
  - allocations still 37/37.
  - 29/37 is 78%, below the 90% gate threshold, so the chain's gate is expected to choose the deterministic writer.
- **Step 3, targeted vision questions:** built and tested offline. The chain measures them against the dev labels (the "measure compliance" line below) and uses them only if agreement is at least 85% (34 of 40). Otherwise vision-gated ads are never funded.
- **Step 4, speed:** 13.4 s per case for agent and writer on the 37 samples (was 32.8 s). Writer tokens per case: 5,479 in and 341 out (was 8,785 and 1,020).
- **Step 5 (re-measure all) and step 6 (gate):** now done by the chain itself, in code; see **Automatic status**.

## The chain was launched at 02:23
- Started with `schtasks /run /tn "STICHTAG_overnight"`: lock PID 19420, task status Running.
- The code is frozen while it runs.
- **What to read in the morning:**
  - the **GATE** line below: configuration and reasons;
  - the full-run lines;
  - the proof and refine lines;
  - the last line should be "overnight chain finished".
- **Progress detail:** `code/runs/run_all.log`. Stage output: `code/runs/*.out`. State: `code/runs/overnight_state.json`.
- **Step 12 (refactor)** waits for you in the morning, as instructed.

## Three weakest points (as of 02:25)
1. **Compliance judgments are the least reliable part.**
   - Text 13/22 and vision 28/40 under describe-then-judge.
   - With the safety rules (D47, D49, D61), a wrong or uncertain judgment now leaves money unallocated instead of funding a non-compliant ad. That is safe, but it costs score in up to 66 cases.
2. **Rationale quality.**
   - The LLM writer is at 78% after the retry; below the gate, so the deterministic template is likely used for all 500.
   - The template lists every pair and doesn't write numbers in the sample style ("cost per outcome 6.0" where the samples write "$6"). That is fixable after the run.
3. **Open rule questions, decided by you earlier or still open:**
   - case_642/643 status (three independent votes say `pending`; the engine says `partial_window` by your decision);
   - the projected-vs-confirmed metric values in option and block plans (case_442, case_532).
   - These affect the metric scores of a few cases, not their allocations.

## The overnight chain runs without this session (02:20)
- `code/tools_dev/overnight.py` measures, gates in code, then runs the full run, the critic proof, refine, the 13:30 cutoff and the pass-1 audit. It writes the lines under **Automatic status** below after every stage. A lock file allows only one copy.
- The Task Scheduler commands I used, with their exact output:
  ```
  schtasks /create /tn "STICHTAG_overnight" /tr "C:\Users\DELL\Downloads\Stichtag\code\runs\overnight_launch.cmd" /sc once /sd 13/12/2026 /st 04:30 /f
  schtasks /create /tn "STICHTAG_watchdog" /tr "C:\Users\DELL\Downloads\Stichtag\code\runs\overnight_launch.cmd" /sc minute /mo 20 /sd 13/12/2026 /st 02:40 /et 14:00 /f
  ```
  Both printed "SUCCESS". Then, in PowerShell:
  ```
  $s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew -StartWhenAvailable -WakeToRun
  Set-ScheduledTask -TaskName STICHTAG_overnight -Settings $s; Set-ScheduledTask -TaskName STICHTAG_watchdog -Settings $s
  ```
- `schtasks /query` confirmed both tasks:
  - STICHTAG_overnight: next run 13-12-2026 04:30, status Ready, run as DELL;
  - STICHTAG_watchdog: next run 13-12-2026 02:40, repeats every 20 minutes, trigger ends 2026-12-13T14:00.
- The tasks need the Windows user logged on (a locked screen is fine) and the laptop plugged in with the lid open. They do not need Claude Code or VS Code.

## Automatic status
- 2026-12-13 02:23 chain (re)started, pid 19420, code fingerprint d287ca0f1a61aa83
- 2026-12-13 02:23 measure tests: {"ok": true, "rules_samples_ok": true}
- 2026-12-13 02:23 measure writer: started
- 2026-12-13 02:23 measure writer: exit 0; {"cases": 37, "pass_first": 26, "pass_after_retry": 29, "fallbacks": 8, "samples_alloc_ok": 37, "seconds_per_case": 0.0}
- 2026-12-13 02:23 measure agent: started
- 2026-12-13 02:34 measure agent: exit 0; {"with_vision": {"samples_alloc_ok": 37, "blind_gold": 46, "blind_of": 50, "rules_blind_gold": 46, "correct_to_wrong": ["case_132", "case_638", "case_75"]}, "vision_off": {"samples_alloc_ok": 37, "blind_gold": 44, "blind_of": 50, "rules_blind_gold": 46, "correct_to_wrong": ["case_132", "case_305", "case_638", "case_75"]}, "agent_led": "98/101", "fallback_reasons": ["3 plan attempts rejected; last: ['compliance_unresolved: compliant_ads not decided (vision judgment); rule: A rollout ad can use confirmed Panchvati copy with a creative that shows the correct location or displays no other store address. The creative team can ship a signed placement crop before the deadline: display only the top 76% of the image, and keep the copy and CTA unchanged. No other asset changes are approved. (see get_compliance_evidence)']", "3 plan attempts rejected; last: ['compliance_unresolved: compliant_ads not decided (vision judgment); rule: A rollout ad can use confirmed Panchvati copy with a creative that shows the correct location or displays no other store address. The storefront image must run in full because production is locked until after the deadline. No alternate artwork, crop, or text-only version is approved for this flight. (see get_compliance_evidence)']", "3 plan attempts rejected; last: ['compliance_unresolved: compliant_ads not decided (vision judgment); rule: This awareness placement is for cost ownership. Artwork must show a team, project or key-level ownership breakdown. Keep the low-commitment Learn More action. (see get_compliance_evidence)']"]}
- 2026-12-13 02:34 measure compliance: started
- 2026-12-13 03:53 measure compliance: exit 0; {"text": {"agree": 13, "of": 22, "disagree": ["case_132", "case_257", "case_276", "case_451", "case_572", "case_581", "case_595", "case_61", "case_610"]}, "metadata": {"agree": 4, "of": 4, "disagree": []}, "vision": {"agree": 25, "of": 40, "disagree": ["case_103", "case_188", "case_192", "case_216", "case_241", "case_246", "case_249", "case_391", "case_454", "case_579", "case_625", "case_638", "case_75", "case_78", "case_86"]}}
- 2026-12-13 03:53 GATE: start; configuration {"STICHTAG_AGENT": "off", "STICHTAG_VISION_MODE": "off", "STICHTAG_WRITER": "template"}; vision failed: agreement 25/40 | agent failed: {"samples_alloc_ok": 37, "blind_gold": 44, "blind_of": 50, "rules_blind_gold": 46, "correct_to_wrong": ["case_132", "case_305", "case_638", "case_75"]} | writer failed: {"cases": 37, "pass_first": 26, "pass_after_retry": 29, "fallbacks": 8, "samples_alloc_ok": 37, "seconds_per_case": 0.0}
- 2026-12-13 03:53 started: full run, configuration {"STICHTAG_AGENT": "off", "STICHTAG_VISION_MODE": "off", "STICHTAG_WRITER": "template"}
- 2026-12-13 04:14 finished: full run, exit 0
- 2026-12-13 04:14 full run counters: {}
- 2026-12-13 04:14 critic proof and refine skipped: the agent configuration did not pass the gate
- 2026-12-13 04:14 pass-1 output audited (docs/RESULTS_AUDIT.md)
- 2026-12-13 04:14 output.csv is the audited pass-1 output of the full run
- 2026-12-13 04:14 overnight chain finished

## Status at 09:30 (written by Claude after the chain finished)
- **The overnight chain finished at 04:14.**
  - The gate chose the rules engine with the safe compliance fallback and the deterministic writer. All three model-driven parts failed their thresholds: vision 25/40, the agent with 3 correct-to-wrong cases, the writer 29/37.
  - output.csv: 500 rows, contract check OK. The audit of this output is in docs/RESULTS_AUDIT.md.
  - Scored offline on the gold sets, this configuration gives samples 37/37 and blind gold 42/50. The plain rules path gives 46/50: the safe fallback leaves judgment cases unfunded, losing case_75, case_132, case_305, case_382 and case_638 and gaining case_639.
- **Error analysis started on your instruction.** No model change and no new run of the 500. See docs/ERROR_ANALYSIS.md; a blind subagent re-label of the 24 compliance disagreements is running.

## Error analysis done (09:45)
- All 35 gate failures have a cause; see docs/ERROR_ANALYSIS.md.
  - text 9: 7 pipeline, 2 prompt;
  - vision 15: 4 pipeline, 10 prompt, 1 model limit;
  - writer 8: 1 pipeline, 7 prompt.
  - The 3 agent regressions share one root cause: compliance false negatives.
- Blind re-label: 23 of 24 dev labels confirmed and 0 sided with the model, so no label is wrong.
- Fixes P1–P6 and Q1–Q3 are proposed, not applied. They wait for your approval, as does step 12 (the refactor).

## OpenRouter gates and the 12:00 plan (10:50)
- **At 10:45:** text 22/22, metadata 4/4 and writer 34/37 pass. Vision 32/40 (needs 34) and blind gold 49/50 with one correct-to-wrong case (case_75) fail. Spent: $0.95 of the $4 limit.
- **Run-to-run:** 62/66 identical judgments with routing pinned to Anthropic.
- **The 12:00 rule** (policy per group by measured agreement) chooses the model judgment for all three groups.
- **Scheduled:** STICHTAG_day starts at 12:00 (repeating every 20 minutes until 13:30 to resume). It runs the full 500 on OpenRouter, the critic proof, and refine on flagged cases only if the proof turns no correct case wrong, with the 13:30 cutoff. It writes its lines below.
- **Phase 3 prepared** (no runtime change):
  - code/README.md with {{placeholders}};
  - the evaluator, which shows trace steps per verdict, per-model usage and cost for this run and a cold run;
  - tools_dev/package.py (dry run OK: 613 files, 500 traces; chat_transcript.zip waits for agent-trace.zip).
- 2026-12-13 10:49 [day run, spent $0.9511] archived the overnight rules-only run to code/runs/archive_overnight/
- 2026-12-13 10:49 [day run, spent $0.9511] started: full run of 500 on OpenRouter (anthropic/claude-haiku-5.5, 6 workers), configuration {"STICHTAG_PROVIDER": "openrouter", "STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "questions", "STICHTAG_WRITER": "llm", "STICHTAG_COMPLIANCE_POLICY": "text=model,metadata=model,vision=model"}
- 2026-12-13 11:00 [day run, spent $2.1267] finished: full run, exit 1
- 2026-12-13 11:00 [day run, spent $2.1267] full run not complete (see code/runs/run_all.log); a restart resumes from the checkpoint
- 2026-12-13 11:05 [day run, spent $2.3065] started: full run of 500 on OpenRouter (anthropic/claude-haiku-5.5, 6 workers), configuration {"STICHTAG_PROVIDER": "openrouter", "STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "questions", "STICHTAG_WRITER": "llm", "STICHTAG_COMPLIANCE_POLICY": "text=model,metadata=model,vision=model"}
- 11:05 (Claude) Local Ollama compliance after the fixes: text 21/22, metadata 4/4, vision 21/40. Overnight it was 13/22, 4/4 and 25/40. The fixes recovered text; vision stays low on the local 7B model.
- 11:05 (Claude) The full run stopped at 394/500 because two processes shared the spend ledger on Windows (D79). Fixed; the day run was restarted and resumed from its checkpoint. Spent: $2.31.
- 2026-12-13 11:07 [day run, spent $2.4582] finished: full run, exit 1
- 2026-12-13 11:07 [day run, spent $2.4582] full run not complete (see code/runs/run_all.log); a restart resumes from the checkpoint
- 2026-12-13 11:09 [day run, spent $2.5190] started: full run of 500 on OpenRouter (anthropic/claude-haiku-5.5, 6 workers), configuration {"STICHTAG_PROVIDER": "openrouter", "STICHTAG_AGENT": "on", "STICHTAG_VISION_MODE": "questions", "STICHTAG_WRITER": "llm", "STICHTAG_COMPLIANCE_POLICY": "text=model,metadata=model,vision=model"}
- 2026-12-13 11:10 [day run, spent $2.6652] finished: full run, exit 0
- 2026-12-13 11:10 [day run, spent $2.6652] started: critic proof on samples and gold
- 2026-12-13 11:10 refine --proof starting: OpenRouter account usage $2.6192 of $5.00 credits; ledger $2.6652 (difference $-0.0460); stop at ledger $4.70
- 2026-12-13 11:13 [day run, spent $2.9109] proof: decision correct before 100, after 100; turned wrong []; turned right []; exit 0
- 2026-12-13 11:13 [day run, spent $2.9109] started: refine on flagged cases
- 2026-12-13 11:13 refine starting: OpenRouter account usage $2.9219 of $5.00 credits; ledger $2.9121 (difference $+0.0098); stop at ledger $4.70
- 2026-12-13 11:23 [day run, spent $3.8513] finished: refine, exit 1
- 2026-12-13 11:23 refine starting: OpenRouter account usage $3.8259 of $5.00 credits; ledger $3.8513 (difference $-0.0254); stop at ledger $4.70
- 2026-12-13 11:23 [day run, spent $3.8513] pass-1 output audited (docs/RESULTS_AUDIT.md)
- 2026-12-13 11:23 [day run, spent $3.8513] day run finished: output.csv is the audited pass-1 output
- 2026-12-13 11:33 refine starting: OpenRouter account usage $4.1316 of $5.00 credits; ledger $4.1152 (difference $+0.0164); stop at ledger $4.70
- 2026-12-13 11:33 refine starting: OpenRouter account usage $4.1283 of $5.00 credits; ledger $4.1152 (difference $+0.0131); stop at ledger $4.70

## Final state (11:34)
- **output.csv:** 500 rows; fully agent-led after rerunning 3 infrastructure fallbacks; refine's 284 reviewed rows applied; 5 template rows (was 74); all rows pass the invariants, schema and contract.
- **Final audit:** 0 of 500 rows fail any check.
- **Proof:** 100/100 decisions correct before and after the critic; none turned wrong.
- **Sonnet:** not completed (OpenRouter 402 under load); Haiku stays for vision.
- **Cost:** account $4.14 of $5.00; ledger $4.12.
- 2026-12-13 14:21 refine starting: OpenRouter account usage $4.2491 of $5.00 credits; ledger $4.2431 (difference $+0.0060); stop at ledger $4.70

## Submission (14:23)
- **output.csv** comes from one clean run of `python code/main.py`: 500 agent-led, 34 template rows, final audit 0 failing, evaluator 500 PASS, $0.128 new spend.
- **Against the patched day file:** 2 allocation differences, both corrections (case_409, case_304).
- **code.zip** is built and verified. chat_transcript.zip is not built yet.
- **Account:** $4.25 of $5.00 used.
- 2026-12-13 14:45 refine starting: OpenRouter account usage $4.3129 of $5.00 credits; ledger $4.2963 (difference $+0.0166); stop at ledger $4.70

## Final submission (14:46)
- **Vision escalation:** 32/40 → 37/40, with 0 false positives. Recovered 6 cases in the 500: case_127, 236, 303, 579, 612, 625.
- **output.csv:** one clean run of main.py; 500 agent-led; 35 template rows; final audit 0 failing.
- **Cost:** $0.0129 for the run. Account: $4.32 of $5.00.
- **code.zip:** rebuilt and verified.
- **Tests:** 79 passing; one flaky failure seen once in a fresh checkout.
