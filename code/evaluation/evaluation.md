# Evaluation report

Run evaluated: `20261212T153629Z-nollm-scored` (no-llm mode, 500 scored cases). Every verdict below is computed from the case trace (`traces/<case_id>.json`) and the raw dataset.

## How the evaluator works

- **Evidence**: the campaign brief and case scopes were retrieved and performance was queried (tool-call log); every cited id exists and was published by `as_of`; no tool returned a report published after the cutoff; every metric row's outcome and secondary report is cited.
- **Reasoning**: each decision-metric row is recomputed independently from the raw reports (latest snapshot visible at `as_of`, pooled per ad and scope) and compared field by field; numbers in comparison findings and in the rationale must trace to the evidence pack; analyzed comparisons must use recorded, visible arms; test cost and feasibility are recomputed; creative timestamps must match the cited video segment.
- **Decision**: only eligible scopes and campaign ads are funded, in whole dollars, within ad, scope and shared caps and the budget; every funded option has settled outcomes and a settled secondary rate inside the limit; the greedy order is consistent with the objective; block and reservation requests book complete signed amounts within the stated maximum.
- **Judge**: an LLM reads the question, the computed facts and the written plan and scores 1-5 whether the text answers every part of the question and stays supported by the facts.
- **Verdict**: FAIL if any hard check fails (E1-E3, R1, R2 visibility, R4, D1-D5); WARN for soft issues (uncited report, untraced number, room left unexplained, fallback text, unverifiable creative gate, judge score <= 2); PASS otherwise.

## Summary

| Verdict | Cases |
|---|---|
| PASS | 500 |
| WARN | 0 |
| FAIL | 0 |

## Calibration on the 37 worked samples

The same agent code was run on `sample_marketing_requests.csv` and compared with `sample_output.csv`.

| Measure | Result |
|---|---|
| Allocations exactly equal | 37/37 |
| Unallocated budget equal | 37/37 |
| Decision-metric option set equal | 37/37 |
| Metric rows equal (value, status, limit check) | 270/270 |
| Evidence-ref recall (golden ids we also cite) | 0.916 |
| Comparisons present exactly when the worked plan has them | 30/37 |
| Creative recommendations present exactly when the worked plan has them | 30/37 |

## Verdict per case

### case_36: PASS

- Decision: nothing funded; $125 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_09@scope_1379 (primary result unavailable at the cutoff); ad_11@scope_1379 (primary result unavailable at the cutoff)

### case_37: PASS

- Decision: ad_98@scope_655, ad_98@scope_656; $30 of $130 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_98@scope_655: +$65 (stopped by scope room); $65 left; ad_97@scope_655: no room (scope room exhausted); ad_98@scope_656: +$35 (stopped by scope room); $30 left

### case_38: PASS

- Decision: ad_67@scope_329; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_329: +$145 (stopped by budget); $0 left; ad_68@scope_329: no room (budget exhausted)

### case_41: PASS

- Decision: ad_147@scope_140; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_147@scope_140: +$135 (stopped by budget); $0 left; ad_21@scope_140: no room (budget exhausted)

### case_43: PASS

- Decision: ad_41@scope_333; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_41@scope_333: +$160 (stopped by budget); $0 left; ad_42@scope_333: no room (budget exhausted)

### case_44: PASS

- Decision: nothing funded; $125 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_50@scope_1380 (primary result unavailable at the cutoff); ad_51@scope_1380 (primary result unavailable at the cutoff)

### case_46: PASS

- Decision: ad_58@scope_1082; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_58@scope_1082: +$135 (stopped by budget); $0 left; ad_61@scope_1082: no room (budget exhausted)

### case_47: PASS

- Decision: ad_162@scope_177; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_162@scope_177: +$135 (stopped by budget); $0 left; ad_58@scope_177: no room (budget exhausted)

### case_48: PASS

- Decision: ad_160@scope_173; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_160@scope_173: +$130 (stopped by budget); $0 left; ad_54@scope_173: no room (budget exhausted)

### case_49: PASS

- Decision: ad_72@scope_666; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_666: +$150 (stopped by budget); $0 left; ad_71@scope_668: no room (budget exhausted)

### case_50: PASS

- Decision: ad_01@scope_287, ad_05@scope_288; $51 of $166 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_01@scope_287: +$47 (stopped by ad cap); $119 left; ad_05@scope_288: +$68 (stopped by scope room); $51 left
- Step: excluded: ad_05@scope_287 (kit_eligibility_rejection_rate 14.29% misses the <= 12% limit)

### case_52: PASS

- Decision: ad_71@scope_191; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_71@scope_191: +$150 (stopped by budget); $0 left; ad_167@scope_191: no room (budget exhausted)

### case_54: PASS

- Decision: ad_41@scope_336, ad_42@scope_336; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_42@scope_336: +$71 (stopped by ad cap); $89 left; ad_41@scope_336: +$89 (stopped by budget); $0 left

### case_55: PASS

- Decision: ad_47@scope_338; $60 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_47@scope_338: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_338 (primary result unavailable at the cutoff)

### case_57: PASS

- Decision: ad_28@scope_1085; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_28@scope_1085: +$145 (stopped by budget); $0 left; ad_29@scope_1085: no room (budget exhausted)

### case_58: PASS

- Decision: ad_131@scope_241; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_241: +$120 (stopped by budget); $0 left
- Step: excluded: ad_184@scope_241 (primary result pending at the cutoff)

### case_59: PASS

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_101@scope_340 (primary result unavailable at the cutoff); ad_102@scope_340 (primary result unavailable at the cutoff)

### case_60: PASS

- Decision: ad_71@scope_343; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_71@scope_343: +$150 (stopped by budget); $0 left
- Step: excluded: ad_72@scope_342 (invalid_campaign_code_rate 11.0% misses the <= 10% limit)

### case_61: PASS

- Decision: ad_63@scope_1087; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_63@scope_1087: +$140 (stopped by budget); $0 left; ad_64@scope_1087: no room (budget exhausted)

### case_62: PASS

- Decision: ad_136@scope_675; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_136@scope_675: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_135@scope_674 (zero spend cap (ad-limit_138))

### case_63: PASS

- Decision: ad_28@scope_345, ad_29@scope_345; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_29@scope_345: +$62 (stopped by ad cap); $83 left; ad_28@scope_345: +$83 (stopped by budget); $0 left

### case_64: PASS

- Decision: ad_131@scope_1089; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_1089: +$120 (stopped by budget); $0 left; ad_132@scope_1089: no room (budget exhausted)

### case_65: PASS

- Decision: ad_58@scope_347; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_58@scope_347: +$135 (stopped by budget); $0 left; ad_61@scope_347: no room (budget exhausted)

### case_67: PASS

- Decision: ad_124@scope_349; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_124@scope_349: +$155 (stopped by budget); $0 left; ad_123@scope_349: no room (budget exhausted)

### case_68: PASS

- Decision: ad_92@scope_1092; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_92@scope_1092: +$125 (stopped by budget); $0 left; ad_93@scope_1092: no room (budget exhausted)

### case_70: PASS

- Decision: ad_92@scope_351; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_92@scope_351: +$125 (stopped by budget); $0 left; ad_93@scope_351: no room (budget exhausted)

### case_71: PASS

- Decision: ad_201@scope_1094; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_201@scope_1094: +$150 (stopped by budget); $0 left; ad_200@scope_1094: no room (budget exhausted)

### case_72: PASS

- Decision: ad_85@scope_1097; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_85@scope_1097: +$120 (stopped by budget); $0 left; ad_86@scope_1097: no room (budget exhausted)

### case_73: PASS

- Decision: ad_135@scope_1100; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_135@scope_1100: +$125 (stopped by budget); $0 left; ad_136@scope_1100: no room (budget exhausted)

### case_74: PASS

- Decision: ad_127@scope_352; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_127@scope_352: +$160 (stopped by budget); $0 left; ad_128@scope_352: no room (budget exhausted)

### case_75: PASS

- Decision: ad_54@scope_1102; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_54@scope_1102: +$130 (stopped by budget); $0 left; ad_55@scope_1102: no room (budget exhausted)

### case_76: PASS

- Decision: ad_23@scope_353; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_23@scope_353: +$135 (stopped by budget); $0 left
- Step: excluded: ad_21@scope_353 (approved_poster_share_of_qr_entries 83.33% misses the >= 88% limit)

### case_77: PASS

- Decision: ad_158@scope_167; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_158@scope_167: +$120 (stopped by budget); $0 left; ad_46@scope_167: no room (budget exhausted)

### case_78: PASS

- Decision: ad_219@scope_1104; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_219@scope_1104: +$125 (stopped by budget); $0 left; ad_218@scope_1104: no room (budget exhausted)

### case_80: PASS

- Decision: ad_178@scope_221; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_178@scope_221: +$140 (stopped by budget); $0 left; ad_107@scope_221: no room (budget exhausted)

### case_81: PASS

- Decision: ad_123@scope_355; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_355: +$155 (stopped by budget); $0 left; ad_124@scope_355: no room (budget exhausted)

### case_82: PASS

- Decision: ad_135@scope_1381, ad_136@scope_1382; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_135@scope_1381: +$72 (stopped by ad cap); $53 left; ad_136@scope_1382: +$53 (stopped by budget); $0 left

### case_83: PASS

- Decision: ad_76@scope_356; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_76@scope_356: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_75@scope_356 (primary result pending at the cutoff)

### case_85: PASS

- Decision: ad_97@scope_213; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_213: +$130 (stopped by budget); $0 left
- Step: excluded: ad_174@scope_213 (seven_day_uninstall_rate pending at the cutoff)

### case_86: PASS

- Decision: ad_208@scope_1106; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_208@scope_1106: +$160 (stopped by budget); $0 left; ad_209@scope_1106: no room (budget exhausted)

### case_87: PASS

- Decision: ad_12@scope_360; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_12@scope_360: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_13@scope_360 (primary result pending at the cutoff)

### case_88: PASS

- Decision: ad_01@scope_289, ad_05@scope_290; $17 of $166 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_01@scope_289: +$81 (stopped by ad cap); $85 left; ad_05@scope_290: +$68 (stopped by scope room); $17 left
- Step: excluded: ad_05@scope_289 (kit_eligibility_rejection_rate 14.29% misses the <= 12% limit)

### case_89: PASS

- Decision: ad_33@scope_154; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_33@scope_154: +$150 (stopped by budget); $0 left
- Step: excluded: ad_153@scope_154 (eligible_case_return_rate pending at the cutoff)

### case_90: PASS

- Decision: ad_09@scope_683; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_683: +$125 (stopped by budget); $0 left; ad_11@scope_683: no room (budget exhausted)

### case_91: PASS

- Decision: ad_58@scope_313, ad_61@scope_314; $27 of $174 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_58@scope_313: +$83 (stopped by ad cap); $91 left; ad_61@scope_314: +$64 (stopped by scope room); $27 left
- Step: excluded: ad_61@scope_313 (two_channel_publication_failure_rate 14.75% misses the <= 12% limit)

### case_93: PASS

- Decision: ad_215@scope_1108; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_215@scope_1108: +$155 (stopped by budget); $0 left; ad_214@scope_1108: no room (budget exhausted)

### case_94: PASS

- Decision: ad_71@scope_692; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_71@scope_692: +$150 (stopped by budget); $0 left; ad_72@scope_690: no room (budget exhausted)

### case_99: PASS

- Decision: ad_67@scope_1111; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_1111: +$145 (stopped by budget); $0 left; ad_68@scope_1111: no room (budget exhausted)

### case_100: PASS

- Decision: ad_127@scope_1383, ad_128@scope_1384; $0 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_127@scope_1383: +$95 (stopped by ad cap); $65 left; ad_128@scope_1384: +$65 (stopped by budget); $0 left
- Step: excluded: ad_129@scope_1383 (featured_bar_substitution_rate 15.38% misses the <= 10% limit)

### case_101: PASS

- Decision: ad_101@scope_1113; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_101@scope_1113: +$135 (stopped by budget); $0 left; ad_102@scope_1113: no room (budget exhausted)

### case_102: PASS

- Decision: ad_13@scope_361; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_13@scope_361: +$130 (stopped by budget); $0 left; ad_12@scope_361: no room (budget exhausted)

### case_103: PASS

- Decision: ad_54@scope_1115; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_54@scope_1115: +$130 (stopped by budget); $0 left; ad_55@scope_1115: no room (budget exhausted)

### case_106: PASS

- Decision: ad_117@scope_1118; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_117@scope_1118: +$150 (stopped by budget); $0 left; ad_118@scope_1118: no room (budget exhausted)

### case_107: PASS

- Decision: ad_156@scope_160; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_156@scope_160: +$160 (stopped by budget); $0 left; ad_41@scope_160: no room (budget exhausted)

### case_109: PASS

- Decision: ad_61@scope_366; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_61@scope_366: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_58@scope_366 (primary result unavailable at the cutoff)

### case_111: PASS

- Decision: ad_140@scope_370; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_140@scope_370: +$130 (stopped by budget); $0 left
- Step: excluded: ad_139@scope_370 (workflow_verification_failure_rate 13.0% misses the <= 12% limit)

### case_112: PASS

- Decision: ad_172@scope_204; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_172@scope_204: +$120 (stopped by budget); $0 left; ad_85@scope_204: no room (budget exhausted)

### case_113: PASS

- Decision: ad_58@scope_311, ad_61@scope_312; $65 of $174 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_58@scope_311: +$45 (stopped by ad cap); $129 left; ad_61@scope_312: +$64 (stopped by scope room); $65 left
- Step: excluded: ad_61@scope_311 (two_channel_publication_failure_rate 14.75% misses the <= 12% limit)

### case_114: PASS

- Decision: ad_81@scope_372; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_81@scope_372: +$160 (stopped by budget); $0 left; ad_82@scope_372: no room (budget exhausted)

### case_115: PASS

- Decision: ad_09@scope_704; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_09@scope_704: +$125 (stopped by budget); $0 left; ad_11@scope_705: no room (budget exhausted)

### case_116: PASS

- Decision: ad_72@scope_373; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_373: +$150 (stopped by budget); $0 left; ad_71@scope_374: no room (budget exhausted)

### case_117: PASS

- Decision: ad_21@scope_706; $0 of $135 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_21@scope_706: +$135 (stopped by budget); $0 left; ad_23@scope_706: no room (budget exhausted)
- Step: excluded: ad_21@scope_707 (zero scope spend cap); ad_23@scope_707 (zero scope spend cap)

### case_118: PASS

- Decision: ad_38@scope_376; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_38@scope_376: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_37@scope_376 (primary result pending at the cutoff)

### case_119: PASS

- Decision: ad_55@scope_377; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_55@scope_377: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_54@scope_377 (primary result unavailable at the cutoff)

### case_121: PASS

- Decision: ad_92@scope_319, ad_93@scope_320; $62 of $184 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_92@scope_319: +$52 (stopped by ad cap); $132 left; ad_93@scope_320: +$70 (stopped by scope room); $62 left
- Step: excluded: ad_93@scope_319 (eligible_air_monarch_iv_return_rate 13.11% misses the <= 10% limit)

### case_122: PASS

- Decision: ad_101@scope_326, ad_102@scope_325; $37 of $176 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_102@scope_325: +$68 (stopped by ad cap); $108 left; ad_101@scope_326: +$71 (stopped by scope room); $37 left
- Step: excluded: ad_101@scope_325 (paid_pickup_cancellation_rate 10.71% misses the <= 8% limit)

### case_123: PASS

- Decision: ad_176@scope_217; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_176@scope_217: +$135 (stopped by budget); $0 left; ad_102@scope_217: no room (budget exhausted)

### case_124: PASS

- Decision: ad_114@scope_381; $73 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_114@scope_381: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_113@scope_381 (primary result unavailable at the cutoff)

### case_126: PASS

- Decision: ad_199@scope_1120; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_199@scope_1120: +$145 (stopped by budget); $0 left; ad_198@scope_1120: no room (budget exhausted)

### case_127: PASS

- Decision: ad_197@scope_1122; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_197@scope_1122: +$145 (stopped by budget); $0 left; ad_196@scope_1122: no room (budget exhausted)

### case_128: PASS

- Decision: ad_09@scope_133; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_133: +$125 (stopped by budget); $0 left
- Step: excluded: ad_145@scope_133 (late_gift_fulfillment_rate pending at the cutoff)

### case_129: PASS

- Decision: ad_25@scope_383; $70 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_25@scope_383: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_24@scope_383 (primary result pending at the cutoff)

### case_131: PASS

- Decision: ad_09@scope_1125; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_1125: +$125 (stopped by budget); $0 left; ad_11@scope_1125: no room (budget exhausted)

### case_132: PASS

- Decision: ad_09@scope_1127; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_1127: +$125 (stopped by budget); $0 left; ad_11@scope_1127: no room (budget exhausted)

### case_133: PASS

- Decision: ad_54@scope_1130; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_54@scope_1130: +$130 (stopped by budget); $0 left; ad_55@scope_1130: no room (budget exhausted)

### case_134: PASS

- Decision: ad_148@scope_142; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_148@scope_142: +$135 (stopped by budget); $0 left; ad_21@scope_142: no room (budget exhausted)

### case_135: PASS

- Decision: ad_61@scope_384; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_61@scope_384: +$135 (stopped by budget); $0 left; ad_58@scope_384: no room (budget exhausted)

### case_138: PASS

- Decision: ad_21@scope_295, ad_23@scope_296; $46 of $181 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_21@scope_295: +$58 (stopped by ad cap); $123 left; ad_23@scope_296: +$77 (stopped by scope room); $46 left
- Step: excluded: ad_23@scope_295 (rejected_eligible_area_claim_rate 10.17% misses the <= 8% limit)

### case_139: PASS

- Decision: ad_42@scope_386; $80 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_42@scope_386: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_41@scope_386 (primary result pending at the cutoff)

### case_140: PASS

- Decision: ad_113@scope_1133; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_113@scope_1133: +$145 (stopped by budget); $0 left; ad_114@scope_1133: no room (budget exhausted)

### case_141: PASS

- Decision: ad_101@scope_387; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_101@scope_387: +$135 (stopped by budget); $0 left
- Step: excluded: ad_102@scope_387 (paid_pickup_cancellation_rate 9.0% misses the <= 8% limit)

### case_142: PASS

- Decision: ad_127@scope_1136; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_127@scope_1136: +$160 (stopped by budget); $0 left; ad_128@scope_1136: no room (budget exhausted)

### case_143: PASS

- Decision: ad_113@scope_1385, ad_114@scope_1386; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_113@scope_1385: +$82 (stopped by ad cap); $63 left; ad_114@scope_1386: +$63 (stopped by budget); $0 left

### case_145: PASS

- Decision: nothing funded; $125 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_92@scope_389 (primary result unavailable at the cutoff); ad_93@scope_389 (primary result unavailable at the cutoff)

### case_147: PASS

- Decision: ad_55@scope_391; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_55@scope_391: +$130 (stopped by budget); $0 left
- Step: excluded: ad_54@scope_391 (qualified_demo_no_show_rate 21.0% misses the <= 20% limit)

### case_148: PASS

- Decision: ad_47@scope_722; $60 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_47@scope_722: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_721 (zero spend cap (ad-limit_181))

### case_149: PASS

- Decision: ad_131@scope_393; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_393: +$120 (stopped by budget); $0 left; ad_132@scope_393: no room (budget exhausted)

### case_150: PASS

- Decision: ad_50@scope_723, ad_51@scope_724; $28 of $125 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_50@scope_723: +$62 (stopped by scope room); $63 left; ad_51@scope_723: no room (scope room exhausted); ad_51@scope_724: +$35 (stopped by scope room); $28 left

### case_151: PASS

- Decision: ad_124@scope_394; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_124@scope_394: +$155 (stopped by budget); $0 left
- Step: excluded: ad_123@scope_394 (coastal_collection_return_rate 9.0% misses the <= 8% limit)

### case_152: PASS

- Decision: ad_33@scope_1139; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_33@scope_1139: +$150 (stopped by budget); $0 left; ad_34@scope_1139: no room (budget exhausted)

### case_153: PASS

- Decision: ad_54@scope_309, ad_55@scope_310; $43 of $196 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_54@scope_309: +$80 (stopped by ad cap); $116 left; ad_55@scope_310: +$73 (stopped by scope room); $43 left
- Step: excluded: ad_55@scope_309 (qualified_demo_no_show_rate 23.33% misses the <= 20% limit)

### case_155: PASS

- Decision: ad_123@scope_398; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_398: +$155 (stopped by budget); $0 left; ad_124@scope_398: no room (budget exhausted)

### case_156: PASS

- Decision: ad_09@scope_725, ad_11@scope_726; $28 of $125 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_09@scope_725: +$62 (stopped by scope room); $63 left; ad_11@scope_725: no room (scope room exhausted); ad_11@scope_726: +$35 (stopped by scope room); $28 left

### case_157: PASS

- Decision: ad_97@scope_1141; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_1141: +$130 (stopped by budget); $0 left; ad_98@scope_1141: no room (budget exhausted)

### case_158: PASS

- Decision: nothing funded; $155 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_123@scope_1387 (primary result unavailable at the cutoff); ad_124@scope_1387 (primary result unavailable at the cutoff)

### case_160: PASS

- Decision: ad_21@scope_1144; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_21@scope_1144: +$135 (stopped by budget); $0 left; ad_23@scope_1144: no room (budget exhausted)

### case_161: PASS

- Decision: ad_92@scope_208; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_92@scope_208: +$125 (stopped by budget); $0 left
- Step: excluded: ad_173@scope_208 (eligible_air_monarch_iv_return_rate 10.46% misses the <= 10% limit)

### case_162: PASS

- Decision: ad_75@scope_1146; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_75@scope_1146: +$155 (stopped by budget); $0 left; ad_76@scope_1146: no room (budget exhausted)

### case_164: PASS

- Decision: ad_01@scope_400; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_01@scope_400: +$120 (stopped by budget); $0 left; ad_05@scope_400: no room (budget exhausted)

### case_165: PASS

- Decision: ad_135@scope_1388, ad_136@scope_1389; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_135@scope_1388: +$72 (stopped by ad cap); $53 left; ad_136@scope_1389: +$53 (stopped by budget); $0 left

### case_166: PASS

- Decision: ad_179@scope_223; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_179@scope_223: +$145 (stopped by budget); $0 left; ad_113@scope_223: no room (budget exhausted)

### case_168: PASS

- Decision: ad_29@scope_404; $73 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_29@scope_404: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_28@scope_404 (primary result unavailable at the cutoff)

### case_169: PASS

- Decision: ad_47@scope_733; $0 of $120 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_47@scope_733: +$120 (stopped by budget); $0 left; ad_46@scope_733: no room (budget exhausted)
- Step: excluded: ad_46@scope_732 (zero scope spend cap); ad_47@scope_732 (zero scope spend cap)

### case_170: PASS

- Decision: ad_107@scope_1149; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_107@scope_1149: +$140 (stopped by budget); $0 left; ad_108@scope_1149: no room (budget exhausted)

### case_171: PASS

- Decision: ad_67@scope_1151; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_1151: +$145 (stopped by budget); $0 left; ad_68@scope_1151: no room (budget exhausted)

### case_172: PASS

- Decision: ad_76@scope_406; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_76@scope_406: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_75@scope_406 (primary result unavailable at the cutoff)

### case_173: PASS

- Decision: ad_68@scope_736; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_68@scope_736: +$145 (stopped by budget); $0 left; ad_67@scope_736: no room (budget exhausted)

### case_175: PASS

- Decision: ad_140@scope_742; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_140@scope_742: +$130 (stopped by budget); $0 left; ad_139@scope_742: no room (budget exhausted)

### case_176: PASS

- Decision: ad_41@scope_1154; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_41@scope_1154: +$160 (stopped by budget); $0 left; ad_42@scope_1154: no room (budget exhausted)

### case_177: PASS

- Decision: ad_50@scope_408; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_408: +$125 (stopped by budget); $0 left; ad_51@scope_408: no room (budget exhausted)

### case_178: PASS

- Decision: ad_46@scope_744; $0 of $120 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_46@scope_744: +$120 (stopped by budget); $0 left; ad_47@scope_744: no room (budget exhausted)
- Step: excluded: ad_46@scope_745 (zero scope spend cap); ad_47@scope_745 (zero scope spend cap)

### case_179: PASS

- Decision: ad_09@scope_409; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_409: +$125 (stopped by budget); $0 left; ad_11@scope_409: no room (budget exhausted)

### case_180: PASS

- Decision: ad_50@scope_411; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_411: +$125 (stopped by budget); $0 left; ad_51@scope_411: no room (budget exhausted)

### case_182: PASS

- Decision: ad_54@scope_307, ad_55@scope_308; $63 of $196 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_54@scope_307: +$60 (stopped by ad cap); $136 left; ad_55@scope_308: +$73 (stopped by scope room); $63 left
- Step: excluded: ad_55@scope_307 (qualified_demo_no_show_rate 23.33% misses the <= 20% limit)

### case_183: PASS

- Decision: ad_50@scope_749; $0 of $125 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_50@scope_749: +$125 (stopped by budget); $0 left; ad_51@scope_749: no room (budget exhausted)
- Step: excluded: ad_50@scope_750 (zero scope spend cap); ad_51@scope_750 (zero scope spend cap)

### case_184: PASS

- Decision: ad_169@scope_196; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_169@scope_196: +$155 (stopped by budget); $0 left; ad_75@scope_196: no room (budget exhausted)

### case_188: PASS

- Decision: ad_33@scope_1156; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_33@scope_1156: +$150 (stopped by budget); $0 left; ad_34@scope_1156: no room (budget exhausted)

### case_189: PASS

- Decision: ad_139@scope_415; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_415: +$130 (stopped by budget); $0 left
- Step: excluded: ad_140@scope_415 (correct_practice_org_share_of_workflow_starts pending at the cutoff)

### case_190: PASS

- Decision: ad_102@scope_1159; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_102@scope_1159: +$135 (stopped by budget); $0 left; ad_101@scope_1159: no room (budget exhausted)

### case_191: PASS

- Decision: ad_118@scope_757; $75 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_118@scope_757: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_117@scope_756 (zero spend cap (ad-limit_201))

### case_192: PASS

- Decision: ad_201@scope_1161; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_201@scope_1161: +$150 (stopped by budget); $0 left; ad_200@scope_1161: no room (budget exhausted)

### case_193: PASS

- Decision: ad_102@scope_1164; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_102@scope_1164: +$135 (stopped by budget); $0 left; ad_101@scope_1164: no room (budget exhausted)

### case_195: PASS

- Decision: ad_127@scope_1390, ad_128@scope_1391; $10 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_127@scope_1390: +$60 (stopped by ad cap); $100 left; ad_128@scope_1391: +$90 (stopped by ad cap); $10 left
- Step: excluded: ad_129@scope_1390 (featured_bar_substitution_rate 15.38% misses the <= 10% limit)

### case_196: PASS

- Decision: ad_170@scope_198; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_170@scope_198: +$160 (stopped by budget); $0 left; ad_81@scope_198: no room (budget exhausted)

### case_197: PASS

- Decision: ad_75@scope_417, ad_76@scope_417; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_75@scope_417: +$69 (stopped by ad cap); $86 left; ad_76@scope_417: +$86 (stopped by budget); $0 left

### case_198: PASS

- Decision: ad_81@scope_1167; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_81@scope_1167: +$160 (stopped by budget); $0 left; ad_82@scope_1167: no room (budget exhausted)

### case_199: PASS

- Decision: ad_51@scope_419; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_51@scope_419: +$125 (stopped by budget); $0 left; ad_50@scope_419: no room (budget exhausted)

### case_200: PASS

- Decision: ad_81@scope_200; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_81@scope_200: +$160 (stopped by budget); $0 left
- Step: excluded: ad_170@scope_200 (substitution_rate pending at the cutoff)

### case_201: PASS

- Decision: ad_41@scope_760, ad_42@scope_761; $45 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_41@scope_760: +$80 (stopped by scope room); $80 left; ad_42@scope_760: no room (scope room exhausted); ad_42@scope_761: +$35 (stopped by scope room); $45 left

### case_202: PASS

- Decision: ad_09@scope_421; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_421: +$125 (stopped by budget); $0 left; ad_11@scope_421: no room (budget exhausted)

### case_205: PASS

- Decision: ad_63@scope_1392, ad_64@scope_1393; $0 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_63@scope_1392: +$85 (stopped by ad cap); $55 left; ad_64@scope_1393: +$55 (stopped by budget); $0 left
- Step: excluded: ad_164@scope_1392 (install_eligibility_rejection_rate 9.57% misses the <= 5% limit)

### case_207: PASS

- Decision: ad_131@scope_1394, ad_132@scope_1395; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_131@scope_1394: +$70 (stopped by ad cap); $50 left; ad_132@scope_1395: +$50 (stopped by budget); $0 left

### case_208: PASS

- Decision: ad_28@scope_766; $0 of $145 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_28@scope_766: +$145 (stopped by budget); $0 left; ad_29@scope_766: no room (budget exhausted)
- Step: excluded: ad_28@scope_767 (zero scope spend cap); ad_29@scope_767 (zero scope spend cap)

### case_209: PASS

- Decision: ad_55@scope_425; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_55@scope_425: +$130 (stopped by budget); $0 left
- Step: excluded: ad_54@scope_425 (target_company_share_of_booked_demos 77.5% misses the >= 80% limit)

### case_210: PASS

- Decision: ad_136@scope_427; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_136@scope_427: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_135@scope_427 (primary result pending at the cutoff)

### case_211: PASS

- Decision: ad_51@scope_770; $0 of $125 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_51@scope_770: +$125 (stopped by budget); $0 left; ad_50@scope_770: no room (budget exhausted)
- Step: excluded: ad_50@scope_769 (zero scope spend cap); ad_51@scope_769 (zero scope spend cap)

### case_212: PASS

- Decision: ad_123@scope_772, ad_124@scope_773; $43 of $155 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_123@scope_772: +$77 (stopped by scope room); $78 left; ad_124@scope_772: no room (scope room exhausted); ad_124@scope_773: +$35 (stopped by scope room); $43 left

### case_213: PASS

- Decision: ad_58@scope_774; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_58@scope_774: +$135 (stopped by budget); $0 left; ad_61@scope_774: no room (budget exhausted)

### case_214: PASS

- Decision: ad_86@scope_778; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_86@scope_778: +$120 (stopped by budget); $0 left; ad_85@scope_778: no room (budget exhausted)

### case_215: PASS

- Decision: ad_82@scope_781; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_82@scope_781: +$160 (stopped by budget); $0 left; ad_81@scope_781: no room (budget exhausted)

### case_216: PASS

- Decision: ad_195@scope_1169; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_195@scope_1169: +$160 (stopped by budget); $0 left; ad_194@scope_1169: no room (budget exhausted)

### case_217: PASS

- Decision: ad_131@scope_1172; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_1172: +$120 (stopped by budget); $0 left; ad_132@scope_1172: no room (budget exhausted)

### case_218: PASS

- Decision: ad_81@scope_429; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_81@scope_429: +$160 (stopped by budget); $0 left; ad_82@scope_429: no room (budget exhausted)

### case_219: PASS

- Decision: ad_13@scope_137; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_13@scope_137: +$130 (stopped by budget); $0 left; ad_146@scope_137: no room (budget exhausted)

### case_221: PASS

- Decision: ad_139@scope_1396, ad_140@scope_1397; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_139@scope_1396: +$75 (stopped by ad cap); $55 left; ad_140@scope_1397: +$55 (stopped by budget); $0 left

### case_222: PASS

- Decision: ad_50@scope_171; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_171: +$125 (stopped by budget); $0 left
- Step: excluded: ad_159@scope_171 (late_gift_delivery_rate pending at the cutoff)

### case_224: PASS

- Decision: ad_97@scope_1398, ad_98@scope_1399; $10 of $130 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_97@scope_1398: +$45 (stopped by ad cap); $85 left; ad_98@scope_1399: +$75 (stopped by ad cap); $10 left
- Step: excluded: ad_99@scope_1398 (seven_day_uninstall_rate 15.0% misses the <= 10% limit)

### case_225: PASS

- Decision: ad_71@scope_432; $75 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_71@scope_432: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_72@scope_431 (primary result pending at the cutoff)

### case_226: PASS

- Decision: ad_76@scope_433; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_76@scope_433: +$155 (stopped by budget); $0 left
- Step: excluded: ad_75@scope_433 (dealer_no_show_rate 19.0% misses the <= 18% limit)

### case_227: PASS

- Decision: ad_124@scope_435; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_124@scope_435: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_123@scope_435 (primary result pending at the cutoff)

### case_228: PASS

- Decision: ad_199@scope_1174; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_199@scope_1174: +$145 (stopped by budget); $0 left; ad_198@scope_1174: no room (budget exhausted)

### case_229: PASS

- Decision: ad_21@scope_1177; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_21@scope_1177: +$135 (stopped by budget); $0 left; ad_23@scope_1177: no room (budget exhausted)

### case_231: PASS

- Decision: ad_25@scope_438; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_25@scope_438: +$140 (stopped by budget); $0 left
- Step: excluded: ad_24@scope_438 (failed_guide_delivery_rate 9.0% misses the <= 8% limit)

### case_232: PASS

- Decision: ad_101@scope_440; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_101@scope_440: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_102@scope_440 (primary result pending at the cutoff)

### case_233: PASS

- Decision: ad_28@scope_301, ad_29@scope_302; $44 of $215 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_28@scope_301: +$96 (stopped by ad cap); $119 left; ad_29@scope_302: +$75 (stopped by scope room); $44 left
- Step: excluded: ad_29@scope_301 (number_transfer_failure_rate 13.11% misses the <= 10% limit)

### case_234: PASS

- Decision: ad_114@scope_788; $0 of $145 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_114@scope_788: +$145 (stopped by budget); $0 left; ad_113@scope_788: no room (budget exhausted)
- Step: excluded: ad_113@scope_787 (zero scope spend cap); ad_114@scope_787 (zero scope spend cap)

### case_235: PASS

- Decision: ad_55@scope_442; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_55@scope_442: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_54@scope_442 (primary result pending at the cutoff)

### case_236: PASS

- Decision: ad_12@scope_1179; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_12@scope_1179: +$130 (stopped by budget); $0 left; ad_13@scope_1179: no room (budget exhausted)

### case_237: PASS

- Decision: ad_21@scope_1181; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_21@scope_1181: +$135 (stopped by budget); $0 left; ad_23@scope_1181: no room (budget exhausted)

### case_238: PASS

- Decision: ad_97@scope_444; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_444: +$130 (stopped by budget); $0 left; ad_98@scope_444: no room (budget exhausted)

### case_240: PASS

- Decision: ad_135@scope_1184; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_135@scope_1184: +$125 (stopped by budget); $0 left; ad_136@scope_1184: no room (budget exhausted)

### case_241: PASS

- Decision: ad_210@scope_1186; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_210@scope_1186: +$140 (stopped by budget); $0 left; ad_211@scope_1186: no room (budget exhausted)

### case_242: PASS

- Decision: ad_97@scope_1188; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_1188: +$130 (stopped by budget); $0 left; ad_98@scope_1188: no room (budget exhausted)

### case_243: PASS

- Decision: ad_123@scope_447; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_447: +$155 (stopped by budget); $0 left; ad_124@scope_447: no room (budget exhausted)

### case_244: PASS

- Decision: ad_150@scope_146; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_150@scope_146: +$140 (stopped by budget); $0 left; ad_24@scope_146: no room (budget exhausted)

### case_245: PASS

- Decision: nothing funded; $150 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_33@scope_449 (primary result unavailable at the cutoff); ad_34@scope_449 (primary result unavailable at the cutoff)

### case_246: PASS

- Decision: ad_207@scope_1190; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_207@scope_1190: +$125 (stopped by budget); $0 left; ad_206@scope_1190: no room (budget exhausted)

### case_247: PASS

- Decision: ad_131@scope_451, ad_132@scope_451; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_451: +$53 (stopped by ad cap); $67 left; ad_132@scope_451: +$67 (stopped by budget); $0 left

### case_249: PASS

- Decision: ad_193@scope_792; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_193@scope_792: +$130 (stopped by budget); $0 left; ad_192@scope_792: no room (budget exhausted)

### case_250: PASS

- Decision: ad_161@scope_175; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_161@scope_175: +$130 (stopped by budget); $0 left; ad_54@scope_175: no room (budget exhausted)

### case_251: PASS

- Decision: ad_183@scope_235; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_183@scope_235: +$160 (stopped by budget); $0 left; ad_127@scope_235: no room (budget exhausted)

### case_253: PASS

- Decision: ad_67@scope_453; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_453: +$145 (stopped by budget); $0 left; ad_68@scope_453: no room (budget exhausted)

### case_254: PASS

- Decision: ad_128@scope_454; $80 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_128@scope_454: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_127@scope_454 (primary result pending at the cutoff)

### case_255: PASS

- Decision: ad_61@scope_798; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_61@scope_798: +$135 (stopped by budget); $0 left; ad_58@scope_798: no room (budget exhausted)

### case_256: PASS

- Decision: ad_86@scope_800, ad_86@scope_801; $25 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_86@scope_800: +$60 (stopped by scope room); $60 left; ad_85@scope_800: no room (scope room exhausted); ad_86@scope_801: +$35 (stopped by scope room); $25 left

### case_257: PASS

- Decision: ad_63@scope_1192; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_63@scope_1192: +$140 (stopped by budget); $0 left; ad_64@scope_1192: no room (budget exhausted)

### case_258: PASS

- Decision: ad_108@scope_802, ad_108@scope_803; $35 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_108@scope_802: +$70 (stopped by scope room); $70 left; ad_107@scope_802: no room (scope room exhausted); ad_108@scope_803: +$35 (stopped by scope room); $35 left

### case_260: PASS

- Decision: ad_47@scope_457; $60 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_47@scope_457: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_457 (primary result pending at the cutoff)

### case_261: PASS

- Decision: ad_05@scope_804, ad_05@scope_805; $25 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_05@scope_804: +$60 (stopped by scope room); $60 left; ad_01@scope_804: no room (scope room exhausted); ad_05@scope_805: +$35 (stopped by scope room); $25 left

### case_263: PASS

- Decision: ad_61@scope_459; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_61@scope_459: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_58@scope_459 (primary result pending at the cutoff)

### case_264: PASS

- Decision: ad_24@scope_1400, ad_25@scope_1401; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_24@scope_1400: +$80 (stopped by ad cap); $60 left; ad_25@scope_1401: +$60 (stopped by budget); $0 left

### case_265: PASS

- Decision: ad_33@scope_808, ad_34@scope_809; $40 of $150 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_33@scope_808: +$75 (stopped by scope room); $75 left; ad_34@scope_808: no room (scope room exhausted); ad_34@scope_809: +$35 (stopped by scope room); $40 left

### case_266: PASS

- Decision: ad_54@scope_810, ad_55@scope_811; $30 of $130 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_54@scope_810: +$65 (stopped by scope room); $65 left; ad_55@scope_810: no room (scope room exhausted); ad_55@scope_811: +$35 (stopped by scope room); $30 left

### case_267: PASS

- Decision: ad_46@scope_1194; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_46@scope_1194: +$120 (stopped by budget); $0 left; ad_47@scope_1194: no room (budget exhausted)

### case_268: PASS

- Decision: ad_203@scope_1196; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_203@scope_1196: +$130 (stopped by budget); $0 left; ad_202@scope_1196: no room (budget exhausted)

### case_270: PASS

- Decision: ad_102@scope_812; $0 of $135 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_102@scope_812: +$135 (stopped by budget); $0 left; ad_101@scope_812: no room (budget exhausted)
- Step: excluded: ad_101@scope_813 (zero scope spend cap); ad_102@scope_813 (zero scope spend cap)

### case_272: PASS

- Decision: ad_11@scope_463; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_11@scope_463: +$125 (stopped by budget); $0 left; ad_09@scope_463: no room (budget exhausted)

### case_273: PASS

- Decision: ad_50@scope_1199; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_1199: +$125 (stopped by budget); $0 left; ad_51@scope_1199: no room (budget exhausted)

### case_274: PASS

- Decision: ad_01@scope_1202; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_01@scope_1202: +$120 (stopped by budget); $0 left; ad_05@scope_1202: no room (budget exhausted)

### case_275: PASS

- Decision: ad_76@scope_257; $25 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_76@scope_257: +$130 (stopped by scope room); $25 left
- Step: excluded: ad_75@scope_257 (dealer_no_show_rate 33.33% misses the <= 18% limit)

### case_276: PASS

- Decision: ad_46@scope_1204; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_46@scope_1204: +$120 (stopped by budget); $0 left; ad_47@scope_1204: no room (budget exhausted)

### case_277: PASS

- Decision: ad_139@scope_1207; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_1207: +$130 (stopped by budget); $0 left; ad_140@scope_1207: no room (budget exhausted)

### case_281: PASS

- Decision: ad_136@scope_469; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_136@scope_469: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_135@scope_469 (primary result unavailable at the cutoff)

### case_282: PASS

- Decision: nothing funded; $150 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_33@scope_471 (primary result unavailable at the cutoff); ad_34@scope_471 (primary result unavailable at the cutoff)

### case_283: PASS

- Decision: ad_41@scope_1210; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_41@scope_1210: +$160 (stopped by budget); $0 left; ad_42@scope_1210: no room (budget exhausted)

### case_285: PASS

- Decision: ad_123@scope_1213; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_1213: +$155 (stopped by budget); $0 left; ad_124@scope_1213: no room (budget exhausted)

### case_287: PASS

- Decision: ad_72@scope_1216; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_1216: +$150 (stopped by budget); $0 left; ad_71@scope_1217: no room (budget exhausted)

### case_288: PASS

- Decision: ad_28@scope_1220; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_28@scope_1220: +$145 (stopped by budget); $0 left; ad_29@scope_1220: no room (budget exhausted)

### case_289: PASS

- Decision: ad_136@scope_822; $0 of $125 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_136@scope_822: +$125 (stopped by budget); $0 left; ad_135@scope_822: no room (budget exhausted)
- Step: excluded: ad_135@scope_821 (zero scope spend cap); ad_136@scope_821 (zero scope spend cap)

### case_290: PASS

- Decision: ad_128@scope_825; $80 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_128@scope_825: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_127@scope_824 (zero spend cap (ad-limit_253))

### case_291: PASS

- Decision: nothing funded; $160 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_127@scope_475 (primary result unavailable at the cutoff); ad_128@scope_475 (primary result unavailable at the cutoff)

### case_293: PASS

- Decision: ad_12@scope_292, ad_13@scope_291; $0 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_13@scope_291: +$62 (stopped by ad cap); $58 left; ad_12@scope_292: +$58 (stopped by budget); $0 left
- Step: excluded: ad_12@scope_291 (seven_day_uninstall_rate 12.07% misses the <= 10% limit)

### case_294: PASS

- Decision: ad_152@scope_150; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_152@scope_150: +$145 (stopped by budget); $0 left; ad_28@scope_150: no room (budget exhausted)

### case_295: PASS

- Decision: ad_01@scope_828; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_01@scope_828: +$120 (stopped by budget); $0 left; ad_05@scope_828: no room (budget exhausted)

### case_296: PASS

- Decision: nothing funded; $155 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_123@scope_1402 (primary result unavailable at the cutoff); ad_124@scope_1402 (primary result unavailable at the cutoff)

### case_297: PASS

- Decision: ad_127@scope_831; $0 of $160 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_127@scope_831: +$160 (stopped by budget); $0 left; ad_128@scope_831: no room (budget exhausted)
- Step: excluded: ad_127@scope_832 (zero scope spend cap); ad_128@scope_832 (zero scope spend cap)

### case_298: PASS

- Decision: ad_34@scope_477; $75 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_34@scope_477: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_33@scope_477 (primary result pending at the cutoff)

### case_299: PASS

- Decision: ad_135@scope_478; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_135@scope_478: +$125 (stopped by budget); $0 left; ad_136@scope_478: no room (budget exhausted)

### case_300: PASS

- Decision: ad_107@scope_1223; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_107@scope_1223: +$140 (stopped by budget); $0 left; ad_108@scope_1223: no room (budget exhausted)

### case_302: PASS

- Decision: ad_117@scope_229; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_117@scope_229: +$150 (stopped by budget); $0 left
- Step: excluded: ad_181@scope_229 (eligible_soundgear_clips_return_rate pending at the cutoff)

### case_303: PASS

- Decision: ad_33@scope_1225; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_33@scope_1225: +$150 (stopped by budget); $0 left; ad_34@scope_1225: no room (budget exhausted)

### case_304: PASS

- Decision: ad_123@scope_1227; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_1227: +$155 (stopped by budget); $0 left; ad_124@scope_1227: no room (budget exhausted)

### case_305: PASS

- Decision: ad_213@scope_1229; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_213@scope_1229: +$120 (stopped by budget); $0 left; ad_212@scope_1229: no room (budget exhausted)

### case_306: PASS

- Decision: ad_63@scope_1232; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_63@scope_1232: +$140 (stopped by budget); $0 left; ad_64@scope_1232: no room (budget exhausted)

### case_307: PASS

- Decision: ad_41@scope_480, ad_42@scope_480; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_41@scope_480: +$75 (stopped by ad cap); $85 left; ad_42@scope_480: +$85 (stopped by budget); $0 left

### case_308: PASS

- Decision: ad_131@scope_482, ad_132@scope_482; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_132@scope_482: +$55 (stopped by ad cap); $65 left; ad_131@scope_482: +$65 (stopped by budget); $0 left

### case_309: PASS

- Decision: ad_38@scope_484; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_38@scope_484: +$155 (stopped by budget); $0 left
- Step: excluded: ad_37@scope_484 (invalid_estimate_rate 9.0% misses the <= 8% limit)

### case_311: PASS

- Decision: ad_132@scope_486; $60 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_132@scope_486: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_131@scope_486 (primary result pending at the cutoff)

### case_312: PASS

- Decision: ad_67@scope_838; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_67@scope_838: +$145 (stopped by budget); $0 left; ad_68@scope_839: no room (budget exhausted)

### case_313: PASS

- Decision: ad_81@scope_1403, ad_82@scope_1404; $0 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_81@scope_1403: +$95 (stopped by ad cap); $65 left; ad_82@scope_1404: +$65 (stopped by budget); $0 left
- Step: excluded: ad_84@scope_1403 (substitution_rate 14.95% misses the <= 10% limit)

### case_314: PASS

- Decision: ad_139@scope_1235; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_1235: +$130 (stopped by budget); $0 left; ad_140@scope_1235: no room (budget exhausted)

### case_315: PASS

- Decision: ad_117@scope_487; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_117@scope_487: +$150 (stopped by budget); $0 left; ad_118@scope_487: no room (budget exhausted)

### case_316: PASS

- Decision: ad_25@scope_843; $0 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 3}
- Step: allocation: ad_25@scope_843: +$140 (stopped by budget); $0 left; ad_24@scope_841: no room (budget exhausted)
- Step: excluded: ad_24@scope_840 (zero scope spend cap)

### case_317: PASS

- Decision: ad_151@scope_148; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_151@scope_148: +$145 (stopped by budget); $0 left; ad_28@scope_148: no room (budget exhausted)

### case_318: PASS

- Decision: ad_154@scope_156; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_154@scope_156: +$155 (stopped by budget); $0 left; ad_37@scope_156: no room (budget exhausted)

### case_319: PASS

- Decision: ad_37@scope_1405, ad_38@scope_1406; $0 of $155 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_37@scope_1405: +$92 (stopped by ad cap); $63 left; ad_38@scope_1406: +$63 (stopped by budget); $0 left
- Step: excluded: ad_154@scope_1405 (invalid_estimate_rate 13.4% misses the <= 8% limit)

### case_320: PASS

- Decision: ad_117@scope_1407, ad_118@scope_1408; $10 of $150 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_117@scope_1407: +$55 (stopped by ad cap); $95 left; ad_118@scope_1408: +$85 (stopped by ad cap); $10 left
- Step: excluded: ad_121@scope_1407 (eligible_soundgear_clips_return_rate 14.94% misses the <= 10% limit)

### case_322: PASS

- Decision: ad_102@scope_488; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_102@scope_488: +$135 (stopped by budget); $0 left; ad_101@scope_488: no room (budget exhausted)

### case_323: PASS

- Decision: ad_01@scope_490; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_01@scope_490: +$120 (stopped by budget); $0 left; ad_05@scope_490: no room (budget exhausted)

### case_325: PASS

- Decision: ad_46@scope_1238; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_46@scope_1238: +$120 (stopped by budget); $0 left; ad_47@scope_1238: no room (budget exhausted)

### case_326: PASS

- Decision: ad_58@scope_1240; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_58@scope_1240: +$135 (stopped by budget); $0 left; ad_61@scope_1240: no room (budget exhausted)

### case_327: PASS

- Decision: ad_86@scope_492; $60 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_86@scope_492: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_85@scope_492 (primary result pending at the cutoff)

### case_328: PASS

- Decision: ad_117@scope_1409, ad_118@scope_1410; $0 of $150 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_117@scope_1409: +$90 (stopped by ad cap); $60 left; ad_118@scope_1410: +$60 (stopped by budget); $0 left
- Step: excluded: ad_121@scope_1409 (eligible_soundgear_clips_return_rate 14.94% misses the <= 10% limit)

### case_329: PASS

- Decision: ad_72@scope_493; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_493: +$150 (stopped by budget); $0 left; ad_71@scope_494: no room (budget exhausted)

### case_330: PASS

- Decision: ad_21@scope_848, ad_23@scope_849; $33 of $135 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_21@scope_848: +$67 (stopped by scope room); $68 left; ad_23@scope_848: no room (scope room exhausted); ad_23@scope_849: +$35 (stopped by scope room); $33 left

### case_331: PASS

- Decision: ad_85@scope_1243; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_85@scope_1243: +$120 (stopped by budget); $0 left; ad_86@scope_1243: no room (budget exhausted)

### case_332: PASS

- Decision: ad_46@scope_1411, ad_47@scope_1412; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_46@scope_1411: +$70 (stopped by ad cap); $50 left; ad_47@scope_1412: +$50 (stopped by budget); $0 left

### case_333: PASS

- Decision: ad_71@scope_1414, ad_72@scope_1413; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_1413: +$85 (stopped by ad cap); $65 left; ad_71@scope_1414: +$65 (stopped by budget); $0 left

### case_334: PASS

- Decision: ad_23@scope_850, ad_23@scope_851; $33 of $135 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_23@scope_850: +$67 (stopped by scope room); $68 left; ad_21@scope_850: no room (scope room exhausted); ad_23@scope_851: +$35 (stopped by scope room); $33 left

### case_335: PASS

- Decision: ad_34@scope_853; $75 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_34@scope_853: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_33@scope_852 (zero spend cap (ad-limit_283))

### case_336: PASS

- Decision: ad_63@scope_1246; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_63@scope_1246: +$140 (stopped by budget); $0 left; ad_64@scope_1246: no room (budget exhausted)

### case_337: PASS

- Decision: ad_149@scope_144; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_149@scope_144: +$140 (stopped by budget); $0 left; ad_24@scope_144: no room (budget exhausted)

### case_339: PASS

- Decision: ad_50@scope_498; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_498: +$125 (stopped by budget); $0 left; ad_51@scope_498: no room (budget exhausted)

### case_340: PASS

- Decision: ad_113@scope_854; $0 of $145 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_113@scope_854: +$145 (stopped by budget); $0 left; ad_114@scope_854: no room (budget exhausted)
- Step: excluded: ad_113@scope_855 (zero scope spend cap); ad_114@scope_855 (zero scope spend cap)

### case_342: PASS

- Decision: ad_101@scope_860; $0 of $135 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_101@scope_860: +$135 (stopped by budget); $0 left; ad_102@scope_860: no room (budget exhausted)
- Step: excluded: ad_101@scope_859 (zero scope spend cap); ad_102@scope_859 (zero scope spend cap)

### case_343: PASS

- Decision: nothing funded; $160 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_81@scope_500 (primary result unavailable at the cutoff); ad_82@scope_500 (primary result unavailable at the cutoff)

### case_346: PASS

- Decision: nothing funded; $125 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_92@scope_504 (primary result unavailable at the cutoff); ad_93@scope_504 (primary result unavailable at the cutoff)

### case_347: PASS

- Decision: ad_155@scope_158; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_155@scope_158: +$155 (stopped by budget); $0 left; ad_37@scope_158: no room (budget exhausted)

### case_348: PASS

- Decision: ad_33@scope_506; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_33@scope_506: +$150 (stopped by budget); $0 left; ad_34@scope_506: no room (budget exhausted)

### case_349: PASS

- Decision: ad_25@scope_507; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_25@scope_507: +$140 (stopped by budget); $0 left
- Step: excluded: ad_24@scope_507 (intended_audience_share_of_delivered_guides 77.5% misses the >= 80% limit)

### case_350: PASS

- Decision: ad_81@scope_1249; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_81@scope_1249: +$160 (stopped by budget); $0 left; ad_82@scope_1249: no room (budget exhausted)

### case_351: PASS

- Decision: ad_38@scope_865; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_38@scope_865: +$155 (stopped by budget); $0 left; ad_37@scope_865: no room (budget exhausted)

### case_352: PASS

- Decision: ad_28@scope_299, ad_29@scope_300; $71 of $215 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_28@scope_299: +$69 (stopped by ad cap); $146 left; ad_29@scope_300: +$75 (stopped by scope room); $71 left
- Step: excluded: ad_29@scope_299 (number_transfer_failure_rate 13.11% misses the <= 10% limit)

### case_353: PASS

- Decision: ad_107@scope_867, ad_108@scope_868; $35 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_107@scope_867: +$70 (stopped by scope room); $70 left; ad_108@scope_867: no room (scope room exhausted); ad_108@scope_868: +$35 (stopped by scope room); $35 left

### case_354: PASS

- Decision: ad_54@scope_1252; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_54@scope_1252: +$130 (stopped by budget); $0 left; ad_55@scope_1252: no room (budget exhausted)

### case_355: PASS

- Decision: ad_187@scope_248; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_187@scope_248: +$130 (stopped by budget); $0 left; ad_139@scope_248: no room (budget exhausted)

### case_358: PASS

- Decision: ad_140@scope_509; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_140@scope_509: +$130 (stopped by budget); $0 left
- Step: excluded: ad_139@scope_509 (correct_practice_org_share_of_workflow_starts 78.16% misses the >= 82% limit)

### case_359: PASS

- Decision: ad_117@scope_1255; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_117@scope_1255: +$150 (stopped by budget); $0 left; ad_118@scope_1255: no room (budget exhausted)

### case_360: PASS

- Decision: ad_68@scope_511; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_68@scope_511: +$145 (stopped by budget); $0 left
- Step: excluded: ad_67@scope_511 (stock_related_cancellation_rate 9.0% misses the <= 8% limit)

### case_361: PASS

- Decision: ad_85@scope_513; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_85@scope_513: +$120 (stopped by budget); $0 left; ad_86@scope_513: no room (budget exhausted)

### case_362: PASS

- Decision: ad_37@scope_874; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_37@scope_874: +$155 (stopped by budget); $0 left; ad_38@scope_874: no room (budget exhausted)

### case_364: PASS

- Decision: ad_123@scope_1258; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_1258: +$155 (stopped by budget); $0 left; ad_124@scope_1258: no room (budget exhausted)

### case_365: PASS

- Decision: ad_127@scope_877; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_127@scope_877: +$160 (stopped by budget); $0 left; ad_128@scope_878: no room (budget exhausted)

### case_366: PASS

- Decision: ad_29@scope_517; $73 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_29@scope_517: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_28@scope_517 (primary result pending at the cutoff)

### case_367: PASS

- Decision: ad_12@scope_880; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_12@scope_880: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_13@scope_879 (zero spend cap (ad-limit_301))

### case_370: PASS

- Decision: ad_42@scope_884; $80 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_42@scope_884: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_41@scope_883 (zero spend cap (ad-limit_309))

### case_371: PASS

- Decision: ad_75@scope_1261; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_75@scope_1261: +$155 (stopped by budget); $0 left; ad_76@scope_1261: no room (budget exhausted)

### case_372: PASS

- Decision: ad_118@scope_886; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_118@scope_886: +$150 (stopped by budget); $0 left; ad_117@scope_886: no room (budget exhausted)

### case_374: PASS

- Decision: ad_33@scope_305, ad_34@scope_306; $37 of $207 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_33@scope_305: +$88 (stopped by ad cap); $119 left; ad_34@scope_306: +$82 (stopped by scope room); $37 left
- Step: excluded: ad_34@scope_305 (eligible_case_return_rate 12.73% misses the <= 10% limit)

### case_375: PASS

- Decision: ad_113@scope_1415, ad_114@scope_1416; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_113@scope_1415: +$82 (stopped by ad cap); $63 left; ad_114@scope_1416: +$63 (stopped by budget); $0 left

### case_376: PASS

- Decision: ad_205@scope_1263; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_205@scope_1263: +$140 (stopped by budget); $0 left; ad_204@scope_1263: no room (budget exhausted)

### case_377: PASS

- Decision: ad_13@scope_1266; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_13@scope_1266: +$130 (stopped by budget); $0 left; ad_12@scope_1266: no room (budget exhausted)

### case_378: PASS

- Decision: ad_175@scope_215; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_175@scope_215: +$135 (stopped by budget); $0 left; ad_102@scope_215: no room (budget exhausted)

### case_379: PASS

- Decision: ad_207@scope_1268; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_207@scope_1268: +$125 (stopped by budget); $0 left; ad_206@scope_1268: no room (budget exhausted)

### case_380: PASS

- Decision: ad_21@scope_521; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_21@scope_521: +$135 (stopped by budget); $0 left
- Step: excluded: ad_23@scope_521 (approved_poster_share_of_qr_entries 81.67% misses the >= 85% limit)

### case_382: PASS

- Decision: ad_107@scope_525; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_107@scope_525: +$140 (stopped by budget); $0 left
- Step: excluded: ad_108@scope_525 (first_attempt_assigned_test_link_share 91.0% misses the >= 95% limit)

### case_383: PASS

- Decision: ad_85@scope_1417, ad_86@scope_1418; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_85@scope_1417: +$70 (stopped by ad cap); $50 left; ad_86@scope_1418: +$50 (stopped by budget); $0 left

### case_384: PASS

- Decision: ad_92@scope_1271; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_92@scope_1271: +$125 (stopped by budget); $0 left; ad_93@scope_1271: no room (budget exhausted)

### case_385: PASS

- Decision: ad_98@scope_891; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_98@scope_891: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_97@scope_890 (zero spend cap (ad-limit_315))

### case_386: PASS

- Decision: ad_107@scope_1419, ad_108@scope_1420; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_107@scope_1419: +$80 (stopped by ad cap); $60 left; ad_108@scope_1420: +$60 (stopped by budget); $0 left

### case_387: PASS

- Decision: ad_81@scope_892; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_81@scope_892: +$160 (stopped by budget); $0 left; ad_82@scope_892: no room (budget exhausted)

### case_388: PASS

- Decision: ad_216@scope_1273; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_216@scope_1273: +$120 (stopped by budget); $0 left; ad_217@scope_1273: no room (budget exhausted)

### case_389: PASS

- Decision: ad_54@scope_527; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_54@scope_527: +$130 (stopped by budget); $0 left
- Step: excluded: ad_55@scope_527 (target_company_share_of_booked_demos 72.0% misses the >= 75% limit)

### case_390: PASS

- Decision: ad_118@scope_529; $75 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_118@scope_529: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_117@scope_529 (primary result pending at the cutoff)

### case_391: PASS

- Decision: ad_220@scope_1275; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_220@scope_1275: +$160 (stopped by budget); $0 left; ad_221@scope_1275: no room (budget exhausted)

### case_392: PASS

- Decision: ad_24@scope_1421, ad_25@scope_1422; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_24@scope_1421: +$80 (stopped by ad cap); $60 left; ad_25@scope_1422: +$60 (stopped by budget); $0 left

### case_393: PASS

- Decision: ad_144@scope_129; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_144@scope_129: +$120 (stopped by budget); $0 left; ad_01@scope_129: no room (budget exhausted)

### case_394: PASS

- Decision: ad_193@scope_896; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_193@scope_896: +$130 (stopped by budget); $0 left; ad_192@scope_896: no room (budget exhausted)

### case_395: PASS

- Decision: ad_86@scope_530; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_86@scope_530: +$120 (stopped by budget); $0 left
- Step: excluded: ad_85@scope_530 (first_order_delivery_failure_rate 11.0% misses the <= 10% limit)

### case_396: PASS

- Decision: ad_46@scope_898, ad_47@scope_899; $25 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_46@scope_898: +$60 (stopped by scope room); $60 left; ad_47@scope_898: no room (scope room exhausted); ad_47@scope_899: +$35 (stopped by scope room); $25 left

### case_397: PASS

- Decision: ad_208@scope_1277; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_208@scope_1277: +$160 (stopped by budget); $0 left; ad_209@scope_1277: no room (budget exhausted)

### case_398: PASS

- Decision: ad_135@scope_900; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_135@scope_900: +$125 (stopped by budget); $0 left; ad_136@scope_901: no room (budget exhausted)

### case_399: PASS

- Decision: ad_123@scope_233; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_233: +$155 (stopped by budget); $0 left
- Step: excluded: ad_182@scope_233 (coastal_collection_return_rate pending at the cutoff)

### case_400: PASS

- Decision: ad_46@scope_902; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_46@scope_902: +$120 (stopped by budget); $0 left; ad_47@scope_903: no room (budget exhausted)

### case_401: PASS

- Decision: ad_46@scope_1423, ad_47@scope_1424; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_46@scope_1423: +$70 (stopped by ad cap); $50 left; ad_47@scope_1424: +$50 (stopped by budget); $0 left

### case_402: PASS

- Decision: ad_67@scope_1425, ad_68@scope_1426; $10 of $145 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_67@scope_1425: +$52 (stopped by ad cap); $93 left; ad_68@scope_1426: +$83 (stopped by ad cap); $10 left
- Step: excluded: ad_70@scope_1425 (stock_related_cancellation_rate 13.04% misses the <= 8% limit)

### case_404: PASS

- Decision: ad_67@scope_1427, ad_68@scope_1428; $0 of $145 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_67@scope_1427: +$87 (stopped by ad cap); $58 left; ad_68@scope_1428: +$58 (stopped by budget); $0 left
- Step: excluded: ad_70@scope_1427 (stock_related_cancellation_rate 13.04% misses the <= 8% limit)

### case_406: PASS

- Decision: ad_114@scope_534; $73 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_114@scope_534: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_113@scope_534 (primary result pending at the cutoff)

### case_407: PASS

- Decision: ad_50@scope_1279; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_1279: +$125 (stopped by budget); $0 left; ad_51@scope_1279: no room (budget exhausted)

### case_408: PASS

- Decision: ad_114@scope_536; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_114@scope_536: +$145 (stopped by budget); $0 left
- Step: excluded: ad_113@scope_536 (post_publish_verification_failure_rate 11.0% misses the <= 10% limit)

### case_409: PASS

- Decision: ad_213@scope_1281; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_213@scope_1281: +$120 (stopped by budget); $0 left; ad_212@scope_1281: no room (budget exhausted)

### case_411: PASS

- Decision: ad_171@scope_202; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_171@scope_202: +$120 (stopped by budget); $0 left; ad_85@scope_202: no room (budget exhausted)

### case_412: PASS

- Decision: ad_146@scope_135; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_146@scope_135: +$130 (stopped by budget); $0 left; ad_13@scope_135: no room (budget exhausted)

### case_413: PASS

- Decision: ad_127@scope_1284; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_127@scope_1284: +$160 (stopped by budget); $0 left; ad_128@scope_1284: no room (budget exhausted)

### case_414: PASS

- Decision: ad_92@scope_321, ad_93@scope_322; $41 of $184 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_92@scope_321: +$73 (stopped by ad cap); $111 left; ad_93@scope_322: +$70 (stopped by scope room); $41 left
- Step: excluded: ad_93@scope_321 (eligible_air_monarch_iv_return_rate 13.11% misses the <= 10% limit)

### case_415: PASS

- Decision: ad_166@scope_185; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_166@scope_185: +$145 (stopped by budget); $0 left; ad_67@scope_185: no room (budget exhausted)

### case_416: PASS

- Decision: ad_107@scope_1429, ad_108@scope_1430; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_107@scope_1429: +$80 (stopped by ad cap); $60 left; ad_108@scope_1430: +$60 (stopped by budget); $0 left

### case_417: PASS

- Decision: ad_24@scope_540; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_24@scope_540: +$140 (stopped by budget); $0 left; ad_25@scope_540: no room (budget exhausted)

### case_418: PASS

- Decision: ad_72@scope_542; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_542: +$150 (stopped by budget); $0 left; ad_71@scope_543: no room (budget exhausted)

### case_419: PASS

- Decision: ad_01@scope_906, ad_05@scope_907; $25 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_01@scope_906: +$60 (stopped by scope room); $60 left; ad_05@scope_906: no room (scope room exhausted); ad_05@scope_907: +$35 (stopped by scope room); $25 left

### case_421: PASS

- Decision: ad_24@scope_546; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_24@scope_546: +$140 (stopped by budget); $0 left; ad_25@scope_546: no room (budget exhausted)

### case_422: PASS

- Decision: ad_01@scope_547; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_01@scope_547: +$120 (stopped by budget); $0 left; ad_05@scope_547: no room (budget exhausted)

### case_423: PASS

- Decision: ad_64@scope_909; $70 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_64@scope_909: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_63@scope_908 (zero spend cap (ad-limit_335))

### case_424: PASS

- Decision: ad_157@scope_165; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_157@scope_165: +$120 (stopped by budget); $0 left; ad_46@scope_165: no room (budget exhausted)

### case_425: PASS

- Decision: ad_97@scope_1287; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_1287: +$130 (stopped by budget); $0 left; ad_98@scope_1287: no room (budget exhausted)

### case_426: PASS

- Decision: ad_21@scope_297, ad_23@scope_298; $46 of $181 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_21@scope_297: +$58 (stopped by ad cap); $123 left; ad_23@scope_298: +$77 (stopped by scope room); $46 left
- Step: excluded: ad_23@scope_297 (rejected_eligible_area_claim_rate 10.17% misses the <= 8% limit)

### case_427: PASS

- Decision: ad_185@scope_244; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_185@scope_244: +$125 (stopped by budget); $0 left; ad_135@scope_244: no room (budget exhausted)

### case_429: PASS

- Decision: nothing funded; $140 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_107@scope_548 (first_attempt_assigned_test_link_share 93.0% misses the >= 94% limit); ad_108@scope_548 (first_attempt_assigned_test_link_share 92.0% misses the >= 94% limit)

### case_430: PASS

- Decision: ad_67@scope_913, ad_68@scope_914; $38 of $145 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_67@scope_913: +$72 (stopped by scope room); $73 left; ad_68@scope_913: no room (scope room exhausted); ad_68@scope_914: +$35 (stopped by scope room); $38 left

### case_431: PASS

- Decision: ad_24@scope_550; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_24@scope_550: +$140 (stopped by budget); $0 left
- Step: excluded: ad_25@scope_550 (intended_audience_share_of_delivered_guides 78.69% misses the >= 84% limit)

### case_432: PASS

- Decision: ad_23@scope_552; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_23@scope_552: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_21@scope_552 (primary result pending at the cutoff)

### case_433: PASS

- Decision: ad_24@scope_253; $30 of $140 unallocated; 1 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_24@scope_253: +$110 (stopped by scope room); $30 left

### case_434: PASS

- Decision: ad_64@scope_918; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_64@scope_918: +$140 (stopped by budget); $0 left; ad_63@scope_916: no room (budget exhausted)

### case_435: PASS

- Decision: ad_220@scope_1289; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_220@scope_1289: +$160 (stopped by budget); $0 left; ad_221@scope_1289: no room (budget exhausted)

### case_436: PASS

- Decision: ad_68@scope_920; $73 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_68@scope_920: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_67@scope_919 (zero spend cap (ad-limit_341))

### case_437: PASS

- Decision: ad_127@scope_237; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_127@scope_237: +$160 (stopped by budget); $0 left
- Step: excluded: ad_183@scope_237 (featured_bar_substitution_rate pending at the cutoff)

### case_438: PASS

- Decision: ad_163@scope_179; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_163@scope_179: +$135 (stopped by budget); $0 left; ad_58@scope_179: no room (budget exhausted)

### case_440: PASS

- Decision: ad_28@scope_556, ad_29@scope_556; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_28@scope_556: +$65 (stopped by ad cap); $80 left; ad_29@scope_556: +$80 (stopped by budget); $0 left

### case_441: PASS

- Decision: ad_47@scope_921, ad_47@scope_922; $25 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_47@scope_921: +$60 (stopped by scope room); $60 left; ad_46@scope_921: no room (scope room exhausted); ad_47@scope_922: +$35 (stopped by scope room); $25 left

### case_442: PASS

- Decision: ad_12@scope_294, ad_13@scope_293; $0 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_13@scope_293: +$62 (stopped by ad cap); $58 left; ad_12@scope_294: +$58 (stopped by budget); $0 left
- Step: excluded: ad_12@scope_293 (seven_day_uninstall_rate 12.07% misses the <= 10% limit)

### case_443: PASS

- Decision: ad_63@scope_923; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_63@scope_923: +$140 (stopped by budget); $0 left; ad_64@scope_924: no room (budget exhausted)

### case_444: PASS

- Decision: ad_85@scope_925, ad_86@scope_926; $25 of $120 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_85@scope_925: +$60 (stopped by scope room); $60 left; ad_86@scope_925: no room (scope room exhausted); ad_86@scope_926: +$35 (stopped by scope room); $25 left

### case_446: PASS

- Decision: ad_101@scope_324, ad_102@scope_323; $54 of $176 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_102@scope_323: +$51 (stopped by ad cap); $125 left; ad_101@scope_324: +$71 (stopped by scope room); $54 left
- Step: excluded: ad_101@scope_323 (paid_pickup_cancellation_rate 10.71% misses the <= 8% limit)

### case_447: PASS

- Decision: ad_05@scope_930; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_05@scope_930: +$120 (stopped by budget); $0 left; ad_01@scope_930: no room (budget exhausted)

### case_448: PASS

- Decision: ad_97@scope_1292; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_1292: +$130 (stopped by budget); $0 left; ad_98@scope_1292: no room (budget exhausted)

### case_449: PASS

- Decision: ad_173@scope_206; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_173@scope_206: +$125 (stopped by budget); $0 left; ad_92@scope_206: no room (budget exhausted)

### case_450: PASS

- Decision: ad_128@scope_933; $0 of $160 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_128@scope_933: +$160 (stopped by budget); $0 left; ad_127@scope_933: no room (budget exhausted)
- Step: excluded: ad_127@scope_932 (zero scope spend cap); ad_128@scope_932 (zero scope spend cap)

### case_451: PASS

- Decision: ad_50@scope_1294; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_1294: +$125 (stopped by budget); $0 left; ad_51@scope_1294: no room (budget exhausted)

### case_452: PASS

- Decision: ad_71@scope_1296; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_71@scope_1296: +$150 (stopped by budget); $0 left; ad_72@scope_1297: no room (budget exhausted)

### case_453: PASS

- Decision: ad_98@scope_558; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_98@scope_558: +$130 (stopped by budget); $0 left
- Step: excluded: ad_97@scope_558 (seven_day_uninstall_rate 11.0% misses the <= 10% limit)

### case_454: PASS

- Decision: ad_215@scope_1299; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_215@scope_1299: +$155 (stopped by budget); $0 left; ad_214@scope_1299: no room (budget exhausted)

### case_455: PASS

- Decision: ad_216@scope_1301; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_216@scope_1301: +$120 (stopped by budget); $0 left; ad_217@scope_1301: no room (budget exhausted)

### case_456: PASS

- Decision: ad_195@scope_1303; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_195@scope_1303: +$160 (stopped by budget); $0 left; ad_194@scope_1303: no room (budget exhausted)

### case_457: PASS

- Decision: ad_167@scope_189; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_167@scope_189: +$150 (stopped by budget); $0 left; ad_71@scope_189: no room (budget exhausted)

### case_458: PASS

- Decision: ad_159@scope_169; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_159@scope_169: +$125 (stopped by budget); $0 left; ad_50@scope_169: no room (budget exhausted)

### case_459: PASS

- Decision: ad_24@scope_1306; $30 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_24@scope_1306: +$110 (stopped by scope room); $30 left; ad_25@scope_1306: no room (scope room exhausted)

### case_460: PASS

- Decision: ad_123@scope_935; $0 of $155 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_123@scope_935: +$155 (stopped by budget); $0 left; ad_124@scope_935: no room (budget exhausted)
- Step: excluded: ad_123@scope_936 (zero scope spend cap); ad_124@scope_936 (zero scope spend cap)

### case_461: PASS

- Decision: ad_97@scope_560; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_97@scope_560: +$130 (stopped by budget); $0 left; ad_98@scope_560: no room (budget exhausted)

### case_462: PASS

- Decision: ad_11@scope_939; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_11@scope_939: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_09@scope_938 (zero spend cap (ad-limit_355))

### case_463: PASS

- Decision: ad_92@scope_940, ad_93@scope_941; $28 of $125 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_92@scope_940: +$62 (stopped by scope room); $63 left; ad_93@scope_940: no room (scope room exhausted); ad_93@scope_941: +$35 (stopped by scope room); $28 left

### case_464: PASS

- Decision: ad_11@scope_943; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_11@scope_943: +$125 (stopped by budget); $0 left; ad_09@scope_943: no room (budget exhausted)

### case_465: PASS

- Decision: ad_37@scope_1431, ad_38@scope_1432; $10 of $155 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_37@scope_1431: +$57 (stopped by ad cap); $98 left; ad_38@scope_1432: +$88 (stopped by ad cap); $10 left
- Step: excluded: ad_154@scope_1431 (invalid_estimate_rate 13.4% misses the <= 8% limit)

### case_466: PASS

- Decision: ad_11@scope_562; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_11@scope_562: +$125 (stopped by budget); $0 left
- Step: excluded: ad_09@scope_562 (late_gift_fulfillment_rate 7.0% misses the <= 6% limit)

### case_467: PASS

- Decision: ad_13@scope_945; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_13@scope_945: +$130 (stopped by budget); $0 left; ad_12@scope_946: no room (budget exhausted)

### case_468: PASS

- Decision: ad_123@scope_947; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_123@scope_947: +$155 (stopped by budget); $0 left; ad_124@scope_948: no room (budget exhausted)

### case_469: PASS

- Decision: ad_37@scope_1309; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_37@scope_1309: +$155 (stopped by budget); $0 left; ad_38@scope_1309: no room (budget exhausted)

### case_470: PASS

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_101@scope_564 (primary result unavailable at the cutoff); ad_102@scope_564 (primary result unavailable at the cutoff)

### case_471: PASS

- Decision: ad_153@scope_152; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_153@scope_152: +$150 (stopped by budget); $0 left; ad_33@scope_152: no room (budget exhausted)

### case_472: PASS

- Decision: ad_51@scope_949, ad_51@scope_950; $28 of $125 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_51@scope_949: +$62 (stopped by scope room); $63 left; ad_50@scope_949: no room (scope room exhausted); ad_51@scope_950: +$35 (stopped by scope room); $28 left

### case_473: PASS

- Decision: ad_38@scope_952; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_38@scope_952: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_37@scope_951 (zero spend cap (ad-limit_371))

### case_474: PASS

- Decision: ad_182@scope_231; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_182@scope_231: +$155 (stopped by budget); $0 left; ad_123@scope_231: no room (budget exhausted)

### case_477: PASS

- Decision: ad_12@scope_568, ad_13@scope_568; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_13@scope_568: +$57 (stopped by ad cap); $73 left; ad_12@scope_568: +$73 (stopped by budget); $0 left

### case_479: PASS

- Decision: ad_181@scope_227; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_181@scope_227: +$150 (stopped by budget); $0 left; ad_117@scope_227: no room (budget exhausted)

### case_480: PASS

- Decision: ad_58@scope_955; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_58@scope_955: +$135 (stopped by budget); $0 left; ad_61@scope_956: no room (budget exhausted)

### case_481: PASS

- Decision: ad_107@scope_572; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_107@scope_572: +$140 (stopped by budget); $0 left; ad_108@scope_572: no room (budget exhausted)

### case_482: PASS

- Decision: ad_101@scope_574; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_101@scope_574: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_102@scope_574 (primary result unavailable at the cutoff)

### case_483: PASS

- Decision: ad_67@scope_1312; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_1312: +$145 (stopped by budget); $0 left; ad_68@scope_1312: no room (budget exhausted)

### case_484: PASS

- Decision: ad_63@scope_957; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_63@scope_957: +$140 (stopped by budget); $0 left; ad_64@scope_959: no room (budget exhausted)

### case_485: PASS

- Decision: ad_46@scope_1315; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_46@scope_1315: +$120 (stopped by budget); $0 left; ad_47@scope_1315: no room (budget exhausted)

### case_486: PASS

- Decision: ad_165@scope_183; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_165@scope_183: +$140 (stopped by budget); $0 left; ad_63@scope_183: no room (budget exhausted)

### case_487: PASS

- Decision: ad_05@scope_576; $60 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_05@scope_576: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_01@scope_576 (primary result pending at the cutoff)

### case_488: PASS

- Decision: ad_75@scope_961; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_75@scope_961: +$155 (stopped by budget); $0 left; ad_76@scope_962: no room (budget exhausted)

### case_490: PASS

- Decision: ad_75@scope_317, ad_76@scope_318; $41 of $204 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_75@scope_317: +$85 (stopped by ad cap); $119 left; ad_76@scope_318: +$78 (stopped by scope room); $41 left
- Step: excluded: ad_76@scope_317 (dealer_no_show_rate 20.69% misses the <= 18% limit)

### case_491: PASS

- Decision: ad_132@scope_964; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_132@scope_964: +$120 (stopped by budget); $0 left; ad_131@scope_964: no room (budget exhausted)

### case_492: PASS

- Decision: ad_124@scope_967; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_124@scope_967: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_123@scope_966 (zero spend cap (ad-limit_387))

### case_494: PASS

- Decision: ad_09@scope_1318; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_1318: +$125 (stopped by budget); $0 left; ad_11@scope_1318: no room (budget exhausted)

### case_495: PASS

- Decision: ad_131@scope_1433, ad_132@scope_1434; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_131@scope_1433: +$70 (stopped by ad cap); $50 left; ad_132@scope_1434: +$50 (stopped by budget); $0 left

### case_497: PASS

- Decision: ad_113@scope_581; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_113@scope_581: +$145 (stopped by budget); $0 left; ad_114@scope_581: no room (budget exhausted)

### case_498: PASS

- Decision: ad_68@scope_583; $73 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_68@scope_583: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_67@scope_583 (primary result pending at the cutoff)

### case_499: PASS

- Decision: ad_41@scope_970; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_41@scope_970: +$160 (stopped by budget); $0 left; ad_42@scope_971: no room (budget exhausted)

### case_500: PASS

- Decision: ad_139@scope_1435, ad_140@scope_1436; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_139@scope_1435: +$75 (stopped by ad cap); $55 left; ad_140@scope_1436: +$55 (stopped by budget); $0 left

### case_501: PASS

- Decision: ad_164@scope_181; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_164@scope_181: +$140 (stopped by budget); $0 left; ad_63@scope_181: no room (budget exhausted)

### case_502: PASS

- Decision: ad_01@scope_1321; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_01@scope_1321: +$120 (stopped by budget); $0 left; ad_05@scope_1321: no room (budget exhausted)

### case_503: PASS

- Decision: ad_186@scope_246; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_186@scope_246: +$125 (stopped by budget); $0 left; ad_135@scope_246: no room (budget exhausted)

### case_505: PASS

- Decision: ad_117@scope_975, ad_118@scope_976; $40 of $150 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_117@scope_975: +$75 (stopped by scope room); $75 left; ad_118@scope_975: no room (scope room exhausted); ad_118@scope_976: +$35 (stopped by scope room); $40 left

### case_507: PASS

- Decision: ad_37@scope_586; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_37@scope_586: +$155 (stopped by budget); $0 left; ad_38@scope_586: no room (budget exhausted)

### case_510: PASS

- Decision: ad_132@scope_590; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_132@scope_590: +$120 (stopped by budget); $0 left
- Step: excluded: ad_131@scope_590 (first_sandbox_publish_failure_rate 11.0% misses the <= 10% limit)

### case_512: PASS

- Decision: ad_11@scope_980, ad_11@scope_981; $28 of $125 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_11@scope_980: +$62 (stopped by scope room); $63 left; ad_09@scope_980: no room (scope room exhausted); ad_11@scope_981: +$35 (stopped by scope room); $28 left

### case_513: PASS

- Decision: ad_102@scope_1323; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_102@scope_1323: +$135 (stopped by budget); $0 left
- Step: excluded: ad_101@scope_1323 (paid_pickup_cancellation_rate 8.91% misses the <= 8% limit)

### case_514: PASS

- Decision: ad_93@scope_983; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_93@scope_983: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_92@scope_982 (zero spend cap (ad-limit_401))

### case_515: PASS

- Decision: ad_71@scope_1438, ad_72@scope_1437; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_1437: +$85 (stopped by ad cap); $65 left; ad_71@scope_1438: +$65 (stopped by budget); $0 left

### case_516: PASS

- Decision: ad_09@scope_1325; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_1325: +$125 (stopped by budget); $0 left; ad_11@scope_1325: no room (budget exhausted)

### case_517: PASS

- Decision: ad_33@scope_1328; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_33@scope_1328: +$150 (stopped by budget); $0 left; ad_34@scope_1328: no room (budget exhausted)

### case_518: PASS

- Decision: nothing funded; $160 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_127@scope_594 (primary result unavailable at the cutoff); ad_128@scope_594 (primary result unavailable at the cutoff)

### case_519: PASS

- Decision: ad_24@scope_984; $0 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 3}
- Step: allocation: ad_24@scope_984: +$140 (stopped by budget); $0 left; ad_25@scope_986: no room (budget exhausted)
- Step: excluded: ad_24@scope_985 (zero scope spend cap)

### case_520: PASS

- Decision: ad_12@scope_596, ad_13@scope_596; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_12@scope_596: +$60 (stopped by ad cap); $70 left; ad_13@scope_596: +$70 (stopped by budget); $0 left

### case_521: PASS

- Decision: ad_75@scope_598; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_75@scope_598: +$155 (stopped by budget); $0 left; ad_76@scope_598: no room (budget exhausted)

### case_522: PASS

- Decision: ad_93@scope_600; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_93@scope_600: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_92@scope_600 (primary result pending at the cutoff)

### case_523: PASS

- Decision: ad_85@scope_1439, ad_86@scope_1440; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_85@scope_1439: +$70 (stopped by ad cap); $50 left; ad_86@scope_1440: +$50 (stopped by budget); $0 left

### case_525: PASS

- Decision: ad_108@scope_601; $70 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_108@scope_601: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_107@scope_601 (primary result pending at the cutoff)

### case_526: PASS

- Decision: ad_97@scope_990, ad_98@scope_991; $30 of $130 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_97@scope_990: +$65 (stopped by scope room); $65 left; ad_98@scope_990: no room (scope room exhausted); ad_98@scope_991: +$35 (stopped by scope room); $30 left

### case_528: PASS

- Decision: ad_174@scope_211; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_174@scope_211: +$130 (stopped by budget); $0 left; ad_97@scope_211: no room (budget exhausted)

### case_529: PASS

- Decision: ad_93@scope_994, ad_93@scope_995; $28 of $125 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_93@scope_994: +$62 (stopped by scope room); $63 left; ad_92@scope_994: no room (scope room exhausted); ad_93@scope_995: +$35 (stopped by scope room); $28 left

### case_531: PASS

- Decision: ad_177@scope_219; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_177@scope_219: +$140 (stopped by budget); $0 left; ad_107@scope_219: no room (budget exhausted)

### case_532: PASS

- Decision: nothing funded; $125 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_09@scope_1441 (primary result unavailable at the cutoff); ad_11@scope_1441 (primary result unavailable at the cutoff)

### case_533: PASS

- Decision: ad_41@scope_1442, ad_42@scope_1443; $10 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_41@scope_1442: +$60 (stopped by ad cap); $100 left; ad_42@scope_1443: +$90 (stopped by ad cap); $10 left
- Step: excluded: ad_45@scope_1442 (eligible_fold8_return_rate 15.0% misses the <= 10% limit)

### case_534: PASS

- Decision: ad_131@scope_1331; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_1331: +$120 (stopped by budget); $0 left; ad_132@scope_1331: no room (budget exhausted)

### case_535: PASS

- Decision: ad_63@scope_605; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_63@scope_605: +$140 (stopped by budget); $0 left; ad_64@scope_605: no room (budget exhausted)

### case_536: PASS

- Decision: ad_205@scope_1333; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_205@scope_1333: +$140 (stopped by budget); $0 left; ad_204@scope_1333: no room (budget exhausted)

### case_537: PASS

- Decision: ad_55@scope_996, ad_55@scope_997; $30 of $130 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_55@scope_996: +$65 (stopped by scope room); $65 left; ad_54@scope_996: no room (scope room exhausted); ad_55@scope_997: +$35 (stopped by scope room); $30 left

### case_538: PASS

- Decision: ad_23@scope_999; $0 of $135 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_23@scope_999: +$135 (stopped by budget); $0 left; ad_21@scope_999: no room (budget exhausted)
- Step: excluded: ad_21@scope_998 (zero scope spend cap); ad_23@scope_998 (zero scope spend cap)

### case_539: PASS

- Decision: ad_143@scope_127; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_143@scope_127: +$120 (stopped by budget); $0 left; ad_01@scope_127: no room (budget exhausted)

### case_541: PASS

- Decision: ad_139@scope_250; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_250: +$130 (stopped by budget); $0 left; ad_187@scope_250: no room (budget exhausted)

### case_542: PASS

- Decision: ad_108@scope_606; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_108@scope_606: +$140 (stopped by budget); $0 left
- Step: excluded: ad_107@scope_606 (live_mode_misrouting_rate 3.0% misses the <= 2% limit)

### case_543: PASS

- Decision: ad_85@scope_1003; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_85@scope_1003: +$120 (stopped by budget); $0 left; ad_86@scope_1003: no room (budget exhausted)

### case_544: PASS

- Decision: ad_117@scope_1006; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_117@scope_1006: +$150 (stopped by budget); $0 left; ad_118@scope_1007: no room (budget exhausted)

### case_545: PASS

- Decision: ad_98@scope_608; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_98@scope_608: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_97@scope_608 (primary result pending at the cutoff)

### case_546: PASS

- Decision: ad_29@scope_1008, ad_29@scope_1009; $38 of $145 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_29@scope_1008: +$72 (stopped by scope room); $73 left; ad_28@scope_1008: no room (scope room exhausted); ad_29@scope_1009: +$35 (stopped by scope room); $38 left

### case_547: PASS

- Decision: ad_124@scope_1011; $0 of $155 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_124@scope_1011: +$155 (stopped by budget); $0 left; ad_123@scope_1011: no room (budget exhausted)
- Step: excluded: ad_123@scope_1010 (zero scope spend cap); ad_124@scope_1010 (zero scope spend cap)

### case_548: PASS

- Decision: ad_113@scope_609; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_113@scope_609: +$145 (stopped by budget); $0 left; ad_114@scope_609: no room (budget exhausted)

### case_550: PASS

- Decision: ad_145@scope_131; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_145@scope_131: +$125 (stopped by budget); $0 left; ad_09@scope_131: no room (budget exhausted)

### case_551: PASS

- Decision: ad_136@scope_613; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_136@scope_613: +$125 (stopped by budget); $0 left
- Step: excluded: ad_135@scope_613 (first_exercise_test_failure_rate 13.0% misses the <= 12% limit)

### case_552: PASS

- Decision: ad_63@scope_1013, ad_64@scope_1014; $35 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_63@scope_1013: +$70 (stopped by scope room); $70 left; ad_64@scope_1013: no room (scope room exhausted); ad_64@scope_1014: +$35 (stopped by scope room); $35 left

### case_553: PASS

- Decision: ad_139@scope_615; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_615: +$130 (stopped by budget); $0 left; ad_140@scope_615: no room (budget exhausted)

### case_554: PASS

- Decision: ad_114@scope_617; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_114@scope_617: +$145 (stopped by budget); $0 left; ad_113@scope_617: no room (budget exhausted)

### case_555: PASS

- Decision: ad_64@scope_619; $70 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_64@scope_619: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_63@scope_619 (primary result pending at the cutoff)

### case_556: PASS

- Decision: ad_28@scope_1015, ad_29@scope_1016; $38 of $145 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_28@scope_1015: +$72 (stopped by scope room); $73 left; ad_29@scope_1015: no room (scope room exhausted); ad_29@scope_1016: +$35 (stopped by scope room); $38 left

### case_557: PASS

- Decision: ad_51@scope_1018; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_51@scope_1018: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_50@scope_1017 (zero spend cap (ad-limit_429))

### case_559: PASS

- Decision: ad_51@scope_622; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_51@scope_622: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_50@scope_622 (primary result pending at the cutoff)

### case_561: PASS

- Decision: ad_67@scope_187; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_187: +$145 (stopped by budget); $0 left
- Step: excluded: ad_166@scope_187 (stock_related_cancellation_rate pending at the cutoff)

### case_562: PASS

- Decision: ad_54@scope_623; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_54@scope_623: +$130 (stopped by budget); $0 left; ad_55@scope_623: no room (budget exhausted)

### case_565: PASS

- Decision: ad_184@scope_239; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_184@scope_239: +$120 (stopped by budget); $0 left; ad_131@scope_239: no room (budget exhausted)

### case_567: PASS

- Decision: ad_37@scope_1025; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_37@scope_1025: +$155 (stopped by budget); $0 left; ad_38@scope_1026: no room (budget exhausted)

### case_568: PASS

- Decision: ad_09@scope_627; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_09@scope_627: +$125 (stopped by budget); $0 left; ad_11@scope_627: no room (budget exhausted)

### case_569: PASS

- Decision: nothing funded; $125 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_50@scope_1444 (primary result unavailable at the cutoff); ad_51@scope_1444 (primary result unavailable at the cutoff)

### case_570: PASS

- Decision: ad_12@scope_1335; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_12@scope_1335: +$130 (stopped by budget); $0 left; ad_13@scope_1335: no room (budget exhausted)

### case_571: PASS

- Decision: ad_23@scope_628; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_23@scope_628: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_21@scope_628 (primary result unavailable at the cutoff)

### case_572: PASS

- Decision: ad_131@scope_1337; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_1337: +$120 (stopped by budget); $0 left; ad_132@scope_1337: no room (budget exhausted)

### case_573: PASS

- Decision: ad_113@scope_1340; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_113@scope_1340: +$145 (stopped by budget); $0 left; ad_114@scope_1340: no room (budget exhausted)

### case_574: PASS

- Decision: ad_33@scope_1027; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_33@scope_1027: +$150 (stopped by budget); $0 left; ad_34@scope_1028: no room (budget exhausted)

### case_575: PASS

- Decision: ad_34@scope_1029, ad_34@scope_1030; $40 of $150 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_34@scope_1029: +$75 (stopped by scope room); $75 left; ad_33@scope_1029: no room (scope room exhausted); ad_34@scope_1030: +$35 (stopped by scope room); $40 left

### case_576: PASS

- Decision: ad_61@scope_1032; $68 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_61@scope_1032: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_58@scope_1031 (zero spend cap (ad-limit_453))

### case_577: PASS

- Decision: ad_51@scope_630; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_51@scope_630: +$125 (stopped by budget); $0 left
- Step: excluded: ad_50@scope_630 (late_gift_delivery_rate 9.0% misses the <= 8% limit)

### case_578: PASS

- Decision: ad_108@scope_632; $70 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_108@scope_632: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_107@scope_632 (primary result unavailable at the cutoff)

### case_579: PASS

- Decision: ad_210@scope_1342; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_210@scope_1342: +$140 (stopped by budget); $0 left; ad_211@scope_1342: no room (budget exhausted)

### case_580: PASS

- Decision: ad_82@scope_634; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_82@scope_634: +$160 (stopped by budget); $0 left
- Step: excluded: ad_81@scope_634 (substitution_rate 11.0% misses the <= 10% limit)

### case_581: PASS

- Decision: ad_67@scope_1344; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_1344: +$145 (stopped by budget); $0 left; ad_68@scope_1344: no room (budget exhausted)

### case_582: PASS

- Decision: ad_72@scope_1347; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_72@scope_1347: +$150 (stopped by budget); $0 left; ad_71@scope_1348: no room (budget exhausted)

### case_584: PASS

- Decision: ad_42@scope_1033, ad_42@scope_1034; $45 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_42@scope_1033: +$80 (stopped by scope room); $80 left; ad_41@scope_1033: no room (scope room exhausted); ad_42@scope_1034: +$35 (stopped by scope room); $45 left

### case_585: PASS

- Decision: ad_118@scope_1035, ad_118@scope_1036; $40 of $150 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_118@scope_1035: +$75 (stopped by scope room); $75 left; ad_117@scope_1035: no room (scope room exhausted); ad_118@scope_1036: +$35 (stopped by scope room); $40 left

### case_586: PASS

- Decision: ad_75@scope_638, ad_76@scope_638; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_76@scope_638: +$73 (stopped by ad cap); $82 left; ad_75@scope_638: +$82 (stopped by budget); $0 left

### case_587: PASS

- Decision: ad_58@scope_1351; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_58@scope_1351: +$135 (stopped by budget); $0 left; ad_61@scope_1351: no room (budget exhausted)

### case_588: PASS

- Decision: ad_219@scope_1353; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_219@scope_1353: +$125 (stopped by budget); $0 left; ad_218@scope_1353: no room (budget exhausted)

### case_589: PASS

- Decision: ad_50@scope_1037; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_50@scope_1037: +$125 (stopped by budget); $0 left; ad_51@scope_1038: no room (budget exhausted)

### case_590: PASS

- Decision: ad_131@scope_640; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_640: +$120 (stopped by budget); $0 left; ad_132@scope_640: no room (budget exhausted)

### case_591: PASS

- Decision: ad_124@scope_1039, ad_124@scope_1040; $43 of $155 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_124@scope_1039: +$77 (stopped by scope room); $78 left; ad_123@scope_1039: no room (scope room exhausted); ad_124@scope_1040: +$35 (stopped by scope room); $43 left

### case_592: PASS

- Decision: ad_75@scope_315, ad_76@scope_316; $57 of $204 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_75@scope_315: +$69 (stopped by ad cap); $135 left; ad_76@scope_316: +$78 (stopped by scope room); $57 left
- Step: excluded: ad_76@scope_315 (dealer_no_show_rate 20.69% misses the <= 18% limit)

### case_593: PASS

- Decision: ad_139@scope_1041; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_1041: +$130 (stopped by budget); $0 left; ad_140@scope_1041: no room (budget exhausted)

### case_595: PASS

- Decision: ad_71@scope_1355; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_71@scope_1355: +$150 (stopped by budget); $0 left; ad_72@scope_1356: no room (budget exhausted)

### case_596: PASS

- Decision: ad_41@scope_162; $0 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_41@scope_162: +$160 (stopped by budget); $0 left; ad_156@scope_162: no room (budget exhausted)

### case_597: PASS

- Decision: ad_11@scope_642; $63 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_11@scope_642: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_09@scope_642 (primary result pending at the cutoff)

### case_598: PASS

- Decision: ad_33@scope_303, ad_34@scope_304; $65 of $207 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_33@scope_303: +$60 (stopped by ad cap); $147 left; ad_34@scope_304: +$82 (stopped by scope room); $65 left
- Step: excluded: ad_34@scope_303 (eligible_case_return_rate 12.73% misses the <= 10% limit)

### case_599: PASS

- Decision: ad_58@scope_1358; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_58@scope_1358: +$135 (stopped by budget); $0 left; ad_61@scope_1358: no room (budget exhausted)

### case_600: PASS

- Decision: ad_63@scope_1445, ad_64@scope_1446; $10 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_63@scope_1445: +$50 (stopped by ad cap); $90 left; ad_64@scope_1446: +$80 (stopped by ad cap); $10 left
- Step: excluded: ad_164@scope_1445 (install_eligibility_rejection_rate 9.57% misses the <= 5% limit)

### case_601: PASS

- Decision: ad_13@scope_1361; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_13@scope_1361: +$130 (stopped by budget); $0 left; ad_12@scope_1361: no room (budget exhausted)

### case_602: PASS

- Decision: ad_131@scope_1047; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_131@scope_1047: +$120 (stopped by budget); $0 left; ad_132@scope_1047: no room (budget exhausted)

### case_603: PASS

- Decision: ad_67@scope_1050; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_67@scope_1050: +$145 (stopped by budget); $0 left; ad_68@scope_1050: no room (budget exhausted)

### case_604: PASS

- Decision: ad_71@scope_644; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_71@scope_644: +$150 (stopped by budget); $0 left; ad_72@scope_643: no room (budget exhausted)

### case_605: PASS

- Decision: ad_68@scope_1053, ad_68@scope_1054; $38 of $145 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_68@scope_1053: +$72 (stopped by scope room); $73 left; ad_67@scope_1053: no room (scope room exhausted); ad_68@scope_1054: +$35 (stopped by scope room); $38 left

### case_606: PASS

- Decision: ad_50@scope_1364; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_50@scope_1364: +$125 (stopped by budget); $0 left; ad_51@scope_1364: no room (budget exhausted)

### case_607: PASS

- Decision: ad_37@scope_1367; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_37@scope_1367: +$155 (stopped by budget); $0 left; ad_38@scope_1367: no room (budget exhausted)

### case_608: PASS

- Decision: ad_29@scope_1056; $0 of $145 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_29@scope_1056: +$145 (stopped by budget); $0 left; ad_28@scope_1056: no room (budget exhausted)
- Step: excluded: ad_28@scope_1055 (zero scope spend cap); ad_29@scope_1055 (zero scope spend cap)

### case_609: PASS

- Decision: ad_140@scope_646; $65 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_140@scope_646: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_139@scope_646 (primary result pending at the cutoff)

### case_610: PASS

- Decision: ad_123@scope_1369; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_123@scope_1369: +$155 (stopped by budget); $0 left; ad_124@scope_1369: no room (budget exhausted)

### case_611: PASS

- Decision: ad_135@scope_1058; $0 of $125 unallocated; 4 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_135@scope_1058: +$125 (stopped by budget); $0 left; ad_136@scope_1058: no room (budget exhausted)
- Step: excluded: ad_135@scope_1059 (zero scope spend cap); ad_136@scope_1059 (zero scope spend cap)

### case_612: PASS

- Decision: ad_197@scope_1371; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_197@scope_1371: +$145 (stopped by budget); $0 left; ad_196@scope_1371: no room (budget exhausted)

### case_613: PASS

- Decision: ad_180@scope_225; $0 of $145 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_180@scope_225: +$145 (stopped by budget); $0 left; ad_113@scope_225: no room (budget exhausted)

### case_614: PASS

- Decision: ad_21@scope_1373, ad_23@scope_1373; $0 of $135 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_21@scope_1373: +$116 (stopped by ad cap); $19 left; ad_23@scope_1373: +$19 (stopped by budget); $0 left

### case_617: PASS

- Decision: ad_92@scope_1066; $0 of $125 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_92@scope_1066: +$125 (stopped by budget); $0 left; ad_93@scope_1067: no room (budget exhausted)

### case_618: PASS

- Decision: ad_41@scope_1447, ad_42@scope_1448; $0 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_41@scope_1447: +$95 (stopped by ad cap); $65 left; ad_42@scope_1448: +$65 (stopped by budget); $0 left
- Step: excluded: ad_45@scope_1447 (eligible_fold8_return_rate 15.0% misses the <= 10% limit)

### case_619: PASS

- Decision: ad_82@scope_647; $80 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_82@scope_647: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_81@scope_647 (primary result pending at the cutoff)

### case_620: PASS

- Decision: ad_64@scope_1068, ad_64@scope_1069; $35 of $140 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_64@scope_1068: +$70 (stopped by scope room); $70 left; ad_63@scope_1068: no room (scope room exhausted); ad_64@scope_1069: +$35 (stopped by scope room); $35 left

### case_621: PASS

- Decision: ad_85@scope_648; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_85@scope_648: +$120 (stopped by budget); $0 left; ad_86@scope_648: no room (budget exhausted)

### case_622: PASS

- Decision: ad_97@scope_1070; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_97@scope_1070: +$130 (stopped by budget); $0 left; ad_98@scope_1071: no room (budget exhausted)

### case_624: PASS

- Decision: ad_117@scope_1074; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_117@scope_1074: +$150 (stopped by budget); $0 left; ad_118@scope_1074: no room (budget exhausted)

### case_625: PASS

- Decision: ad_75@scope_1375; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_75@scope_1375: +$155 (stopped by budget); $0 left; ad_76@scope_1375: no room (budget exhausted)

### case_626: PASS

- Decision: nothing funded; $160 of $160 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: none
- Step: excluded: ad_81@scope_649 (primary result unavailable at the cutoff); ad_82@scope_649 (primary result unavailable at the cutoff)

### case_627: PASS

- Decision: ad_203@scope_1377; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_203@scope_1377: +$130 (stopped by budget); $0 left; ad_202@scope_1377: no room (budget exhausted)

### case_628: PASS

- Decision: ad_81@scope_1449, ad_82@scope_1450; $10 of $160 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_81@scope_1449: +$60 (stopped by ad cap); $100 left; ad_82@scope_1450: +$90 (stopped by ad cap); $10 left
- Step: excluded: ad_84@scope_1449 (substitution_rate 14.95% misses the <= 10% limit)

### case_629: PASS

- Decision: ad_76@scope_1078; $78 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_76@scope_1078: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_75@scope_1077 (zero spend cap (ad-limit_484))

### case_631: PASS

- Decision: ad_97@scope_1451, ad_98@scope_1452; $0 of $130 unallocated; 3 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 2}
- Step: allocation: ad_97@scope_1451: +$80 (stopped by ad cap); $50 left; ad_98@scope_1452: +$50 (stopped by budget); $0 left
- Step: excluded: ad_99@scope_1451 (seven_day_uninstall_rate 15.0% misses the <= 10% limit)

### case_632: PASS

- Decision: ad_168@scope_194; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_168@scope_194: +$155 (stopped by budget); $0 left; ad_75@scope_194: no room (budget exhausted)

### case_634: PASS

- Decision: ad_37@scope_653; $0 of $155 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_37@scope_653: +$155 (stopped by budget); $0 left; ad_38@scope_653: no room (budget exhausted)

### case_635: PASS

- Decision: ad_139@scope_654; $0 of $130 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_139@scope_654: +$130 (stopped by budget); $0 left; ad_140@scope_654: no room (budget exhausted)

### case_638: PASS

- Decision: ad_188@scope_1453; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_188@scope_1453: +$150 (stopped by budget); $0 left; ad_71@scope_1453: no room (budget exhausted)

### case_639: PASS

- Decision: ad_188@scope_1455; $0 of $150 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_188@scope_1455: +$150 (stopped by budget); $0 left; ad_71@scope_1455: no room (budget exhausted)

### case_640: PASS

- Decision: ad_189@scope_1458; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_189@scope_1458: +$120 (stopped by budget); $0 left; ad_85@scope_1458: no room (budget exhausted)

### case_641: PASS

- Decision: ad_190@scope_1460; $0 of $120 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_190@scope_1460: +$120 (stopped by budget); $0 left; ad_85@scope_1460: no room (budget exhausted)

### case_642: PASS

- Decision: ad_107@scope_1462; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_107@scope_1462: +$140 (stopped by budget); $0 left
- Step: excluded: ad_191@scope_1462 (live_mode_misrouting_rate pending at the cutoff)

### case_643: PASS

- Decision: ad_107@scope_1464; $0 of $140 unallocated; 2 options evaluated.
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'query_performance': 1, 'get_ad_limits': 1}
- Step: allocation: ad_107@scope_1464: +$140 (stopped by budget); $0 left
- Step: excluded: ad_191@scope_1464 (live_mode_misrouting_rate pending at the cutoff)

