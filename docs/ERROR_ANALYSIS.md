# Error analysis of the overnight gate failures (2026-12-13)

**Method.** Every failed case in the chain's gate measurements was replayed from the LLM content cache (no GPU, no new model calls). For each one this file records:
- what the model received;
- its exact output (frame-level answers for vision);
- the expected answer;
- the reason they differ.

**Causes.** Each failure gets one cause:
- **pipeline bug:** wrong frame, missing candidate information, parsing, a verifier false positive, or aggregation;
- **wrong dev label:** checked again by a blind subagent re-label; see the label check below;
- **prompt problem:** unclear task, a confusing format, or an example that gets copied;
- **true model limit:** clear, correct inputs, still a wrong answer.

**Sources.** The replay scripts and raw dumps are in the session scratchpad. They are not code the product runs:
- `erran/dump.py`
- `erran/text.txt`
- `erran/vision.txt`
- `erran/writer.txt`

## 1. Text compliance (9 disagreements, F20 "placement review")
**What the model received.** The rule, "Fund only the existing ad whose creative is the one the question names: '<name>'", and one line per candidate (CTA, media type, copy). It did **not** receive the media file names. The prompt asks it to confirm "EVERY condition" and to answer null when unsure.

| case | named creative | expected | model | model's reason (exact) | media file names (not shown to the model) | cause |
|---|---|---|---|---|---|---|
| case_61 | football-season first-app-session explainer | ad_64 | none | "The copy does not mention 'football-season' or 'first-app-session explainer'." | ad_64 = `football-season-app-…jpg` | pipeline bug: missing media names |
| case_132 | Apple Watch close-up | ad_09 | none | "The creative does not match the required 'Apple Watch close-up'." (ad_09 copy: "Apple Watch Series 12…") | ad_09 = `apple-watch-series-12-…jpg` | pipeline bug: missing media names |
| case_257 | Battle Royale first-session explainer | ad_63 | ad_64 | ad_64 "mentions 'first session'…"; ad_63 copy "Want to see how Battle Royale works?" rejected | ad_63 = `battle-royale-app-…jpg` | pipeline bug: missing media names |
| case_276 | AI factory build and infrastructure guide message | ad_46 | none | rejected both for a CTA requirement the rule does not have | ad_46 = `ai-factory-build-…jpg` | pipeline bug: missing media names; the CTA reasoning comes from the prompt's examples |
| case_451 | Cozy Cottage unboxing or gift-focused copy | ad_50 | ad_51 | ad_51 "focuses on unboxing and gift-focused content" (its copy names Country Home) | ad_50 = `calico-critters-cozy-cottage-…` | pipeline bug: missing media names |
| case_572 | first sandbox publish walkthrough copy | ad_131 | none | "does not match the required creative" (ad_131: "take your first campaign from draft to published") | `designed-to-work-…` (no hint) | prompt problem: the named creative is read as literal text |
| case_581 | festive get-together multipack video | ad_67 | none | "does not mention a 'festive get-together multipack video'" (ad_67: "Getting together over the holidays?") | both `festive-plans-…` | prompt problem: literal matching |
| case_595 | Panchvati, Nashik parlour wording and storefront creative | ad_71 | none | rejected (ad_71: "In Panchvati, Nashik? Visit the Amul Scooping Parlour…") | ad_71 = `nashik-scooping-parlour-…` | pipeline bug: missing media names |
| case_610 | Coastal Collection open-ear earbuds still | ad_123 | none | "does not mention 'Coastal Collection open-ear earbuds still'" (ad_123: open-ear earbuds, Coastal Collection, an image) | ad_123 = `coastal-sport-open-earbuds-…` | pipeline bug: missing media names |

**Counts.** Pipeline bug 7, prompt problem 2, wrong label 0 (pending the re-label check), true model limit 0.

## 2. Vision compliance (15 disagreements, targeted questions D61)
**What the model received.** The text model turned the rule into 1–3 questions. The vision model answered each question on each served image or sampled frame (448 px video frames, stills up to 768 px), and the votes were aggregated ("any" or "majority").

| case | expected | model | questions asked → votes | why it differs | cause |
|---|---|---|---|---|---|
| case_75 | ad_54 | none | "Is a team or project ownership breakdown visible?" → no | The image says "See spend by team, project or key where available" in large text (I viewed the exact 768 px input). The model looked for a drawn chart, and the chart breaks spend down by model, not team. | prompt problem: a visual question for a text claim; the label is borderline |
| case_78 | ad_219 | none | "Is a white SKU display visible?" → no for both; light upper yes, contrasting Swoosh yes for ad_219 | "SKU display" is not visible-checkable; without it ad_219 passes | prompt problem: a non-visual question |
| case_86 | ad_208 | ad_208, ad_209 | "Is a bar visibly held by a train rider?" (any) → ad_209 yes 4 / no 3 ("a hand holding a … bar in front of a train window") | The frame answers describe ad_209 correctly ("a hand holding a … bar", no rider). The question asks about a "train rider" and never tests the rule's exclusion of an "isolated pack shot" (only a hand and the pack). The blind re-label confirms ad_208 only. | prompt problem: the question misses the exclusion |
| case_103 | ad_55 | none | "Is the text 'Request a demo' visible?" → no for both | The CTA is a catalog field, not in the artwork. The decisive condition, provider and model as the dimensions, was never asked. | pipeline bug: a metadata condition routed to vision |
| case_188 | ad_34 | ad_33, ad_34 | hand holding the dark-red case (any) → ad_33 yes 1/8 | The rule needs exactly one image; ad_33 is an 8-card carousel. The image count is catalog data, never checked, and "any" passed on 1 of 8 frames. | pipeline bug: image count not checked, plus "any" aggregation |
| case_192 | ad_201 | ad_200, ad_201 | blue open-ear clip side-on → ad_200 yes 7/7 | Both ads serve the same video at different windows (0.4–4.4 s and 31.7–35.8 s). I viewed ad_200's frame at 2.46 s as the model received it: a three-quarter front view of a walking runner, the blue clip visible. The rule asks for a side-on view. The dev label and the blind re-label both say ad_201 only. | true model limit: a fine viewpoint distinction on a correct input |
| case_216 | ad_195 | none | "Is the cast-led opening visible?" → no 7/7; "Samsung presents" → yes 2/7 for ad_195 | The first question is not decidable from a frame. With only the second, ad_195 passes. | prompt problem: an extra, non-decisive question |
| case_241 | ad_211 | none | "Is the visible cover of the PDF the general edition?" → unsure | "General edition" can't be told from an image. The decisive check is whether the cover says "for Financial Services" (comply if no). | prompt problem: an abstract question |
| case_246 | ad_206 | none | "Is a laptop out of frame in the discussion shot?" → unsure 7/7 | A negated question; "Is a laptop visible?" (comply if no) is answerable | prompt problem: a negated question |
| case_249 | ad_192 | ad_192, ad_193 | order-ahead message (any) → yes 3/7 for both | The rule caps the played portion at 4 s; ad_193 played 10 s. That is segment-report data and was never checked. | pipeline bug: a served-duration condition not checked in code |
| case_391 | ad_221 | ad_220, ad_221 | shared meal table (any) → ad_220 yes 2/7 ("table partially visible", "leaning on a table") | Weak "yes" frames pass under "any" | pipeline bug: "any" aggregation turns weak yeses into passes |
| case_454 | ad_215 | none | light silver finish → ad_215 yes, ad_214 no; "Is the trade-in slot visible and empty?" → unsure | The second question misreads "trade-in slot" (a booking) as something visual. The first alone gives the right answer. | prompt problem: a nonsense question |
| case_579 | ad_210 | ad_210, ad_211 | "Is the edition name visible?" → yes for both | Too generic: it should ask whether the cover says "for Financial Services" | prompt problem: a generic question |
| case_625 | ad_76 | none | "Is the exact E-Tech Electric trim visible in the artwork?" → no; seen: "The text 'E-TECH ELECTRIC' is visible, but it's not clear if it refers to a specific trim" | The model read the right text and hedged on "exact trim" | prompt problem: wording invites hedging |
| case_638 | ad_71, ad_188 | none | "Is the correct location visible?" → no; "Is another store address visible?" (on the 76% crop) → no | The rule is an OR (correct location *or* no other address). The questions made it an AND, and "correct location" is vague. With the crop applied, the second question is answered correctly. | prompt problem: an OR rule turned into AND |

**Counts.** Pipeline bug 4 (case_103, case_188, case_249, case_391), prompt problem 10, wrong label 0, true model limit 1 (case_192).

## 3. Agent regressions (case_75, case_132, case_638)
| case | rules path | agent path | trace |
|---|---|---|---|
| case_75 | ad_54 $130 (correct) | nothing funded (fallback) | `decide_compliance` returned `[]` twice. The agent then called `plan_allocation(compliant_ads=null)` 3 times → "compliance_unresolved" → fallback with the reused judgment `[]` |
| case_132 | ad_09 $125 (correct) | nothing funded | `decide_compliance` (text) returned `[]`; after two rejected plans the agent passed `[]` |
| case_638 | ad_188 $150 (correct by chance: the rules path ignores the creative rule) | nothing funded (fallback) | `decide_compliance` returned `[]` three times; the agent passed `null` 3 times → fallback with `[]` |

**One root cause.** In all three, the compliance judgment was a false negative:
- case_75: vision question wording;
- case_132: the text judge did not see the media names;
- case_638: an OR rule became AND.

The safety rules (D47, D49) then correctly refuse to fund an ad that was not approved. The rules path was right in these cases only because it does not check compliance at all.

**A secondary pipeline bug.** When `decide_compliance` returns `[]`, the agent passes `compliant_ads: null` instead of `[]`, wasting all 3 plan attempts. The outcome is the same (nothing funded), but it is counted as a fallback.

## 4. Writer (8 fallbacks on the 37 samples)
| case | attempts' violations (after the retry) | why | cause |
|---|---|---|---|
| case_01 | unknown slots `{spend:ab-test_01/arm_01}`, `{primary:ab-test_01/arm_01}` | The arm keys are named `arm_spend:…`, while pair keys are `spend:…`. The model used the pair pattern. | pipeline bug: inconsistent slot names |
| case_13 | unknown `{alloc:ad_54/scope_25}`; "suggests ad_54, which got no money" | Copied the prompt's example sentence ("Fund X … while Y fails …") for an ad that was not funded | prompt problem: example parroting |
| case_17 | "does not name funded ad_73" (twice) | Two ads were funded; the example has one, and the model named only one | prompt problem: example parroting |
| case_32 | unknown `{media:ad_102}`; decision_rule compares the arms' secondaries, not the limit | Invented a slot for an image reference, and the rule's format is unclear | prompt problem |
| case_33 | invented `video-segment_1`; `{limit:primary}` | The case has no video segments, but the prompt pushes a `{window:video-segment_N}` reference | prompt problem |
| case_34 | unknown `{alloc:ad_13/scope_125}` (nothing is funded: the scope cap is $0); "typed number '100'" | Example parroting. Also, "100" in "CTA per 100 playbacks" is part of a unit name, not a data number. | prompt problem (plus a verifier false positive on "per 100") |
| case_636 | invented `video-segment_1`; decision_rule "switch if $3.64 < $4.21 and 8.33% <= 6%" | No segments exist. The rule compares current values with "<", so it has no primary word, and the verifier rejects it although the limit is present. | prompt problem (plus a verifier false positive) |
| case_637 | invented `video-segment_1`, then a raw media path; decision_rule like case_636 | Same as case_636 | prompt problem (plus a verifier false positive) |

**Counts.** Pipeline bug 1, prompt problem 7, wrong label 0, true model limit 0. Three of the 7 also carry a verifier false positive: "per 100" in case_34, and `<`-style rules in case_636/637.

## 5. Counts per cause
| stage | pipeline bug | wrong dev label | prompt problem | true model limit | pending |
|---|---|---|---|---|---|
| text compliance (9) | 7 | 0 | 2 | 0 | 0 |
| vision compliance (15) | 4 | 0 | 10 | 1 (case_192) | 0 |
| agent regressions (3) | one root cause: compliance false negatives (2 prompt, 1 pipeline), plus the null-vs-[] bug | | | | |
| writer (8) | 1 | 0 | 7 | 0 | 0 |

## 6. Label check (blind subagent re-label)
**Setup.** A fresh subagent re-labelled all 24 disagreement cases from the media and the notes. It saw neither the dev label nor the model's answer.
- **Allowed:** the question text, the signed notes in force, the served video windows and the stills.
- **Not allowed:** code/, docs/, labels.
- **Output:** `scratchpad/relabel/relabel.json`; 19 high and 5 medium confidence.

**Results:**
- **Agrees with the dev label:** 23 of 24.
- **Agrees with the model instead of the label:** 0 of 24.
- **Agrees with neither:** 1, case_638. The re-label keeps ad_188 only; the dev label keeps ad_71 and ad_188.
  - The re-label confirms that the top-76% crop fully removes the other store's address (address at y≈490–515 of 600, crop to y=456), so both creatives pass the rule.
  - It then preferred ad_188 because its Panchvati copy is in Marathi and the scope's audience prefers Marathi. That preference is not part of the rule.
  - The allocation is the same either way: the engine funds ad_188 for $150, the cheaper ad.

**Conclusion.** No dev label is wrong. All 24 disagreements are pipeline, prompt or model errors.

## 7. Proposed fixes (not applied; awaiting your approval)
Each fix names the failures it addresses and the test that proves it.
- **Offline tests** (mock model): `pytest`.
- **Behaviour on the model:** the existing gate measurements (`eval_compliance.py`, `eval_agent.py`, `eval_writer.py`) replayed on the same cases. Only the changed calls reach the GPU.

### Pipeline bugs (code)
| # | fix | fixes | test |
|---|---|---|---|
| P1 | The text judge's candidate line also shows the media file name(s), for example "media: football-season-app-1321092556798997.jpg (1 image)". File names are catalog data the question's creative names refer to. | text: case_61, 132, 257, 276, 451, 595, 610; agent: case_132 | `candidate_lines(entry("case_61"))` contains `football-season-app` |
| P2 | Catalog and served-window conditions are checked in code, never asked of the vision model: a required CTA label (equal to the ad's `cta`), "exactly one image" (number of media files), and a maximum played length (served window from the segment reports). Vision questions cover only what is visible. | vision: case_103, 188, 249 | case_103: ad_54 fails on its CTA; case_188: ad_33 fails "exactly one image"; case_249: ad_193 fails the 4 s cap; each from the real records |
| P3 | Vote aggregation: majority for every question. "Any" is kept only for a rule that names a moment (opening, first second, title card), and then only over the frames inside that moment. | vision: case_188, 391, and case_86's "any" pass | `verdict()` with 2 of 7 "yes" under majority → no; a moment question looks only at frames inside its window |
| P4 | `plan_allocation(compliant_ads=null)` after `decide_compliance` has answered uses the approved list (with a note in the trace) instead of rejecting the plan 3 times | agent: case_75, 638 fallback count (the outcome is unchanged when the judgment is a false negative) | `Run("case_75")` with a stored decision `[]`: `plan(None, None)` → status OK, nothing funded, no fallback |
| P5 | Slot aliases: `spend:`, `outcomes:`, `primary:` and `secondary:` with an `ab-test_N/arm_M` key render the arm values, so one naming pattern works everywhere | writer: case_01 | `render("{spend:ab-test_01/arm_01}")` gives "$72" |
| P6 | Verifier false positives: "per 100" and "per 1,000" are units, not data numbers; a decision rule may state the primary condition with "<", "lower", "below" or "cheaper" | writer: case_34, 636, 637 (partly) | `verify` accepts "CTA clicks per 100 playbacks" and "switch if cost per outcome < current and … <= 6%" |

### Prompt problems (prompt text; each change has an offline test on how the prompt is built and a measured re-run)
| # | change | fixes | test |
|---|---|---|---|
| Q1 | compliance_text for F20: frame it as identification, not proof. "Which one candidate *is* the creative the question names? Use its copy, media type and media file name; the name describes the creative and need not appear word for word. If no candidate or more than one plausibly matches, answer null." Remove the CTA, language and media examples from F20 (they are for signed-note rules). | text: case_572, 581 (and helps P1's cases); agent: case_132 | the prompt sent for an F20 case contains the identification task and the file names; re-measure the 22 text cases |
| Q2 | vision_questions: ask about visible facts only. Turn labels into what can be seen ("SKU display", "edition", "trim" → the colour, or the exact printed text). When the rule quotes text, ask "Does the image contain the text '…'?". Never negate ("Is a laptop visible?" with comply_if no). An OR rule becomes one question or an any-of group. No question about buttons, captions, counts or duration (P2 checks those). | vision: case_75, 78, 86, 216, 241, 246, 454, 579, 625, 638 | the question JSON is validated (no "not", no CTA wording, any-of groups); re-measure the 40 vision cases |
| Q3 | writer: replace the single example with one pattern per situation (nothing funded, one funded, two or more funded). Offer `{window:…}` only when the case has video segments, and otherwise ask for the copy line or an image detail. Give the decision rule as a fixed pattern: "Switch to <arm> if its <primary metric> is lower than the current ad's and <secondary> stays <op> {limit:secondary} once both arms settle." | writer: case_13, 17, 32, 33, 34, 636, 637 | the prompt for a case without segments contains no `{window:` example; re-measure the 37 samples |

### Corrected labels
None. The blind re-label confirms 23 of 24 dev labels outright. The 24th, case_638, differs only by an audience preference outside the rule, and its allocation is the same either way.

### True model limits (for your choice between larger local models and an API model)
| case | stage | what the model got right | what it got wrong |
|---|---|---|---|
| case_192 | vision (qwen2.5vl:7b) | It sees the blue clip on the runner's ear in every frame | It calls a three-quarter front view "side-on" |

This is the only one of 35 failures with clear, correct inputs. The other 34 have pipeline or prompt causes, which should be fixed and re-measured first. Only the failures that remain after that should decide between qwen3:14b / gemma3:12b and an API model.
