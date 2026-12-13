# Evaluation: one verdict per scored case

500 cases: PASS 500

PASS: every check passes and the agent's own plan was accepted. REVIEW: valid plan from a fallback. FAIL: a hard check failed. Risk: HIGH for vision-gated decisions and split vision votes; MEDIUM for template-writer rows, unverifiable or contradicted claims and proposed tests with fit flags; LOW otherwise. Each verdict lists the checks by group (evidence, reasoning, decision) and the trace steps that produced the plan.

| verdict | HIGH | MEDIUM | LOW | total |
|---|---|---|---|---|
| PASS | 40 | 331 | 129 | 500 |

## Known limitations
- Vision false negatives: the vision step errs toward caution. When it approves no candidate, the money stays unallocated; the
  agent never funds a creative the vision step did not approve. Escalation (D89) retries such cases with denser evidence.
- case_75 is a borderline label (D77): three independent judgments say the artwork shows no team, project or key-level breakdown
  while the development label says the headline text establishes it; no prompt was tuned for this single case.
- The critic (refine) is off by default (D85): measured on the 500 it fixed one infrastructure fallback and turned case_409 wrong.
- A stronger vision model (claude-sonnet-5.5) could not be measured to completion (OpenRouter HTTP 402 under load, D82).
- Cold reruns without the cache can differ in about 6% of compliance judgments (62/66 identical in a repeat); amounts and
  metrics never vary (deterministic engine).

## Verdicts

### case_36: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_09/scope_1379 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → decide_compliance: approved None → get_metrics → get_metrics → plan_allocation: OK; writer: template fallback; final row: agent.

### case_37: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_98/scope_655 $65, ad_98/scope_656 $35; unallocated $30. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_38: PASS (risk LOW)
Plan: ad_67/scope_329 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_41: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_147/scope_140 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_43: PASS (risk LOW)
Plan: ad_41/scope_333 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_44: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_1380 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_46: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_58/scope_1082 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_47: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_162/scope_177 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_48: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_160/scope_173 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_49: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_666 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'supported': 1} → get_compliance_evidence → get_metrics → get_metrics → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_50: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_01/scope_287 $47, ad_05/scope_288 $68; unallocated $51. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_52: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_71/scope_191 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_54: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_336 $150; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_55: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_47/scope_338 $60; unallocated $60. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_57: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_28/scope_1085 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_58: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_131/scope_241 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_59: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_101/scope_340 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_60: PASS (risk LOW)
Plan: ad_71/scope_343 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_61: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_64/scope_1087 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_64'] → plan_allocation: OK {'compliant_ads': ['ad_64']}; writer: model text; final row: agent.

### case_62: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_136/scope_675 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_63: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_28/scope_345 $131; unallocated $14. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_64: PASS (risk LOW)
Plan: ad_132/scope_1089 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_132'] → plan_allocation: OK {'compliant_ads': ['ad_132']}; writer: model text; final row: agent.

### case_65: PASS (risk LOW)
Plan: ad_58/scope_347 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_67: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_124/scope_349 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → decide_compliance: approved None → get_metrics → get_metrics → plan_allocation: OK; writer: template fallback; final row: agent.

### case_68: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_92/scope_1092 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_70: PASS (risk LOW)
Plan: ad_92/scope_351 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_71: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_200/scope_1094 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'supported': 1, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved ['ad_200'] → plan_allocation: OK {'compliant_ads': ['ad_200']}; writer: model text; final row: agent.

### case_72: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_85/scope_1097 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_73: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_135/scope_1100 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_74: PASS (risk LOW)
Plan: ad_127/scope_352 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_75: PASS (risk HIGH: vision-gated decision)
Plan: nothing; unallocated $130. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved []; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': []}; writer: model text; final row: agent.

### case_76: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_23/scope_353 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_77: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_158/scope_167 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_78: PASS (risk HIGH: vision-gated decision)
Plan: ad_219/scope_1104 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 2} → get_compliance_evidence → decide_compliance: approved ['ad_219'] → plan_allocation: OK {'compliant_ads': ['ad_219']}; writer: model text; final row: agent.

### case_80: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_178/scope_221 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_81: PASS (risk LOW)
Plan: ad_123/scope_355 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_82: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_135/scope_1381 $72, ad_136/scope_1382 $38; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: template fallback; final row: agent.

### case_83: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_76/scope_356 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_85: PASS (risk LOW)
Plan: ad_97/scope_213 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_86: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_208/scope_1106 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_208'] → plan_allocation: OK {'compliant_ads': ['ad_208']}; writer: model text; final row: agent.

### case_87: PASS (risk MEDIUM: template writer row)
Plan: ad_12/scope_360 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: template fallback; final row: agent.

### case_88: PASS (risk MEDIUM: template writer row, proposed test with fit flags)
Plan: ad_01/scope_289 $81, ad_05/scope_290 $68; unallocated $17. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: template fallback; final row: agent.

### case_89: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_33/scope_154 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_90: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_09/scope_683 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 1, 'supported': 1} → decide_compliance: approved None → get_metrics → plan_allocation: violations; violations ['judgment_not_needed: no creative rule applies here; pass com'] → plan_allocation: OK; writer: model text; final row: agent.

### case_91: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_58/scope_313 $83, ad_61/scope_314 $64; unallocated $27. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_93: PASS (risk HIGH: vision-gated decision)
Plan: ad_214/scope_1108 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 3} → get_compliance_evidence → decide_compliance: approved ['ad_214'] → plan_allocation: OK {'compliant_ads': ['ad_214']}; writer: model text; final row: agent.

### case_94: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_71/scope_692 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_99: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_67/scope_1111 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_100: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_127/scope_1383 $95, ad_128/scope_1384 $65; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: template fallback; final row: agent.

### case_101: PASS (risk HIGH: vision-gated decision)
Plan: ad_102/scope_1113 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved ['ad_102'] → plan_allocation: OK {'compliant_ads': ['ad_102']}; writer: model text; final row: agent.

### case_102: PASS (risk LOW)
Plan: ad_13/scope_361 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_103: PASS (risk HIGH: vision-gated decision)
Plan: ad_55/scope_1115 $108; unallocated $22. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved ['ad_55'] → get_metrics → plan_allocation: OK {'compliant_ads': ['ad_55']}; writer: model text; final row: agent.

### case_106: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_117/scope_1118 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_107: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_156/scope_160 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'supported': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_109: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_61/scope_366 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_111: PASS (risk LOW)
Plan: ad_140/scope_370 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_112: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_172/scope_204 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_113: PASS (risk MEDIUM: proposed test with fit flags)
Plan: ad_58/scope_311 $45, ad_61/scope_312 $64; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_114: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_81/scope_372 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_115: PASS (risk LOW)
Plan: ad_09/scope_704 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_116: PASS (risk LOW)
Plan: ad_72/scope_373 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_117: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_21/scope_706 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_118: PASS (risk LOW)
Plan: ad_38/scope_376 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_119: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_55/scope_377 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_121: PASS (risk MEDIUM: proposed test with fit flags)
Plan: ad_92/scope_319 $52, ad_93/scope_320 $70; unallocated $62. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_122: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_102/scope_325 $68, ad_101/scope_326 $71; unallocated $37. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → check_claims: {'unverifiable': 4, 'supported': 1, 'contradicted': 2} → plan_allocation: OK; writer: template fallback; final row: agent.

### case_123: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_176/scope_217 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_124: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_114/scope_381 $72; unallocated $73. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_126: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_199/scope_1120 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'supported': 1} → get_compliance_evidence → decide_compliance: approved ['ad_199'] → plan_allocation: OK {'compliant_ads': ['ad_199']}; writer: model text; final row: agent.

### case_127: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_196/scope_1122 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1, 'supported': 2} → get_compliance_evidence → decide_compliance: approved ['ad_196']; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': ['ad_196']}; writer: model text; final row: agent.

### case_128: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_09/scope_133 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_129: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_25/scope_383 $70; unallocated $70. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 2, 'supported': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: template fallback; final row: agent.

### case_131: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_09/scope_1125 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1, 'supported': 1} → decide_compliance: approved None → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_132: PASS (risk MEDIUM: template writer row)
Plan: ad_09/scope_1127 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_09'] → plan_allocation: OK {'compliant_ads': ['ad_09']}; writer: template fallback; final row: agent.

### case_133: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_54/scope_1130 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_134: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_148/scope_142 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_135: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_61/scope_384 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 1, 'unverifiable': 2} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: template fallback; final row: agent.

### case_138: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_21/scope_295 $58, ad_23/scope_296 $77; unallocated $46. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_139: PASS (risk LOW)
Plan: ad_42/scope_386 $80; unallocated $80. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_140: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_113/scope_1133 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_141: PASS (risk LOW)
Plan: ad_101/scope_387 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_142: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_127/scope_1136 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_143: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_113/scope_1385 $82, ad_114/scope_1386 $63; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_145: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_92/scope_389 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'contradicted': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_147: PASS (risk LOW)
Plan: ad_55/scope_391 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_148: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_47/scope_722 $60; unallocated $60. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_149: PASS (risk LOW)
Plan: ad_131/scope_393 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_150: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_723 $62, ad_51/scope_724 $35; unallocated $28. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_151: PASS (risk LOW)
Plan: ad_124/scope_394 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_152: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_33/scope_1139 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_153: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_54/scope_309 $80, ad_55/scope_310 $73; unallocated $43. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_155: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_398 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 3} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_156: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_09/scope_725 $62, ad_11/scope_726 $35; unallocated $28. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_157: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_98/scope_1141 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_98'] → plan_allocation: OK {'compliant_ads': ['ad_98']}; writer: model text; final row: agent.

### case_158: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_1387 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_160: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_21/scope_1144 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_161: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_92/scope_208 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_162: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_75/scope_1146 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved ['ad_75'] → plan_allocation: OK {'compliant_ads': ['ad_75']}; writer: model text; final row: agent.

### case_164: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_01/scope_400 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_165: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_135/scope_1388 $72, ad_136/scope_1389 $53; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'contradicted': 1, 'supported': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_166: PASS (risk LOW)
Plan: ad_179/scope_223 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_168: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_29/scope_404 $72; unallocated $73. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 2} → get_metrics → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_169: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_47/scope_733 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_170: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_107/scope_1149 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 4 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 4, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_171: PASS (risk LOW)
Plan: ad_68/scope_1151 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → decide_compliance: approved ['ad_68'] → plan_allocation: OK {'compliant_ads': ['ad_68']}; writer: model text; final row: agent.

### case_172: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_76/scope_406 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_173: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_68/scope_736 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_175: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_140/scope_742 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_176: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_1154 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_177: PASS (risk LOW)
Plan: ad_50/scope_408 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_178: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_46/scope_744 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_179: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_09/scope_409 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_180: PASS (risk LOW)
Plan: ad_50/scope_411 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_182: PASS (risk MEDIUM: proposed test with fit flags)
Plan: ad_54/scope_307 $60, ad_55/scope_308 $73; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_183: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_749 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_184: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_169/scope_196 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'supported': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_188: PASS (risk HIGH: vision-gated decision)
Plan: ad_34/scope_1156 $118; unallocated $32. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_34'] → plan_allocation: OK {'compliant_ads': ['ad_34']}; writer: template fallback; final row: agent.

### case_189: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_139/scope_415 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 2} → decide_compliance: approved None → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_190: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_102/scope_1159 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_191: PASS (risk LOW)
Plan: ad_118/scope_757 $75; unallocated $75. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_192: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_201/scope_1161 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_201'] → plan_allocation: OK {'compliant_ads': ['ad_201']}; writer: model text; final row: agent.

### case_193: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_102/scope_1164 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_195: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_127/scope_1390 $60, ad_128/scope_1391 $90; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_196: PASS (risk LOW)
Plan: ad_170/scope_198 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_197: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_76/scope_417 $142; unallocated $13. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_metrics → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_198: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_81/scope_1167 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_199: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_51/scope_419 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 1, 'unverifiable': 2} → get_metrics → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_200: PASS (risk LOW)
Plan: ad_81/scope_200 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_201: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_760 $80, ad_42/scope_761 $35; unallocated $45. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_202: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_09/scope_421 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_205: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_63/scope_1392 $85, ad_64/scope_1393 $55; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_207: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_131/scope_1394 $70, ad_132/scope_1395 $35; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 6, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_208: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_28/scope_766 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_209: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_55/scope_425 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_210: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_136/scope_427 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_211: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_51/scope_770 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_212: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_772 $77, ad_124/scope_773 $35; unallocated $43. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_213: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_58/scope_774 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_214: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_86/scope_778 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_215: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_82/scope_781 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_216: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_195/scope_1169 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → decide_compliance: approved ['ad_195'] → get_compliance_evidence → plan_allocation: OK {'compliant_ads': ['ad_195']}; writer: model text; final row: agent.

### case_217: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_131/scope_1172 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_218: PASS (risk LOW)
Plan: ad_81/scope_429 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_219: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_13/scope_137 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_221: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_139/scope_1396 $75, ad_140/scope_1397 $40; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_222: PASS (risk LOW)
Plan: ad_50/scope_171 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_224: PASS (risk LOW)
Plan: ad_97/scope_1398 $45, ad_98/scope_1399 $75; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_225: PASS (risk LOW)
Plan: ad_71/scope_432 $75; unallocated $75. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_226: PASS (risk LOW)
Plan: ad_76/scope_433 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_227: PASS (risk LOW)
Plan: ad_124/scope_435 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_228: PASS (risk HIGH: vision-gated decision)
Plan: ad_198/scope_1174 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → decide_compliance: approved ['ad_198'] → plan_allocation: OK {'compliant_ads': ['ad_198']}; writer: model text; final row: agent.

### case_229: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_21/scope_1177 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_231: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_25/scope_438 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_232: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_101/scope_440 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_233: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_28/scope_301 $96, ad_29/scope_302 $75; unallocated $44. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_234: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_114/scope_788 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_235: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_55/scope_442 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_236: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_13/scope_1179 $105; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_13']; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': ['ad_13']}; writer: template fallback; final row: agent.

### case_237: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_23/scope_1181 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_23'] → plan_allocation: OK {'compliant_ads': ['ad_23']}; writer: model text; final row: agent.

### case_238: PASS (risk LOW)
Plan: ad_97/scope_444 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_240: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_135/scope_1184 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_241: PASS (risk HIGH: vision-gated decision)
Plan: ad_211/scope_1186 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → decide_compliance: approved ['ad_211'] → plan_allocation: OK {'compliant_ads': ['ad_211']}; writer: model text; final row: agent.

### case_242: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_97/scope_1188 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → decide_compliance: approved ['ad_97'] → plan_allocation: OK {'compliant_ads': ['ad_97']}; writer: model text; final row: agent.

### case_243: PASS (risk LOW)
Plan: ad_123/scope_447 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_244: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_150/scope_146 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'supported': 1, 'unverifiable': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_245: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_33/scope_449 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_246: PASS (risk HIGH: vision-gated decision)
Plan: ad_206/scope_1190 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2, 'contradicted': 2, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_206'] → plan_allocation: OK {'compliant_ads': ['ad_206']}; writer: model text; final row: agent.

### case_247: PASS (risk LOW)
Plan: ad_132/scope_451 $107; unallocated $13. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_249: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_192/scope_792 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved ['ad_192'] → plan_allocation: OK {'compliant_ads': ['ad_192']}; writer: template fallback; final row: agent.

### case_250: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_161/scope_175 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_251: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_183/scope_235 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_253: PASS (risk LOW)
Plan: ad_67/scope_453 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_254: PASS (risk LOW)
Plan: ad_128/scope_454 $80; unallocated $80. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_255: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_61/scope_798 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_256: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_86/scope_800 $60, ad_86/scope_801 $35; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_257: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_63/scope_1192 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_63'] → plan_allocation: OK {'compliant_ads': ['ad_63']}; writer: model text; final row: agent.

### case_258: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_108/scope_802 $70, ad_108/scope_803 $35; unallocated $35. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_260: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_47/scope_457 $60; unallocated $60. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_261: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_05/scope_804 $60, ad_05/scope_805 $35; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_263: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_61/scope_459 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_264: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_24/scope_1400 $80, ad_25/scope_1401 $60; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2, 'unverifiable': 4} → plan_allocation: OK; writer: model text; final row: agent.

### case_265: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_33/scope_808 $75, ad_34/scope_809 $35; unallocated $40. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_266: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_54/scope_810 $65, ad_55/scope_811 $35; unallocated $30. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_267: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_47/scope_1194 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_47'] → plan_allocation: OK {'compliant_ads': ['ad_47']}; writer: model text; final row: agent.

### case_268: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_202/scope_1196 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_202'] → plan_allocation: OK {'compliant_ads': ['ad_202']}; writer: model text; final row: agent.

### case_270: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_102/scope_812 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'supported': 2} → get_compliance_evidence → get_metrics → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_272: PASS (risk LOW)
Plan: ad_11/scope_463 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_273: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_1199 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_274: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_01/scope_1202 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_275: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_76/scope_257 $130; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_276: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_46/scope_1204 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_46'] → plan_allocation: OK {'compliant_ads': ['ad_46']}; writer: model text; final row: agent.

### case_277: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_139/scope_1207 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_281: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_136/scope_469 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_282: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_34/scope_471 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 5, 'contradicted': 2} → get_compliance_evidence → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_283: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_1210 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_285: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_1213 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_287: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_1216 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_288: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_28/scope_1220 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_289: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_136/scope_822 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_290: PASS (risk LOW)
Plan: ad_128/scope_825 $80; unallocated $80. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_291: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_128/scope_475 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_293: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_13/scope_291 $60, ad_12/scope_292 $60; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 3, 'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_294: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_152/scope_150 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_295: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_01/scope_828 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_296: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_124/scope_1402 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_297: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_127/scope_831 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_298: PASS (risk MEDIUM: template writer row)
Plan: ad_34/scope_477 $75; unallocated $75. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: template fallback; final row: agent.

### case_299: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_135/scope_478 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_300: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_107/scope_1223 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1, 'supported': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_302: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_117/scope_229 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_303: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_33/scope_1225 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_33']; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': ['ad_33']}; writer: model text; final row: agent.

### case_304: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_124/scope_1227 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'supported': 1, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved ['ad_124']; verified twice: the two judgments disagreed; the critic decided → plan_allocation: OK {'compliant_ads': ['ad_124']}; writer: model text; final row: agent.

### case_305: PASS (risk HIGH: vision-gated decision)
Plan: ad_213/scope_1229 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_213'] → plan_allocation: OK {'compliant_ads': ['ad_213']}; writer: model text; final row: agent.

### case_306: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_63/scope_1232 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1, 'supported': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_307: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_42/scope_480 $151; unallocated $9. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → check_claims: {'unverifiable': 3} → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_308: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_131/scope_482 $112; unallocated $8. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_309: PASS (risk LOW)
Plan: ad_38/scope_484 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_311: PASS (risk LOW)
Plan: ad_132/scope_486 $60; unallocated $60. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_312: PASS (risk LOW)
Plan: ad_67/scope_838 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_313: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_81/scope_1403 $95, ad_82/scope_1404 $65; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_314: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_139/scope_1235 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_315: PASS (risk LOW)
Plan: ad_117/scope_487 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_316: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_25/scope_843 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_317: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_151/scope_148 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_318: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_154/scope_156 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_319: PASS (risk LOW)
Plan: ad_37/scope_1405 $92, ad_38/scope_1406 $63; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_320: PASS (risk LOW)
Plan: ad_117/scope_1407 $55, ad_118/scope_1408 $85; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_322: PASS (risk LOW)
Plan: ad_102/scope_488 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_323: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_05/scope_490 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_325: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_46/scope_1238 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_326: PASS (risk LOW)
Plan: ad_61/scope_1240 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_61'] → plan_allocation: OK {'compliant_ads': ['ad_61']}; writer: model text; final row: agent.

### case_327: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_86/scope_492 $60; unallocated $60. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_328: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_117/scope_1409 $90, ad_118/scope_1410 $60; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 4 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'contradicted': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_329: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_493 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_330: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_21/scope_848 $67, ad_23/scope_849 $35; unallocated $33. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_331: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_85/scope_1243 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_332: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_46/scope_1411 $70, ad_47/scope_1412 $35; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 6} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_333: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_1413 $85, ad_71/scope_1414 $50; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 6} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_334: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_23/scope_850 $67, ad_23/scope_851 $35; unallocated $33. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_335: PASS (risk LOW)
Plan: ad_34/scope_853 $75; unallocated $75. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_336: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_63/scope_1246 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_337: PASS (risk LOW)
Plan: ad_149/scope_144 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_339: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_498 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_340: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_113/scope_854 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_342: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_101/scope_860 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_343: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_82/scope_500 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_346: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_93/scope_504 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 4 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'supported': 1, 'contradicted': 4} → get_compliance_evidence → decide_compliance: approved None → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_347: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_155/scope_158 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_348: PASS (risk LOW)
Plan: ad_33/scope_506 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_349: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_25/scope_507 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_350: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_81/scope_1249 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_351: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_38/scope_865 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_352: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_28/scope_299 $69, ad_29/scope_300 $75; unallocated $71. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_353: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_107/scope_867 $70, ad_108/scope_868 $35; unallocated $35. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_354: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_54/scope_1252 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_355: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_187/scope_248 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'supported': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_358: PASS (risk LOW)
Plan: ad_140/scope_509 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_359: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_117/scope_1255 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_360: PASS (risk LOW)
Plan: ad_68/scope_511 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_361: PASS (risk LOW)
Plan: ad_85/scope_513 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_362: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_37/scope_874 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_364: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_1258 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_365: PASS (risk LOW)
Plan: ad_127/scope_877 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_366: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_29/scope_517 $72; unallocated $73. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_367: PASS (risk LOW)
Plan: ad_12/scope_880 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_370: PASS (risk LOW)
Plan: ad_42/scope_884 $80; unallocated $80. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_371: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_75/scope_1261 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_372: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_118/scope_886 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_374: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_33/scope_305 $88, ad_34/scope_306 $82; unallocated $37. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_375: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_113/scope_1415 $82, ad_114/scope_1416 $48; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 6} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_376: PASS (risk HIGH: vision-gated decision)
Plan: ad_205/scope_1263 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 1, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_205'] → plan_allocation: OK {'compliant_ads': ['ad_205']}; writer: model text; final row: agent.

### case_377: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_13/scope_1266 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_378: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_175/scope_215 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_379: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_207/scope_1268 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_207'] → plan_allocation: OK {'compliant_ads': ['ad_207']}; writer: model text; final row: agent.

### case_380: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_21/scope_521 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 2} → get_compliance_evidence → get_metrics → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_382: PASS (risk LOW)
Plan: ad_107/scope_525 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → decide_compliance: approved None → plan_allocation: OK {'zero_requirement_metric': 'live_mode_misrouting_rate'}; writer: model text; final row: agent.

### case_383: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_85/scope_1417 $70, ad_86/scope_1418 $50; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 6, 'supported': 2, 'contradicted': 3} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_384: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_92/scope_1271 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_385: PASS (risk LOW)
Plan: ad_98/scope_891 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_386: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_107/scope_1419 $80, ad_108/scope_1420 $60; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 4} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_387: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_81/scope_892 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_388: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_216/scope_1273 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved ['ad_216'] → plan_allocation: OK {'compliant_ads': ['ad_216']}; writer: model text; final row: agent.

### case_389: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_54/scope_527 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_390: PASS (risk LOW)
Plan: ad_118/scope_529 $75; unallocated $75. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_391: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_221/scope_1275 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_221'] → plan_allocation: OK {'compliant_ads': ['ad_221']}; writer: model text; final row: agent.

### case_392: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_24/scope_1421 $80, ad_25/scope_1422 $45; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 5, 'contradicted': 2, 'supported': 2} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_393: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_144/scope_129 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_394: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_193/scope_896 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → check_claims: {'unverifiable': 3, 'supported': 2, 'contradicted': 3} → decide_compliance: approved ['ad_193'] → plan_allocation: OK {'compliant_ads': ['ad_193']}; writer: model text; final row: agent.

### case_395: PASS (risk LOW)
Plan: ad_86/scope_530 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_396: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_46/scope_898 $60, ad_47/scope_899 $35; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_397: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_209/scope_1277 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_209'] → plan_allocation: OK {'compliant_ads': ['ad_209']}; writer: model text; final row: agent.

### case_398: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_135/scope_900 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_399: PASS (risk LOW)
Plan: ad_123/scope_233 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_400: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_46/scope_902 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_401: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_46/scope_1423 $70, ad_47/scope_1424 $50; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_402: PASS (risk LOW)
Plan: ad_67/scope_1425 $52, ad_68/scope_1426 $83; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_404: PASS (risk LOW)
Plan: ad_67/scope_1427 $87, ad_68/scope_1428 $58; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_406: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_114/scope_534 $72; unallocated $73. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_407: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_51/scope_1279 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_51'] → plan_allocation: OK {'compliant_ads': ['ad_51']}; writer: model text; final row: agent.

### case_408: PASS (risk LOW)
Plan: ad_114/scope_536 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_409: PASS (risk HIGH: vision-gated decision)
Plan: ad_212/scope_1281 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2, 'contradicted': 3, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved ['ad_212'] → plan_allocation: OK {'compliant_ads': ['ad_212']}; writer: model text; final row: agent.

### case_411: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_171/scope_202 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_412: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_146/scope_135 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_413: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_127/scope_1284 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_414: PASS (risk MEDIUM: proposed test with fit flags)
Plan: ad_92/scope_321 $73, ad_93/scope_322 $70; unallocated $41. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_415: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_166/scope_185 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_416: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_107/scope_1429 $80, ad_108/scope_1430 $45; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 3, 'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_417: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_24/scope_540 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_418: PASS (risk LOW)
Plan: ad_72/scope_542 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_419: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_01/scope_906 $60, ad_05/scope_907 $35; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_421: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_24/scope_546 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 3, 'supported': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_422: PASS (risk LOW)
Plan: ad_01/scope_547 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_423: PASS (risk LOW)
Plan: ad_64/scope_909 $70; unallocated $70. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_424: PASS (risk LOW)
Plan: ad_157/scope_165 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_425: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_97/scope_1287 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_426: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_21/scope_297 $58, ad_23/scope_298 $77; unallocated $46. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_427: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_185/scope_244 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_429: PASS (risk LOW)
Plan: nothing; unallocated $140. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved None → plan_allocation: violations {'zero_requirement_metric': 'live_mode_misrouting_rate'}; violations ['judgment_not_needed: no creative rule applies here; pass com'] → plan_allocation: OK {'zero_requirement_metric': 'live_mode_misrouting_rate'}; writer: model text; final row: agent.

### case_430: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_67/scope_913 $72, ad_68/scope_914 $35; unallocated $38. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_431: PASS (risk LOW)
Plan: ad_24/scope_550 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_432: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_23/scope_552 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_433: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_24/scope_253 $110; unallocated $30. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_434: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_64/scope_918 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_435: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_220/scope_1289 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_220'] → plan_allocation: OK {'compliant_ads': ['ad_220']}; writer: model text; final row: agent.

### case_436: PASS (risk LOW)
Plan: ad_68/scope_920 $72; unallocated $73. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_437: PASS (risk LOW)
Plan: ad_127/scope_237 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_438: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_163/scope_179 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_440: PASS (risk LOW)
Plan: ad_29/scope_556 $138; unallocated $7. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_441: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_47/scope_921 $60, ad_47/scope_922 $35; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_442: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_13/scope_293 $42, ad_12/scope_294 $58; unallocated $20. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 3, 'unverifiable': 2} → get_compliance_evidence → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_443: PASS (risk LOW)
Plan: ad_63/scope_923 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_444: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_85/scope_925 $60, ad_86/scope_926 $35; unallocated $25. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_446: PASS (risk MEDIUM: proposed test with fit flags)
Plan: ad_102/scope_323 $51, ad_101/scope_324 $71; unallocated $54. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_447: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_05/scope_930 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_448: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_97/scope_1292 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_449: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_173/scope_206 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 1, 'supported': 1} → get_compliance_evidence → decide_compliance: approved None → get_metrics → plan_allocation: violations; violations ['judgment_not_needed: no creative rule applies here; pass com'] → plan_allocation: OK; writer: model text; final row: agent.

### case_450: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_128/scope_933 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_451: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_1294 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → decide_compliance: approved ['ad_50'] → plan_allocation: OK {'compliant_ads': ['ad_50']}; writer: model text; final row: agent.

### case_452: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_1297 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved ['ad_72'] → plan_allocation: OK {'compliant_ads': ['ad_72']}; writer: model text; final row: agent.

### case_453: PASS (risk LOW)
Plan: ad_98/scope_558 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_454: PASS (risk HIGH: vision-gated decision)
Plan: ad_215/scope_1299 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'supported': 1} → get_compliance_evidence → decide_compliance: approved ['ad_215'] → plan_allocation: OK {'compliant_ads': ['ad_215']}; writer: model text; final row: agent.

### case_455: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_217/scope_1301 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'supported': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved ['ad_217'] → plan_allocation: OK {'compliant_ads': ['ad_217']}; writer: model text; final row: agent.

### case_456: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: nothing; unallocated $160. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved []; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': []}; writer: model text; final row: agent.

### case_457: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_167/scope_189 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_458: PASS (risk MEDIUM: template writer row)
Plan: ad_159/scope_169 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_459: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_24/scope_1306 $110; unallocated $30. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_460: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_935 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_461: PASS (risk LOW)
Plan: ad_97/scope_560 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_462: PASS (risk LOW)
Plan: ad_11/scope_939 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_463: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_92/scope_940 $62, ad_93/scope_941 $35; unallocated $28. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_464: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_11/scope_943 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_465: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_37/scope_1431 $57, ad_38/scope_1432 $88; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_466: PASS (risk LOW)
Plan: ad_11/scope_562 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_467: PASS (risk LOW)
Plan: ad_13/scope_945 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_468: PASS (risk LOW)
Plan: ad_123/scope_947 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_469: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_37/scope_1309 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_470: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: nothing; unallocated $135. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_471: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_153/scope_152 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_472: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_51/scope_949 $62, ad_51/scope_950 $35; unallocated $28. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_473: PASS (risk LOW)
Plan: ad_38/scope_952 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_474: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_182/scope_231 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 3, 'contradicted': 2, 'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_477: PASS (risk LOW)
Plan: ad_12/scope_568 $116; unallocated $14. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_479: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_181/scope_227 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_480: PASS (risk LOW)
Plan: ad_58/scope_955 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_481: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_107/scope_572 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_482: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_101/scope_574 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_483: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_67/scope_1312 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_484: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_63/scope_957 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_485: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_46/scope_1315 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_486: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_165/scope_183 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_487: PASS (risk LOW)
Plan: ad_05/scope_576 $60; unallocated $60. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_488: PASS (risk LOW)
Plan: ad_75/scope_961 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_490: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_75/scope_317 $85, ad_76/scope_318 $78; unallocated $41. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_491: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_132/scope_964 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_492: PASS (risk LOW)
Plan: ad_124/scope_967 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_494: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_09/scope_1318 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → plan_allocation: OK; writer: template fallback; final row: agent.

### case_495: PASS (risk LOW)
Plan: ad_131/scope_1433 $70, ad_132/scope_1434 $50; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_497: PASS (risk LOW)
Plan: ad_113/scope_581 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_498: PASS (risk LOW)
Plan: ad_68/scope_583 $72; unallocated $73. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_499: PASS (risk LOW)
Plan: ad_41/scope_970 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_500: PASS (risk LOW)
Plan: ad_139/scope_1435 $75, ad_140/scope_1436 $55; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_501: PASS (risk LOW)
Plan: ad_164/scope_181 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_502: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_01/scope_1321 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_503: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_186/scope_246 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1, 'unverifiable': 2} → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_505: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_117/scope_975 $75, ad_118/scope_976 $35; unallocated $40. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_507: PASS (risk LOW)
Plan: ad_37/scope_586 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_510: PASS (risk LOW)
Plan: ad_132/scope_590 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_512: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_11/scope_980 $62, ad_11/scope_981 $35; unallocated $28. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_513: PASS (risk HIGH: vision-gated decision)
Plan: nothing; unallocated $135. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 3, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_101'] → plan_allocation: OK {'compliant_ads': ['ad_101']}; writer: model text; final row: agent.

### case_514: PASS (risk LOW)
Plan: ad_93/scope_983 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_515: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_1437 $85, ad_71/scope_1438 $65; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_516: PASS (risk MEDIUM: template writer row)
Plan: ad_11/scope_1325 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_11'] → plan_allocation: OK {'compliant_ads': ['ad_11']}; writer: template fallback; final row: agent.

### case_517: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_33/scope_1328 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_518: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_127/scope_594 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_519: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_24/scope_984 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_520: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_13/scope_596 $123; unallocated $7. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_521: PASS (risk LOW)
Plan: ad_75/scope_598 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_522: PASS (risk LOW)
Plan: ad_93/scope_600 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_523: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_85/scope_1439 $70, ad_86/scope_1440 $35; unallocated $15. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → plan_allocation: OK; writer: model text; final row: agent.

### case_525: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_108/scope_601 $70; unallocated $70. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_526: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_97/scope_990 $65, ad_98/scope_991 $35; unallocated $30. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_528: PASS (risk LOW)
Plan: ad_174/scope_211 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_529: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_93/scope_994 $62, ad_93/scope_995 $35; unallocated $28. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_531: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_177/scope_219 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_532: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_11/scope_1441 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 1, 'contradicted': 2} → get_metrics → get_metrics → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_533: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_1442 $60, ad_42/scope_1443 $90; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 5 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'contradicted': 5, 'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_534: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_131/scope_1331 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_535: PASS (risk LOW)
Plan: ad_63/scope_605 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_536: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_204/scope_1333 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2, 'contradicted': 3, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_204']; verified twice: the two judgments disagreed; the critic decided → plan_allocation: OK {'compliant_ads': ['ad_204']}; writer: model text; final row: agent.

### case_537: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_55/scope_996 $65, ad_55/scope_997 $35; unallocated $30. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_538: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_23/scope_999 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'supported': 2, 'contradicted': 2} → get_compliance_evidence → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_539: PASS (risk LOW)
Plan: ad_143/scope_127 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_541: PASS (risk LOW)
Plan: ad_139/scope_250 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 3} → get_compliance_evidence → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_542: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_108/scope_606 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_543: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_85/scope_1003 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_544: PASS (risk LOW)
Plan: ad_117/scope_1006 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_545: PASS (risk LOW)
Plan: ad_98/scope_608 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_546: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_29/scope_1008 $72, ad_29/scope_1009 $35; unallocated $38. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_547: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_124/scope_1011 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_548: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_113/scope_609 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_550: PASS (risk LOW)
Plan: ad_145/scope_131 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_551: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_136/scope_613 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_552: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_63/scope_1013 $70, ad_64/scope_1014 $35; unallocated $35. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_553: PASS (risk LOW)
Plan: ad_139/scope_615 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_554: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_114/scope_617 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_555: PASS (risk MEDIUM: template writer row)
Plan: ad_64/scope_619 $70; unallocated $70. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: template fallback; final row: agent.

### case_556: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_28/scope_1015 $72, ad_29/scope_1016 $35; unallocated $38. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_557: PASS (risk LOW)
Plan: ad_51/scope_1018 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_559: PASS (risk LOW)
Plan: ad_51/scope_622 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_561: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_67/scope_187 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_562: PASS (risk LOW)
Plan: ad_54/scope_623 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_565: PASS (risk LOW)
Plan: ad_184/scope_239 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: no claims → plan_allocation: OK; writer: model text; final row: agent.

### case_567: PASS (risk LOW)
Plan: ad_37/scope_1025 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_568: PASS (risk LOW)
Plan: ad_09/scope_627 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_569: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_51/scope_1444 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_570: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_12/scope_1335 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved ['ad_12'] → plan_allocation: OK {'compliant_ads': ['ad_12']}; writer: model text; final row: agent.

### case_571: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_23/scope_628 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_572: PASS (risk LOW)
Plan: ad_131/scope_1337 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → decide_compliance: approved ['ad_131'] → plan_allocation: OK {'compliant_ads': ['ad_131']}; writer: model text; final row: agent.

### case_573: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_113/scope_1340 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_574: PASS (risk LOW)
Plan: ad_33/scope_1027 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_575: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_34/scope_1029 $75, ad_34/scope_1030 $35; unallocated $40. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_576: PASS (risk LOW)
Plan: ad_61/scope_1032 $67; unallocated $68. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_577: PASS (risk LOW)
Plan: ad_51/scope_630 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_578: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_108/scope_632 $70; unallocated $70. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_579: PASS (risk HIGH: vision-gated decision)
Plan: ad_210/scope_1342 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 3 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4, 'supported': 1, 'contradicted': 3} → get_compliance_evidence → decide_compliance: approved ['ad_210']; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': ['ad_210']}; writer: model text; final row: agent.

### case_580: PASS (risk LOW)
Plan: ad_82/scope_634 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_581: PASS (risk LOW)
Plan: ad_67/scope_1344 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → decide_compliance: approved ['ad_67'] → plan_allocation: OK {'compliant_ads': ['ad_67']}; writer: model text; final row: agent.

### case_582: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_72/scope_1347 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 1} → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_584: PASS (risk MEDIUM: template writer row)
Plan: ad_42/scope_1033 $80, ad_42/scope_1034 $35; unallocated $45. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: no claims → plan_allocation: OK; writer: template fallback; final row: agent.

### case_585: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_118/scope_1035 $75, ad_118/scope_1036 $35; unallocated $40. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: template fallback; final row: agent.

### case_586: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_75/scope_638 $139; unallocated $16. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_587: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_58/scope_1351 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_588: PASS (risk HIGH: vision-gated decision)
Plan: ad_218/scope_1353 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_218'] → plan_allocation: OK {'compliant_ads': ['ad_218']}; writer: model text; final row: agent.

### case_589: PASS (risk LOW)
Plan: ad_50/scope_1037 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_590: PASS (risk LOW)
Plan: ad_131/scope_640 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_591: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_124/scope_1039 $77, ad_124/scope_1040 $35; unallocated $43. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_592: PASS (risk MEDIUM: template writer row, proposed test with fit flags)
Plan: ad_75/scope_315 $69, ad_76/scope_316 $78; unallocated $57. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_593: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_139/scope_1041 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_595: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_71/scope_1355 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_71'] → plan_allocation: OK {'compliant_ads': ['ad_71']}; writer: model text; final row: agent.

### case_596: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_162 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_597: PASS (risk LOW)
Plan: ad_11/scope_642 $62; unallocated $63. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_598: PASS (risk MEDIUM: unverifiable or contradicted claims, proposed test with fit flags)
Plan: ad_33/scope_303 $60, ad_34/scope_304 $82; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 5 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → plan_allocation: OK; writer: model text; final row: agent.

### case_599: PASS (risk LOW)
Plan: ad_58/scope_1358 $135; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → decide_compliance: approved ['ad_58'] → plan_allocation: OK {'compliant_ads': ['ad_58']}; writer: model text; final row: agent.

### case_600: PASS (risk MEDIUM: template writer row)
Plan: ad_63/scope_1445 $50, ad_64/scope_1446 $80; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_601: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_13/scope_1361 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_602: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_131/scope_1047 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_603: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_67/scope_1050 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_604: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_71/scope_644 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_605: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_68/scope_1053 $72, ad_68/scope_1054 $35; unallocated $38. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_606: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_50/scope_1364 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2} → plan_allocation: OK; writer: model text; final row: agent.

### case_607: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_37/scope_1367 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 2} → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_608: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_29/scope_1056 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_609: PASS (risk LOW)
Plan: ad_140/scope_646 $65; unallocated $65. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_610: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_123/scope_1369 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → decide_compliance: approved ['ad_123'] → plan_allocation: OK {'compliant_ads': ['ad_123']}; writer: model text; final row: agent.

### case_611: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_135/scope_1058 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_612: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_197/scope_1371 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 2, 'supported': 2, 'contradicted': 1} → get_compliance_evidence → decide_compliance: approved ['ad_197']; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': ['ad_197']}; writer: model text; final row: agent.

### case_613: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_180/scope_225 $145; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → plan_allocation: OK; writer: model text; final row: agent.

### case_614: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: nothing; unallocated $135. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved []; verified twice: the two judgments disagreed; the critic decided → plan_allocation: OK {'compliant_ads': []}; writer: model text; final row: agent.

### case_617: PASS (risk LOW)
Plan: ad_92/scope_1066 $125; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_618: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_41/scope_1447 $95, ad_42/scope_1448 $65; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 4 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'contradicted': 4, 'supported': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_619: PASS (risk LOW)
Plan: ad_82/scope_647 $80; unallocated $80. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_620: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_64/scope_1068 $70, ad_64/scope_1069 $35; unallocated $35. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → get_metrics → get_metrics → get_metrics → plan_allocation: OK; writer: model text; final row: agent.

### case_621: PASS (risk LOW)
Plan: ad_85/scope_648 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_622: PASS (risk LOW)
Plan: ad_97/scope_1070 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_624: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_117/scope_1074 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_625: PASS (risk HIGH: vision-gated decision)
Plan: ad_76/scope_1375 $128; unallocated $27. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → decide_compliance: approved ['ad_76']; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': ['ad_76']}; writer: model text; final row: agent.

### case_626: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_81/scope_649 $160; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_627: PASS (risk HIGH: vision-gated decision, split or uncertain vision votes)
Plan: ad_203/scope_1377 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 3, 'contradicted': 2} → get_compliance_evidence → decide_compliance: approved ['ad_203'] → plan_allocation: OK {'compliant_ads': ['ad_203']}; writer: model text; final row: agent.

### case_628: PASS (risk MEDIUM: template writer row)
Plan: ad_81/scope_1449 $60, ad_82/scope_1450 $90; unallocated $10. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_629: PASS (risk LOW)
Plan: ad_76/scope_1078 $77; unallocated $78. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_631: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_97/scope_1451 $80, ad_98/scope_1452 $50; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 4} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_632: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_168/scope_194 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 1, 'unverifiable': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: model text; final row: agent.

### case_634: PASS (risk MEDIUM: template writer row)
Plan: ad_37/scope_653 $155; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: template fallback; final row: agent.

### case_635: PASS (risk LOW)
Plan: ad_139/scope_654 $130; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. no claim check in the trace; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → plan_allocation: OK; writer: model text; final row: agent.

### case_638: PASS (risk HIGH: vision-gated decision)
Plan: ad_188/scope_1453 $150; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'supported': 1} → get_compliance_evidence → decide_compliance: approved ['ad_71', 'ad_188'] → plan_allocation: OK {'compliant_ads': ['ad_71', 'ad_188']}; writer: model text; final row: agent.

### case_639: PASS (risk HIGH: vision-gated decision)
Plan: nothing; unallocated $150. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'contradicted': 2, 'unverifiable': 2} → get_compliance_evidence → decide_compliance: approved []; verified twice: confirmed: no ad complies → plan_allocation: OK {'compliant_ads': []}; writer: model text; final row: agent.

### case_640: PASS (risk LOW)
Plan: ad_189/scope_1458 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'supported': 2} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.

### case_641: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_190/scope_1460 $120; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 1 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 1, 'contradicted': 1} → get_compliance_evidence → decide_compliance: approved None → plan_allocation: OK; writer: template fallback; final row: agent.

### case_642: PASS (risk MEDIUM: template writer row, unverifiable or contradicted claims)
Plan: ad_191/scope_1462 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 2 contradicted claim(s); none may back a funded pair; template text (writer fallback)
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'supported': 1, 'contradicted': 2} → get_compliance_evidence → plan_allocation: OK; writer: template fallback; final row: agent.

### case_643: PASS (risk MEDIUM: unverifiable or contradicted claims)
Plan: ad_107/scope_1464 $140; unallocated $0. Agent-led plan.
- Evidence: 3 checks pass
- Reasoning: 4 checks pass. 0 contradicted claim(s); none may back a funded pair; model text passed the verifier
- Decision: 6 checks pass. row used: agent
- Steps: extract_spec → check_claims: {'unverifiable': 3, 'supported': 1} → get_compliance_evidence → plan_allocation: OK; writer: model text; final row: agent.
