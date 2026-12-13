# Evaluation report

Run evaluated: `20261213T082550Z-scored` (llm mode, 500 scored cases). Every verdict below is computed from the case trace (`traces/<case_id>.json`) and the raw dataset.

## How the evaluator works

- **Evidence**: the campaign brief and case scopes were retrieved and performance was queried (tool-call log); every cited id exists and was published by `as_of`; no tool returned a report published after the cutoff; every metric row's outcome and secondary report is cited.
- **Reasoning**: each decision-metric row is recomputed independently from the raw reports (latest snapshot visible at `as_of`, pooled per ad and scope) and compared field by field; numbers in comparison findings and in the rationale must trace to the evidence pack; analyzed comparisons must use recorded, visible arms; a proposed test is required when a spec sub-question asks for one without a condition (a conditional ask only warns); test cost and feasibility are recomputed; creative timestamps must match the cited video segment.
- **Decision**: only eligible scopes and campaign ads are funded, in whole dollars, within ad, scope and shared caps and the budget; every funded option has settled outcomes and a settled secondary rate inside the limit; the greedy order is consistent with the objective; block and reservation requests book complete signed amounts within the stated maximum.
- **Judge**: an LLM reads the question, the computed facts and the written plan and scores 1-5 whether the text answers every part of the question and stays supported by the facts.
- **Verdict**: FAIL if any hard check fails (E1-E3, R1, R2 visibility/unconditional test, R4, D1-D5); WARN for soft issues (`E0`, `E4`, `R2` finding numbers / conditional test, `R3`, `R5`, `D6`, fallback/stage error, unverifiable `gate`, `J` <= 2); PASS otherwise.
- **Check-code legend**: `E0` trace missing or `run_id` mismatch (WARN); `E1` `get_brief` missing (FAIL); `E2` `get_case_scopes` or `query_performance` missing (FAIL); `E3` citation or tool return post-`as_of` (FAIL); `E4` metric report uncited (WARN); `R1` recomputed metric/outcome/bound mismatch (FAIL); `R2` arm visibility, proposed schema, or missing unconditional `proposed_test` (FAIL) vs finding numbers or conditional test (WARN); `R3` video timestamp window mismatch (WARN); `R4` proposed test cost/feasibility mismatch (FAIL); `R5` untraced rationale numbers (WARN); `D1` ineligible/non-campaign/non-whole-dollar spend (FAIL); `D2` ad/scope/shared cap exceeded (FAIL); `D3` budget reconciliation failed (FAIL); `D4` funded without confirmed outcomes, settled passing secondary/bound, or positive net value (FAIL); `D5` block/reservation/menu booking invalid or suboptimal (FAIL); `D6` standard greedy room left unused (WARN); `gate` `unknown` creative gate blocked conservatively (WARN); `J` LLM judge score <= 2/5 or judge call error (WARN).

## Summary

| Verdict | Cases |
|---|---|
| PASS | 471 |
| WARN | 29 |
| FAIL | 0 |

LLM judge: mean score 4.41 over 500 cases (2: 27, 3: 43, 4: 127, 5: 303).

Findings by check:

| Check | Count |
|---|---|
| J | 27 |
| R2 | 1 |
| gate | 1 |

### WARN and validator-drop triage

- **Hard/allocation checks:** 0 FAILs across 500 evaluated cases (29 WARNs total).
- **Judge `<= 2/5` WARNs (27):** deck-credit attribution or judge deck-fact confusion: 17 (case_37, case_150, case_156, case_201 ...); cap or remaining-room wording: 6 (case_82, case_114, case_221, case_264 ...); metric, limit, creative, or peer wording: 3 (case_482, case_601, case_603); test-deadline wording: 1 (case_459).
- **Rule/gate WARNs (2):** case_210 (R2 conditional test request not proposed (condition not verified by the evaluator)); case_236 (gate ad_12@scope_1179 could not be verified (blocked conservatively)).
- **Validator dropped invalid writer part (1):** case_581 (timestamp 150s is beyond the 6s video of ad_67) (remaining plan valid, 0 template fallbacks required).

## Calibration on the 37 worked samples

The same agent code was run on `sample_marketing_requests.csv` and compared with `sample_output.csv`.

| Measure | Result |
|---|---|
| Allocations exactly equal | 36/37 |
| Unallocated budget equal | 36/37 |
| Decision-metric option set equal | 37/37 |
| Metric rows equal (value, status, limit check) | 270/270 |
| Evidence-ref recall (golden ids we also cite) | 0.961 |
| Comparisons present exactly when the worked plan has them | 37/37 |
| Creative recommendations present exactly when the worked plan has them | 37/37 |

## Independent twist benchmark (trace-free ground truth)

Trace-based checks alone can pass a `--no-llm` baseline that ignores request-specific rules. This independent check grades 28 hand-derived scored twist cases directly against their expected allocations without reading `trace['spec']` (`evaluation/twist_benchmark.py`; expectations in `evaluation/twist_benchmark_cases.json`, evaluator data that the pipeline never reads):

- **Exact allocation match:** 28/28

| Twist family | Exact match |
|---|---|
| creative_limit_rule | 3/3 |
| creative_limit_zero | 1/1 |
| fixed_menu | 2/2 |
| image_crop_rule | 2/2 |
| indivisible_block | 1/1 |
| negative_net_reservation | 1/1 |
| operational_export | 1/1 |
| pending_audit_bound | 2/2 |
| placement_approval | 9/9 |
| reservation | 1/1 |
| secondary_floor_zero | 1/1 |
| shared_cap | 1/1 |
| test_slot_exclusivity | 1/1 |
| unit_value | 2/2 |

## Ablation: what the LLM stages changed (no-LLM baseline rerun in memory, $0)

The deterministic pipeline was rerun without any LLM for the 500 evaluated cases and compared with this run. 429 allocations are identical; 71 differ. Each difference is labelled with the first LLM-derived mechanism in its trace (menu, quote, gate, exclusion, shared cap, bound, value from the text):

| Mechanism | Cases | Examples |
|---|---|---|
| creative gate failed | 30 | case_61, case_64, case_71, case_93, case_101, case_103 ... |
| booking quote (block or reservation) | 21 | case_54, case_59, case_63, case_145, case_197, case_228 ... |
| shared cap | 9 | case_82, case_207, case_221, case_332, case_333, case_375 ... |
| value per outcome from the text | 6 | case_36, case_44, case_158, case_296, case_532, case_569 |
| fixed menu | 2 | case_293, case_442 |
| creative gate unverifiable (unknown) | 1 | case_236 |
| pending-secondary bound | 1 | case_642 |
| request exclusion | 1 | case_455 |

## Guardrail telemetry

How often each self-check, validator step and fallback fired across the 500 traces:

| Guardrail | Fired (cases) | Fix kept (cases) |
|---|---|---|
| Spec self-check: a dollar amount in the question that the spec did not use | 0 | 0 |
| Writer self-check: numbers not traced to the evidence | 8 | 8 |
| Writer self-check: place names copied from the prompt's examples | 18 | 18 |
| Writer self-check: facts that contradict the computed allocation | 44 | 44 |
| Validator dropped invalid writer parts | 1 | - |
| Template fallback for the whole narrative | 0 | - |
| Creative gate blocked an option | 58 | - |
| Creative gate could not verify a rule (option blocked) | 1 | - |

## Parity: output.csv against the traces

- Header matches the output contract: yes
- Rows in output.csv: 500; rows with a trace: 500
- Cells compared (each trace row serialized by the pipeline's CSV writer): 4000; mismatches: 0
- Evaluated traces with no output.csv row: 0

## Rationale length and lead

| Rationales | Count | Median words | Mean words | Median chars | Mean chars | First sentence names a funded ad |
|---|---|---|---|---|---|---|
| This run | 500 | 161 | 163.1 | 936.5 | 949 | 388/496 (78%) |
| Worked samples (dataset/sample_output.csv) | 37 | 30 | 30.9 | 171 | 177 | 18/35 (51%) |

## Verdict per case

### case_36: PASS

- Decision: ad_09@scope_1379; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_1379: +$125 (stopped by budget); $0 left; ad_11@scope_1379: no room (budget exhausted)

### case_37: WARN

- Decision: ad_98@scope_655, ad_98@scope_656; $30 of $130 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck credited ad_97 with 154 outcomes and that 'only 88 of the 154 outcomes it was credited with (57.14%) are settled qualifying orders.' This misattributes the deck credit: the deck_credit_fact shows ad_97 in Colorado was credited 154, but ad_97's own settled qualifying outcomes are 88 (of 561 installs). The 154 figure belongs to ad_98@scope_655, not ad_97. The statement conflates two different options and is unsupported.; The rationale says 'All outcome counts are settled, so nothing waits on the 19 October deadline.' While outcome_count_status is 'settled' for all options, the claim that nothing waits on the deadline is an inference not directly supported; the deadline is a decision deadline, not an outcome-settlement date, so this framing is weakly supported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_98@scope_655: +$65 (stopped by scope room); $65 left; ad_97@scope_655: no room (scope room exhausted); ad_98@scope_656: +$35 (stopped by scope room); $30 left

### case_38: PASS

- Decision: ad_67@scope_329; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_329: +$145 (stopped by budget); $0 left; ad_68@scope_329: no room (budget exhausted)

### case_41: PASS

- Decision: ad_147@scope_140; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_147@scope_140: +$135 (stopped by budget); $0 left; ad_21@scope_140: no room (budget exhausted)

### case_43: PASS

- Decision: ad_41@scope_333; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_41 'uses the entire scope cap of $160' — the scope cap is $160 and the allocation fills it, which is supported, but the phrasing conflates budget with scope cap; both are $160 so no factual error.; The rationale states ad_42 is unfunded 'because the budget is exhausted' — supported by allocation_steps, though it also has an $80 ad cap; not wrong, just incomplete.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_41@scope_333: +$160 (stopped by budget); $0 left; ad_42@scope_333: no room (budget exhausted)

### case_44: PASS

- Decision: ad_50@scope_1380; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says Cozy Cottage 'leads on contribution' but ad_50's per-unit contribution ($22) is lower than ad_51's ($25); the lead is driven by higher retained order volume and net value, not per-unit contribution — wording is slightly imprecise though the underlying numbers are correct.; Minor: 'keeps the larger cushion' is imprecise — both options have 15 additional events before failing, so the cushion is equal, not larger for ad_50.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_1380: +$125 (stopped by budget); $0 left; ad_51@scope_1380: no room (budget exhausted)

### case_46: PASS

- Decision: ad_58@scope_1082; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_1082: +$135 (stopped by budget); $0 left; ad_61@scope_1082: no room (budget exhausted)

### case_47: PASS

- Decision: ad_162@scope_177; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_162@scope_177: +$135 (stopped by budget); $0 left; ad_58@scope_177: no room (budget exhausted)

### case_48: PASS

- Decision: ad_160@scope_173; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 2}
- Step: allocation: ad_160@scope_173: +$130 (stopped by budget); $0 left; ad_54@scope_173: no room (budget exhausted)

### case_49: PASS

- Decision: ad_72@scope_666; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_666: +$150 (stopped by budget); $0 left; ad_71@scope_668: no room (budget exhausted)

### case_50: PASS

- Decision: ad_01@scope_287, ad_05@scope_288; $51 of $166 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_287: +$47 (stopped by ad cap); $119 left; ad_05@scope_288: +$68 (stopped by scope room); $51 left
- Step: excluded: ad_05@scope_287 (kit_eligibility_rejection_rate 14.29% misses the <= 12% limit)

### case_52: PASS

- Decision: ad_71@scope_191; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 2, 'get_delivery': 1}
- Step: allocation: ad_71@scope_191: +$150 (stopped by budget); $0 left; ad_167@scope_191: no room (budget exhausted)

### case_54: PASS

- Decision: ad_41@scope_336; $10 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_41@scope_336: booked the complete $150 block (ad-limit_713); projected 11 outcomes

### case_55: PASS

- Decision: ad_47@scope_338; $60 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit answer on whether to revise the next creative beyond the proposed test (the 'revise the next creative' question is only partly addressed); No priced/defined follow-up test option or cost line for the ad_46 test (acknowledged as absent, but the test plan is left incomplete); Creative recommendations credit ad_47's CTA, image, and copy as drivers of its 60 downloads at $5.28, but no comparison changed a single element alone, so these attributions are unsupported (peer/benchmark reasoning only); The comparison is proposed with no completed data, yet creative changes are recommended as if the funded ad's elements caused the outcome)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_47@scope_338: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_338 (settled count of 0 qualifying outcomes at the cutoff)

### case_57: PASS

- Decision: ad_28@scope_1085; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says the funded ad's history shows 84 households 'from 180 switch starts' — supported by event_counts (household_switch_started 180), but the counting rule is stated correctly elsewhere; no material error.; Minor: rationale calls ad_28 'the only eligible placement' — supported (scope_1085 eligible=1, others 0), but ad_29 is also fundable at the same scope; wording is slightly loose though the allocation logic (budget exhausted) is correct.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_1085: +$145 (stopped by budget); $0 left; ad_29@scope_1085: no room (budget exhausted)

### case_58: PASS

- Decision: ad_131@scope_241; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_241: +$120 (stopped by budget); $0 left
- Step: excluded: ad_184@scope_241 (primary result pending at the cutoff)

### case_59: PASS

- Decision: ad_101@scope_340; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_101@scope_340: booked the complete $135 block (ad-limit_737); projected 21 outcomes

### case_60: PASS

- Decision: ad_71@scope_343; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_71@scope_343: +$150 (stopped by budget); $0 left
- Step: excluded: ad_72@scope_342 (invalid_campaign_code_rate 11.0% misses the <= 10% limit)

### case_61: PASS

- Decision: ad_64@scope_1087; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation to "test a plainer first-session line" is framed as a hypothesis with no arms/pricing, which is acceptable, but the plan does not explicitly state that no evidence exists to show a plainer explanation would improve verified opens (it only says it cannot be priced/tested) — a minor gap in directly answering the 'would it improve' part.; The second creative recommendation's reason cites engagement metrics (2.7% CTR, 3.65% interaction rate on 37,632 impressions) as support for keeping the CTA/logos visible; these numbers are supported but do not actually justify the visibility recommendation, a weakly supported link.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_64@scope_1087: +$140 (stopped by budget); $0 left
- Step: excluded: ad_63@scope_1087 (not allowed: question placement rule not met)

### case_62: PASS

- Decision: ad_136@scope_675; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_136@scope_675: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_135@scope_674 (zero spend cap (ad-limit_138))

### case_63: PASS

- Decision: ad_28@scope_345; $14 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_345: booked the complete $131 block (ad-limit_707); projected 15 outcomes

### case_64: PASS

- Decision: ad_132@scope_1089; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 6}
- Step: allocation: ad_132@scope_1089: +$120 (stopped by budget); $0 left
- Step: excluded: ad_131@scope_1089 (not allowed: question placement rule not met)

### case_65: PASS

- Decision: ad_58@scope_347; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_347: +$135 (stopped by budget); $0 left; ad_61@scope_347: no room (budget exhausted)

### case_67: PASS

- Decision: ad_124@scope_349; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_349: +$155 (stopped by budget); $0 left; ad_123@scope_349: no room (budget exhausted)

### case_68: PASS

- Decision: ad_92@scope_1092; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says 'only its engagement rate of 2.97% is comparable' — the extract's comparability flags mark it 'not usable' and same_success_event false, so calling the engagement rate 'comparable' is a weak/overstated claim (it is a different event, not the client's outcome).; The rationale states 'The New York placement is ineligible' — supported by scope_1093 eligible=0, but the plan does not explicitly tie the qualifying order definition (paid, fulfilled, kept through return window) to the retained_eligible event beyond naming it; minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_92@scope_1092: +$125 (stopped by budget); $0 left; ad_93@scope_1092: no room (budget exhausted)

### case_70: PASS

- Decision: ad_92@scope_351; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit statement that the $125 can be committed before the 2026-09-26 booking deadline (deadline timing not addressed); Minor: rationale says the black-shoe ad 'gets nothing because the budget is exhausted' but also cites its $62.00 cap room; the real reason is budget exhaustion, which is correct, but the framing could confuse cap room with available budget; Minor: 'no room left' for ad_92 refers to return-rate headroom (0 additional events before fail), which is accurate but could be clearer that it is secondary-metric headroom, not budget)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_351: +$125 (stopped by budget); $0 left; ad_93@scope_351: no room (budget exhausted)

### case_71: PASS

- Decision: ad_200@scope_1094; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_200@scope_1094: +$150 (stopped by budget); $0 left
- Step: excluded: ad_201@scope_1094 (not allowed: ad-limit_820 placement rule not met)

### case_72: PASS

- Decision: ad_85@scope_1097; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation's reason states the funded Flipkart ad 'currently shows one polo shirt on a model against a plain backdrop,' but the media summary describes a polo shirt with black bottoms and a grid pattern (not clearly a single item), and the peer creative is described as '3 pieces forming 1 clothing set' — the 'complete outfit' framing is a reasonable inference but the 'one polo shirt' characterization is a slight overstatement of the media summary.; The rationale says the peer's 2.51% interaction rate is 'context only' — supported, but the plan does not explicitly note that the peer's engagement event (engagement_interaction) is a different success event than the client's first-order objective, which is the core reason Meesho cannot set an engagement target; the stated reasons (peer ad, out of scope, mismatched window) are supported but the event-definition mismatch is the more direct justification.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_85@scope_1097: +$120 (stopped by budget); $0 left; ad_86@scope_1097: no room (budget exhausted)

### case_73: PASS

- Decision: ad_135@scope_1100; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_1100: +$125 (stopped by budget); $0 left; ad_136@scope_1100: no room (budget exhausted)

### case_74: PASS

- Decision: ad_127@scope_352; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_352: +$160 (stopped by budget); $0 left; ad_128@scope_352: no room (budget exhausted)

### case_75: PASS

- Decision: ad_54@scope_1102; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_54@scope_1102: +$130 (stopped by budget); $0 left
- Step: excluded: ad_55@scope_1102 (not allowed: ad-limit_641 placement rule not met)

### case_76: PASS

- Decision: ad_23@scope_353; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_23@scope_353: +$135 (stopped by budget); $0 left
- Step: excluded: ad_21@scope_353 (approved_poster_share_of_qr_entries 83.33% misses the >= 88% limit)

### case_77: PASS

- Decision: ad_158@scope_167; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_158@scope_167: +$120 (stopped by budget); $0 left; ad_46@scope_167: no room (budget exhausted)

### case_78: PASS

- Decision: ad_219@scope_1104; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_219@scope_1104: +$125 (stopped by budget); $0 left
- Step: excluded: ad_218@scope_1104 (not allowed: ad-limit_928 placement rule not met)

### case_80: PASS

- Decision: ad_178@scope_221; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 2}
- Step: allocation: ad_178@scope_221: +$140 (stopped by budget); $0 left; ad_107@scope_221: no room (budget exhausted)

### case_81: PASS

- Decision: ad_123@scope_355; $0 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of which option counts as unproven (neither is unproven; both have confirmed outcomes above the 10-outcome gate) — the gate is discussed but the 'unproven' framing is not directly resolved; Claims ad_124 is 'held at $0 because the budget is exhausted and its ad cap of $77.00 would leave $77.00 of room unused anyway' — the cap room of $77.00 is real, but the phrasing implies the cap is a reason not to fund it, which is muddled; the actual binding reason is budget exhaustion; Says 'No results are pending; all counts are settled' — supported (outcome_count_status settled), acceptable)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_355: +$155 (stopped by budget); $0 left; ad_124@scope_355: no room (budget exhausted)

### case_82: WARN

- Decision: ad_135@scope_1381, ad_136@scope_1382; $15 of $125 unallocated; 2 options evaluated.
- Judge: 2/5 (Rationale says the West Coast ad 'stops at the shared $110 cap covering both ads' — but the shared cap is $110 total and the allocation is $72 + $38 = $110, so the shared cap is what binds the total; however the rationale also claims the West Coast placement 'still has $15 of room under its own $53 cap' while simultaneously saying it stopped at the shared cap, which is internally inconsistent about which constraint stopped ad_136 (computed allocation_steps says ad_136 was stopped by the shared cap, leaving $15).; Rationale states the shared cap 'rises to $125 only on 2026-10-10' — the $125 figure is the future ad-limit_492 cap for ad_135, not a shared cap; the shared cap value of $125 is not supported by the facts (the question gives shared cap $133 on 2026-09-29 and $110 on 2026-10-05; no $125 shared cap exists).)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2}
- Step: allocation: ad_135@scope_1381: +$72 (stopped by ad cap); $53 left; ad_136@scope_1382: +$38 (stopped by shared cap ad_135+ad_136); $15 left

### case_83: PASS

- Decision: ad_76@scope_356; $78 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative recommendation for the CTA cites '452 test drives booked' as if it were the outcome of the 'Book Now' button; 452 is the test_drive_booked event count, not a causal result of the CTA, and the comparison did not vary the CTA alone.; The new-creative-brief reason attributes the $11.59 cost per outcome to combining outdoor scene, E-Tech naming and booking CTA, but no comparison isolated those elements, so the causal credit is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_76@scope_356: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_75@scope_356 (primary result pending at the cutoff)

### case_85: PASS

- Decision: ad_97@scope_213; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_213: +$130 (stopped by budget); $0 left
- Step: excluded: ad_174@scope_213 (seven_day_uninstall_rate pending at the cutoff)

### case_86: PASS

- Decision: ad_208@scope_1106; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the 6-second version's "$160 cap room is unused because the budget is exhausted" — supported, but the plan never explicitly states that ad_209 is not funded today beyond this; minor.; The creative recommendation for ad_209 borrows a peer-style framing idea; it is correctly labeled as inspiration only and not funded, so acceptable, but it is a competitor/other-variant idea rather than a test on the rollout-ready creative.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_video_segments': 2}
- Step: allocation: ad_208@scope_1106: +$160 (stopped by budget); $0 left; ad_209@scope_1106: no room (budget exhausted)

### case_87: PASS

- Decision: ad_12@scope_360; $65 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_12@scope_360: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_13@scope_360 (primary result pending at the cutoff)

### case_88: PASS

- Decision: ad_01@scope_289, ad_05@scope_290; $17 of $166 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of the decision if the January 31 result deadline cannot be met (the plan says the deadline is met, so no fallback is given; the question asked for the decision in that case); Creative recommendation for ad_05 attributes the Chicago ad's 33.33% conversion to the absence of a model-check prompt and proposes adding the New York copy's prompt, but the comparison does not isolate that element alone (copy/CTA differ alongside image), so crediting the model-check prompt as the cause is not a clean single-element comparison; The ad_01 creative recommendation contrasts the in-home scene with the studio tipping-dresser image, but the rejected New York option (ad_05@scope_289) differs by ad variant, not by image element alone, so the image-scene attribution is weakly supported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_289: +$81 (stopped by ad cap); $85 left; ad_05@scope_290: +$68 (stopped by scope room); $17 left
- Step: excluded: ad_05@scope_289 (kit_eligibility_rejection_rate 14.29% misses the <= 12% limit)

### case_89: PASS

- Decision: ad_33@scope_154; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 3}
- Step: allocation: ad_33@scope_154: +$150 (stopped by budget); $0 left
- Step: excluded: ad_153@scope_154 (eligible_case_return_rate pending at the cutoff)

### case_90: PASS

- Decision: ad_09@scope_683; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_683: +$125 (stopped by budget); $0 left; ad_11@scope_683: no room (budget exhausted)

### case_91: PASS

- Decision: ad_58@scope_313, ad_61@scope_314; $27 of $174 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_313: +$83 (stopped by ad cap); $91 left; ad_61@scope_314: +$64 (stopped by scope room); $27 left
- Step: excluded: ad_61@scope_313 (two_channel_publication_failure_rate 14.75% misses the <= 12% limit)

### case_93: PASS

- Decision: ad_214@scope_1108; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_214@scope_1108: +$155 (stopped by budget); $0 left
- Step: excluded: ad_215@scope_1108 (not allowed: ad-limit_904 placement rule not met)

### case_94: PASS

- Decision: ad_71@scope_692; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_71@scope_692: +$150 (stopped by budget); $0 left; ad_72@scope_690: no room (budget exhausted)

### case_99: PASS

- Decision: ad_67@scope_1111; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_1111: +$145 (stopped by budget); $0 left; ad_68@scope_1111: no room (budget exhausted)

### case_100: PASS

- Decision: ad_127@scope_1383, ad_128@scope_1384; $0 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_127 (keep product on screen 00:02.4–00:05.3) and the end-card CTA recommendation are not tied to the draft question about an isolated first-flavor shot; they are plausible but the rationale for the product-visibility change cites cost per order rather than a comparison finding, so the causal framing is weak.; The comparison's held_fixed list includes 'Spend per arm' and 'Ad copy' which are reasonable but the comparison is proposed only; the plan correctly notes no completed comparison or priced test terms exist, so it should not affect today's spend — this is handled correctly.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3}
- Step: allocation: ad_127@scope_1383: +$95 (stopped by ad cap); $65 left; ad_128@scope_1384: +$65 (stopped by budget); $0 left
- Step: excluded: ad_129@scope_1383 (featured_bar_substitution_rate 15.38% misses the <= 10% limit)

### case_101: PASS

- Decision: ad_102@scope_1113; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_102@scope_1113: +$135 (stopped by budget); $0 left
- Step: excluded: ad_101@scope_1113 (not allowed: ad-limit_653 placement rule not met)

### case_102: PASS

- Decision: ad_13@scope_361; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_13@scope_361: +$130 (stopped by budget); $0 left; ad_12@scope_361: no room (budget exhausted)

### case_103: PASS

- Decision: ad_55@scope_1115; $22 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_55@scope_1115: +$108 (stopped by ad cap); $22 left
- Step: excluded: ad_54@scope_1115 (not allowed: ad-limit_647 placement rule not met)

### case_106: PASS

- Decision: ad_117@scope_1118; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 8, 'get_video_segments': 2}
- Step: allocation: ad_117@scope_1118: +$150 (stopped by budget); $0 left; ad_118@scope_1118: no room (budget exhausted)

### case_107: PASS

- Decision: ad_156@scope_160; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_video_segments': 3}
- Step: allocation: ad_156@scope_160: +$160 (stopped by budget); $0 left; ad_41@scope_160: no room (budget exhausted)

### case_109: PASS

- Decision: ad_61@scope_366; $68 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_58 attributes ad_61's success to the preview-and-checklist copy, but the comparison varied only the creative element in a proposed (not run) test; crediting the copy element as the cause of ad_61's 44 outcomes/3.28% CTR vs 2.05% is a cross-ad inference, not a controlled single-element comparison.; The ad_58 comparison arm is described as 'ad_58 revised creative' vs 'ad_58 current creative' with spend per arm held fixed, but no priced test option is recorded; the plan itself notes results would arrive after the 2026-04-10 deadline, so the comparison is proposed only — acceptable but the creative recommendation's causal 'reason' overstates support.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_61@scope_366: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_58@scope_366 (settled count of 0 qualifying outcomes at the cutoff)

### case_111: PASS

- Decision: ad_140@scope_370; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_140@scope_370: +$130 (stopped by budget); $0 left
- Step: excluded: ad_139@scope_370 (workflow_verification_failure_rate 13.0% misses the <= 12% limit)

### case_112: PASS

- Decision: ad_172@scope_204; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2}
- Step: allocation: ad_172@scope_204: +$120 (stopped by budget); $0 left; ad_85@scope_204: no room (budget exhausted)

### case_113: PASS

- Decision: ad_58@scope_311, ad_61@scope_312; $65 of $174 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of the success event definition (workspace counts once first announcement is confirmed live on both assigned channels) as the outcome being optimized; No explicit statement that the comparison is a text-only A/B test isolating the workspace prompt copy (it is implied but the 'text-only' framing of the test arms is only in held_fixed); Creative recommendation attributes the checklist line as 'the one copy element worth isolating' and cites the Pacific ad_61's 10.0% failure rate vs Eastern ad_58's 9.43% as if the checklist drove the difference, but the two ads differ in placement/region and audience, so the comparison does not isolate the checklist element alone — this violates the rule that a creative element is credited only when a comparison changed that element alone; The creative reason cites outcomes per $100 (18.35 vs 23.85) as evidence for the checklist, but the Eastern ad_58 actually has the higher outcomes per $100, undercutting the stated rationale)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_311: +$45 (stopped by ad cap); $129 left; ad_61@scope_312: +$64 (stopped by scope room); $65 left
- Step: excluded: ad_61@scope_311 (two_channel_publication_failure_rate 14.75% misses the <= 12% limit)

### case_114: WARN

- Decision: ad_81@scope_372; $0 of $160 unallocated; 2 options evaluated.
- Judge: 2/5 (Claims ad_81 is 'the only option with a signed in-force spend limit' — the only in-force limit in the data is ad-limit_80 on ad_82 (cap 80.0), not ad_81; this is contradicted by the facts.; Claims ad_81 'uses the entire $160 scope cap with $0 left over' — the scope cap is $160 and the allocation is $160, but the rationale frames the cap as belonging to ad_81's limit, which is unsupported; the in-force limit is on ad_82.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_372: +$160 (stopped by budget); $0 left; ad_82@scope_372: no room (budget exhausted)

### case_115: PASS

- Decision: ad_09@scope_704; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_704: +$125 (stopped by budget); $0 left; ad_11@scope_705: no room (budget exhausted)

### case_116: PASS

- Decision: ad_72@scope_373; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_373: +$150 (stopped by budget); $0 left; ad_71@scope_374: no room (budget exhausted)

### case_117: PASS

- Decision: ad_21@scope_706; $0 of $135 unallocated; 4 options evaluated.
- Judge: 4/5 (Rationale says the West Midlands scope is 'ineligible' and the second London scope has a '$0 cap' — both supported — but it also implies ad_21@scope_706 is 'the only eligible placement with cap room' while ad_23@scope_706 is fundable with $135 cap room; the plan does not explicitly note that ad_23@scope_706 was passed over on efficiency (higher $7.75 cost per outcome) rather than ineligibility, which is a minor clarity gap.; The rationale cites $8.72 and $3.32 for the capped-out scope as comparison figures; these are supported by computed values, but the $3.32 option is cheaper than the funded $4.10, so the plan should clarify that it is excluded by the $0 cap rather than by efficiency — the exclusion is stated but the tension is not made explicit.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_21@scope_706: +$135 (stopped by budget); $0 left; ad_23@scope_706: no room (budget exhausted)
- Step: excluded: ad_21@scope_707 (request rule: max_spend_usd is 0.0; no spend can be booked); ad_23@scope_707 (request rule: max_spend_usd is 0.0; no spend can be booked)

### case_118: PASS

- Decision: ad_38@scope_376; $78 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_38@scope_376: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_37@scope_376 (primary result pending at the cutoff)

### case_119: PASS

- Decision: ad_55@scope_377; $65 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what should happen to the current test (e.g., whether to continue, pause, or hold ad_55's line) beyond the follow-up proposal; No explicit confirmation that the follow-up test is conditional on the settled-zero cohort (it is stated, but the 'what should happen to the test' framing is only partly addressed); Creative recommendations attribute the funded ad's performance to specific elements (headline framing, CTA, dashboard proof point) without a controlled comparison that changed that element alone; the plan itself notes no completed A/B comparison was supplied, so these are weakly supported as causal claims; The comparison is marked 'proposed' with a null comparison_id, which is acceptable, but the creative reasons imply element-level causality that the evidence does not establish)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_55@scope_377: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_54@scope_377 (settled count of 0 qualifying outcomes at the cutoff)

### case_121: PASS

- Decision: ad_92@scope_319, ad_93@scope_320; $62 of $184 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says the California ad is 'the stronger performer at $3.54 per retained order' but the unfunded ad_93@scope_319 has a lower cost per outcome ($2.79); the claim is only true among the funded pair, which is not stated explicitly.; Minor: the rationale states 'results must settle within the three-day decision window' as an inference; the brief states no review date, so this is a reasonable but slightly overstated framing rather than a stated fact.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_319: +$52 (stopped by ad cap); $132 left; ad_93@scope_320: +$70 (stopped by scope room); $62 left
- Step: excluded: ad_93@scope_319 (eligible_air_monarch_iv_return_rate 13.11% misses the <= 10% limit)

### case_122: PASS

- Decision: ad_101@scope_326, ad_102@scope_325; $37 of $176 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of the qualifying-order metric definition (fulfilled featured tiramisu drink orders, deduplicated by order ID) as requested; Creative recommendation for ad_101 proposes changing two elements at once (drink focus/lead cup AND enlarging the oolong cup), so any result could not be credited to a single element; also ad_101@scope_325 is excluded and ad_101@scope_326 is a funded rollout placement, not a test arm, so recommending a change to it is not a valid test design; The ad_101 recommendation's reason attributes the Orange County ad's 6.67% vs Los Angeles 10.71% difference to the oolong-vs-matcha focus, but these differ in region/scope as well as creative, so the comparison does not isolate that element)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_102@scope_325: +$68 (stopped by ad cap); $108 left; ad_101@scope_326: +$71 (stopped by scope room); $37 left
- Step: excluded: ad_101@scope_325 (paid_pickup_cancellation_rate 10.71% misses the <= 8% limit)

### case_123: PASS

- Decision: ad_176@scope_217; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 2}
- Step: allocation: ad_176@scope_217: +$135 (stopped by budget); $0 left; ad_102@scope_217: no room (budget exhausted)

### case_124: PASS

- Decision: ad_114@scope_381; $73 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_381: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_113@scope_381 (settled count of 0 qualifying outcomes at the cutoff)

### case_126: PASS

- Decision: ad_199@scope_1120; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The follow-up test's proposed change (lengthening the opening group-chat card) is not the same as the creative recommendation's stated change (keeping it slightly longer) — consistent, but the test varies the length of the opening card while the recommendation frames it as 'keep it on screen slightly longer'; minor ambiguity, not a factual error.; The creative recommendation for ad_199's build prompt/dashboard cites video-segment_548 (00:03.7–00:05.2) as 'the highest in the played window' with 0.64 CTA per 100 starts, but segment_547 also has 0.64 — a tie, so 'highest' is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_delivery': 2, 'get_video_segments': 4}
- Step: allocation: ad_199@scope_1120: booked the complete $145 block (ad-limit_807); projected 9 outcomes
- Step: excluded: ad_198@scope_1120 (not allowed: ad-limit_808 placement rule not met)

### case_127: PASS

- Decision: ad_196@scope_1122; $0 of $145 unallocated; 2 options evaluated.
- Judge: 3/5 (The follow-up A/B test does not keep the CTA fixed as the question requires; it varies the CTA (Learn More vs Shop Now), which contradicts the instruction to hold the approved CTA fixed and change only one element; The proposed follow-up test varies the call-to-action button, but the question requires keeping the approved CTA fixed and making a single change to the rollout-ready creative; the test as written changes the CTA rather than a creative element; The new creative brief cites a reference timestamp '00:01.1–00:04.0' for the 'Same phones. New plan.' on-screen text, which does not match the supported played window (00:01.7–00:05.4) or the gate reference (00:01.7–00:05.4))
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_196@scope_1122: +$145 (stopped by budget); $0 left
- Step: excluded: ad_197@scope_1122 (not allowed: ad-limit_796 placement rule not met)

### case_128: PASS

- Decision: ad_09@scope_133; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_133: +$125 (stopped by budget); $0 left
- Step: excluded: ad_145@scope_133 (late_gift_fulfillment_rate pending at the cutoff)

### case_129: PASS

- Decision: ad_25@scope_383; $70 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_25@scope_383: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_24@scope_383 (primary result pending at the cutoff)

### case_131: PASS

- Decision: ad_09@scope_1125; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation's reason cites the client Watch ad's CTR (2.95%) and interaction rate (3.69%) against the peer's 4.5%/5.85%, but these are different success events and the peer is only an engagement reference; the comparison is presented as if directly comparable, which is weakly supported.; The second creative recommendation (on-image CTA) is not tied to a peer-inspired detail from delivery_2024; it is a general fix, so it slightly overstates the 'one idea from the peer creative' framing (though the first recommendation does satisfy that ask).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 3}
- Step: allocation: ad_09@scope_1125: +$125 (stopped by budget); $0 left; ad_11@scope_1125: no room (budget exhausted)

### case_132: PASS

- Decision: ad_09@scope_1127; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 5}
- Step: allocation: ad_09@scope_1127: +$125 (stopped by budget); $0 left
- Step: excluded: ad_11@scope_1127 (not allowed: question placement rule not met)

### case_133: PASS

- Decision: ad_54@scope_1130; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale says ad_54 is 'the only eligible placement' and that 'the other two placements are not eligible today,' but the facts show ad_55@scope_1130 is fundable/eligible (fundable: true, cap room $130); only scope_1129 and scope_1131 have eligible: 0. The correct statement is that ad_55 is eligible but unfunded because the budget was exhausted.; Rationale calls ad_55 'the other Northeast ad' — accurate as a region label, but the 'not eligible' framing is the unsupported part.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_1130: +$130 (stopped by budget); $0 left; ad_55@scope_1130: no room (budget exhausted)

### case_134: PASS

- Decision: ad_148@scope_142; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2, 'get_video_segments': 2}
- Step: allocation: ad_148@scope_142: +$135 (stopped by budget); $0 left; ad_21@scope_142: no room (budget exhausted)

### case_135: PASS

- Decision: ad_61@scope_384; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_61@scope_384: +$135 (stopped by budget); $0 left; ad_58@scope_384: no room (budget exhausted)

### case_138: PASS

- Decision: ad_21@scope_295, ad_23@scope_296; $46 of $181 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_21@scope_295: +$58 (stopped by ad cap); $123 left; ad_23@scope_296: +$77 (stopped by scope room); $46 left
- Step: excluded: ad_23@scope_295 (rejected_eligible_area_claim_rate 10.17% misses the <= 8% limit)

### case_139: PASS

- Decision: ad_42@scope_386; $80 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_42@scope_386: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_41@scope_386 (primary result pending at the cutoff)

### case_140: PASS

- Decision: ad_113@scope_1133; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_113@scope_1133: +$145 (stopped by budget); $0 left; ad_114@scope_1133: no room (budget exhausted)

### case_141: PASS

- Decision: ad_101@scope_387; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_101@scope_387: +$135 (stopped by budget); $0 left
- Step: excluded: ad_102@scope_387 (paid_pickup_cancellation_rate 9.0% misses the <= 8% limit)

### case_142: PASS

- Decision: ad_127@scope_1136; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_1136: +$160 (stopped by budget); $0 left; ad_128@scope_1136: no room (budget exhausted)

### case_143: PASS

- Decision: ad_113@scope_1385, ad_114@scope_1386; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_114 attributes its weaker cost per outcome ($9.40 vs $6.08) partly to the closing frames lacking a verify/publish instruction, but no comparison isolating that element was run, so the causal link is weakly supported.; The new-creative-brief recommendation cites the 19.23% and 11.7% share of starters reaching a verified first published project as something a new scene 'should lift' — that is a projection, not a supported finding.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2}
- Step: allocation: ad_113@scope_1385: +$82 (stopped by ad cap); $63 left; ad_114@scope_1386: +$63 (stopped by budget); $0 left

### case_145: PASS

- Decision: ad_92@scope_389; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_389: booked the complete $125 block (ad-limit_749); projected 18 outcomes

### case_147: PASS

- Decision: ad_55@scope_391; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_55@scope_391: +$130 (stopped by budget); $0 left
- Step: excluded: ad_54@scope_391 (qualified_demo_no_show_rate 21.0% misses the <= 20% limit)

### case_148: PASS

- Decision: ad_47@scope_722; $60 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale states the Northeast ad's '$80 scope cap' is unusable; the scope cap is 80.0 but the binding constraint is the $0.0 ad cap (ad-limit_181), and the phrasing could imply the scope cap itself is zero — minor imprecision, not a factual error.; Rationale says 'No pending results affect this decision' — supported since outcome counts are settled and the only future item (ad-limit_182 on 2026-08-24) is correctly noted as after the deadline.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_47@scope_722: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_721 (zero spend cap (ad-limit_181))

### case_149: PASS

- Decision: ad_131@scope_393; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_393: +$120 (stopped by budget); $0 left; ad_132@scope_393: no room (budget exhausted)

### case_150: WARN

- Decision: ad_50@scope_723, ad_51@scope_724; $28 of $125 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck's credit for the Country Home video (ad_51) 'does not hold up' and that only 136 of 184 credited outcomes are settled qualifying orders. But the deck credit fact applies to ad_51 in the Northeast (scope_723), not the Midwest placement being funded; the plan conflates the two and misattributes the discrepancy.; The rationale says 'both funded placements have settled counts, so cost per outcome is real ($3.20 and $5.59)' — these match computed values, but the framing that the deck credit is invalid for the funded Midwest placement is unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_723: +$62 (stopped by scope room); $63 left; ad_51@scope_723: no room (scope room exhausted); ad_51@scope_724: +$35 (stopped by scope room); $28 left

### case_151: PASS

- Decision: ad_124@scope_394; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_394: +$155 (stopped by budget); $0 left
- Step: excluded: ad_123@scope_394 (coastal_collection_return_rate 9.0% misses the <= 8% limit)

### case_152: PASS

- Decision: ad_33@scope_1139; $0 of $150 unallocated; 2 options evaluated.
- Judge: 3/5 (The eligible retained Stack Leatherette order count from delivery_2043 after cancellations, returns, and the return window is not explicitly stated as zero/not available — the plan says it cannot give a retained-order count but does not directly answer the count question; Minor: the plan does not explicitly state the delivery_2043 retained eligible order count (0, since only outbound_click was reported), leaving that part of the question only implicitly answered)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_1139: +$150 (stopped by budget); $0 left; ad_34@scope_1139: no room (budget exhausted)

### case_153: PASS

- Decision: ad_54@scope_309, ad_55@scope_310; $43 of $196 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_55 cites a quote ("Trace changes by provider and model.") that does not appear in the provided ad_55 copy; the actual copy references a clearer view of connected AI spend and a demo CTA.; The ad_54 creative recommendation quotes a headline/subheadline ("AI costs. Clearer ownership." / "See spend by team, project or key where available.") that is not present in the provided ad_54 ad_copy, so the reference is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_309: +$80 (stopped by ad cap); $116 left; ad_55@scope_310: +$73 (stopped by scope room); $43 left
- Step: excluded: ad_55@scope_309 (qualified_demo_no_show_rate 23.33% misses the <= 20% limit)

### case_155: PASS

- Decision: ad_123@scope_398; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says the QuietComfort ad 'has $155 of cap room' — supported (cap_room_after_allocation_usd 155.0) — but does not note that ad_124's own return rate (6.32%, 12 of 190) also meets the limit; not an error, just incomplete framing.; The '32.79% of placed Coastal orders (160 of 488)' figure is supported by event_shares_pct, but it is presented as the general explanation for the placed-vs-final gap while the same metric for ad_124 is 58.95%; the explanation is scoped to ad_123 only, which is acceptable but could be clearer.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_398: +$155 (stopped by budget); $0 left; ad_124@scope_398: no room (budget exhausted)

### case_156: WARN

- Decision: ad_09@scope_725, ad_11@scope_726; $28 of $125 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credit: the deck credited 187 to ad_11 in Twin Cities (planning_deck_credited_outcomes 187, 121 settled = 64.71%), not to the AirPods ad in Chicago. The analyst says 'only 121 of the 187 credited units (64.71%) are settled' for the AirPods ad, but the 121/187 figure belongs to ad_11@scope_725, and the funded AirPods option is ad_11@scope_726 with 88 outcomes.; The rationale claims 'Twin Cities is capped at $62 and Chicago at $35, so $28 stays unallocated because no approved placement has room left.' This is wrong: ad_11@scope_725 has cap_room_after_allocation_usd 62.0 and is fundable, so an approved placement does have room; the $28 is unallocated because the analyst chose not to fund it, not because no room exists.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_725: +$62 (stopped by scope room); $63 left; ad_11@scope_725: no room (scope room exhausted); ad_11@scope_726: +$35 (stopped by scope room); $28 left

### case_157: PASS

- Decision: ad_98@scope_1141; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_98@scope_1141: +$130 (stopped by budget); $0 left
- Step: excluded: ad_97@scope_1141 (not allowed: question placement rule not met)

### case_158: PASS

- Decision: ad_123@scope_1387; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_1387: +$155 (stopped by budget); $0 left; ad_124@scope_1387: no room (budget exhausted)

### case_160: PASS

- Decision: ad_21@scope_1144; $0 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_21 proposes adding a 'free gift, delivered to their door' line and earlier claim prompt, but the reason cites the peer's delivery message; the ad_21 copy already contains 'send a free gift, in secret, to someone special' and the media summary shows a postal worker speaking that line, so the claim that the London video has 'no product or delivery promise' is only partly supported (it lacks a delivery promise but does have a gift promise).; The second creative recommendation has ad_variant_id null and source_id ad_20 (the peer), which is fine as an idea source, but it is framed as a 'new creative brief' rather than tied to a client variant; acceptable but slightly loose.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_21@scope_1144: +$135 (stopped by budget); $0 left; ad_23@scope_1144: no room (budget exhausted)

### case_161: PASS

- Decision: ad_92@scope_208; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says the incumbent has 'only 3 events of cushion' and that 3 more returns would push it to 9.53% — the computed data shows additional_events_before_fail = 3 and rate_if_one_more_event_pct = 9.53, so the 9.53% figure corresponds to one more event, not three; the cushion claim is supported but the rate framing is slightly imprecise.; Minor: the rationale describes the latest returns review as removing seven returned orders 'from the second treatment block,' which matches delivery_649's reconciliation note, but the plan does not reconcile that delivery_649's retained count (83) differs from the option-level count (113) — a small clarity gap rather than an error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 3, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_208: +$125 (stopped by budget); $0 left
- Step: excluded: ad_173@scope_208 (eligible_air_monarch_iv_return_rate 10.46% misses the <= 10% limit)

### case_162: PASS

- Decision: ad_75@scope_1146; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_75@scope_1146: booked the complete $155 block (ad-limit_686); projected 24 outcomes
- Step: excluded: ad_76@scope_1146 (request rule: Direct dealer-calendar bookings are a separate placement, so this Book Now unit is not the consideration-page unit to reserve.)

### case_164: PASS

- Decision: ad_01@scope_400; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale asserts the operational dashboard export shows 27 as a rolling 14-day submission count including repeat households and pending checks; the provided facts only establish that the dashboard is newer/operational and cannot be used, not the specific figure 27 or its composition.; Minor: the rationale's characterization of ad_01 as a 'family-context' ad is not clearly supported by the creative copy, which is model-check/kit-request focused.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 9}
- Step: allocation: ad_01@scope_400: +$120 (stopped by budget); $0 left; ad_05@scope_400: no room (budget exhausted)

### case_165: PASS

- Decision: ad_135@scope_1388, ad_136@scope_1389; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_136 (replacing 'Sign Up' with 'Open the starter exercise') credits a CTA change as the next step based on a cost comparison between two different ads, but the cost gap ($7.30 vs $4.56) reflects many differences between the ads, not the CTA alone; the comparison did not change that element alone, so the causal framing is weakly supported.; The ad_135 creative recommendation's reason cites the ad's copy telling viewers to check the assigned change passes the exercise tests, but the ad_135 copy shown ('Run one prompt across multiple models... Review demos, not diffs.') does not contain that instruction; that language appears in ad_136's copy, so the stated rationale is not supported by the provided creative copy.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_135@scope_1388: +$72 (stopped by ad cap); $53 left; ad_136@scope_1389: +$53 (stopped by budget); $0 left

### case_166: PASS

- Decision: ad_179@scope_223; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_179@scope_223: +$145 (stopped by budget); $0 left; ad_113@scope_223: no room (budget exhausted)

### case_168: PASS

- Decision: ad_29@scope_404; $73 of $145 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what should happen to the follow-up test beyond 'proposed, not booked' — e.g., whether to run it now, hold it, or gate it on the settled-zero condition (the condition is confirmed but the disposition is vague); No explicit answer to whether the next creative should be revised (the client's core question) — recommendations are given but the yes/no revision decision is not stated; Creative recommendation for ad_28 'call to action' claims the still image shows no CTA and contrasts it with the video's visible CTA, but the comparison is not a controlled single-element change (the video differs in motion, copy, and format), so crediting the CTA for the 60 outcomes is weakly supported; The 'headline / copy' recommendation attributes the still image's 0 outcomes to its 'see whether you qualify' framing versus the video's copy, but multiple elements differ between the two ads, so this single-element attribution is unsupported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 1}
- Step: allocation: ad_29@scope_404: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_28@scope_404 (settled count of 0 qualifying outcomes at the cutoff)

### case_169: PASS

- Decision: ad_47@scope_733; $0 of $120 unallocated; 4 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_47@scope_733: +$120 (stopped by budget); $0 left; ad_46@scope_733: no room (budget exhausted)
- Step: excluded: ad_46@scope_732 (zero scope spend cap); ad_47@scope_732 (zero scope spend cap)

### case_170: PASS

- Decision: ad_107@scope_1149; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The comparison arm 'Stripe video with on-screen test-mode walkthrough' and the held-fixed element 'copy' are not directly evidenced in the provided creative summaries (ad_107 media summary is truncated), so the comparison's fixed-element claim is only weakly supported.; The creative recommendation for the product demo segment cites a timestamp (00:05.8–00:13.5) that does not appear in the provided computed creative details, so that specific detail is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_107@scope_1149: +$140 (stopped by budget); $0 left; ad_108@scope_1149: no room (budget exhausted)

### case_171: PASS

- Decision: ad_68@scope_1151; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_68@scope_1151: +$145 (stopped by budget); $0 left
- Step: excluded: ad_67@scope_1151 (not allowed: question placement rule not met)

### case_172: PASS

- Decision: ad_76@scope_406; $78 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what should happen to the test beyond the conditional follow-up (e.g., whether to hold/not book now is stated, but the 'what should happen to the test' is only partially addressed); Creative recommendations attribute ad_76's performance to individual elements (image scene, CTA, headline) even though no comparison changed one element alone; the analyst's own comparison is only 'proposed', so crediting specific elements as causes is unsupported; The CTA recommendation cites CTR 3.84% vs 1.94% as if it explains conversion, but CTR is not the success event and no isolated test supports the causal claim)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_76@scope_406: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_75@scope_406 (settled count of 0 qualifying outcomes at the cutoff)

### case_173: PASS

- Decision: ad_68@scope_736; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_68@scope_736: +$145 (stopped by budget); $0 left; ad_67@scope_736: no room (budget exhausted)

### case_175: PASS

- Decision: ad_140@scope_742; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_140@scope_742: +$130 (stopped by budget); $0 left; ad_139@scope_742: no room (budget exhausted)

### case_176: PASS

- Decision: ad_41@scope_1154; $0 of $160 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of which client spend still makes sense beyond the funded ad_41 allocation (e.g., that ad_42 has $160 cap room but is not funded because the budget is exhausted); Claims ad_42 'had no budget room left' — the computed data show ad_42 has cap_room_after_allocation_usd of 160.0; it was unfunded because the request budget was exhausted, not because it lacked cap room; Calls the 4.4% interaction rate a 'safe engagement reference' from delivery_2064, but the extract is marked not usable and reports a different event/window; presenting it as a safe reference is weakly supported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_41@scope_1154: +$160 (stopped by budget); $0 left; ad_42@scope_1154: no room (budget exhausted)

### case_177: PASS

- Decision: ad_50@scope_408; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the plan says the 11-confirmed-outcome rule is met because the funded ad has 22 settled outcomes and the unfunded ad has 13, but the rule applies to funding an unproven option; the unfunded ad is not being funded, so citing its 13 outcomes is slightly beside the point (though not wrong).; The plan does not explicitly note that the ad_51 ad-cap limit ($62.00) is in force and would constrain ad_51 if it were funded; it only mentions the $62.00 room, which is accurate but omits the cap context.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_408: +$125 (stopped by budget); $0 left; ad_51@scope_408: no room (budget exhausted)

### case_178: PASS

- Decision: ad_46@scope_744; $0 of $120 unallocated; 4 options evaluated.
- Judge: 3/5 (The rationale describes ad_46's creative as 'the woman installing a gold NVIDIA server bezel'; the computed media_summary only lists colors/materials (champagne-gold bezels, black rack frames, black long-sleeve top and headband) and does not support a person installing a bezel.; The rationale says 'the higher-CTR placements convert far fewer submissions into confirmed downloads' — this is a comparison across placements, but computed.wants shows comparisons were not requested; more importantly it is an unsupported comparative claim (the CTR-to-conversion relationship is not established by the given facts).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_744: +$120 (stopped by budget); $0 left; ad_47@scope_744: no room (budget exhausted)
- Step: excluded: ad_46@scope_745 (zero scope spend cap); ad_47@scope_745 (zero scope spend cap)

### case_179: PASS

- Decision: ad_09@scope_409; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_409: +$125 (stopped by budget); $0 left; ad_11@scope_409: no room (budget exhausted)

### case_180: PASS

- Decision: ad_50@scope_411; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_411: +$125 (stopped by budget); $0 left; ad_51@scope_411: no room (budget exhausted)

### case_182: PASS

- Decision: ad_54@scope_307, ad_55@scope_308; $63 of $196 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says the Northeast ad_54 is 'the stronger of the two on the primary metric at $4.08 versus $5.10 for the West Coast ad,' but the excluded Northeast ad_55@scope_307 actually has the lowest cost per outcome at $3.19; the comparison is only between the two funded placements, which is defensible but the wording 'the two' is slightly ambiguous.; The creative recommendation for ad_54 references an image headline/subheadline ('AI costs. Clearer ownership.' / '$884K spent this week' / 'Opus 4.6 / Highest spend') that is not present in the provided media_summary, so that specific creative detail is not supported by the evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_54@scope_307: +$60 (stopped by ad cap); $136 left; ad_55@scope_308: +$73 (stopped by scope room); $63 left
- Step: excluded: ad_55@scope_307 (qualified_demo_no_show_rate 23.33% misses the <= 20% limit)

### case_183: PASS

- Decision: ad_50@scope_749; $0 of $125 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says ad_50@scope_749 'wins on the primary metric' versus 'the other ad in the same placement,' but ad_51@scope_750 (excluded, $0 cap) actually has better efficiency ($3.89 cost per outcome, 25.72 per $100, $5.69 net per dollar); the claim is only true among fundable options and should be scoped that way.; The rationale does not explicitly state the counting rule requested (paid, fulfilled orders for eligible playsets kept through the return window), though it references retained eligible orders and the 39.29% share.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_749: +$125 (stopped by budget); $0 left; ad_51@scope_749: no room (budget exhausted)
- Step: excluded: ad_50@scope_750 (zero scope spend cap); ad_51@scope_750 (zero scope spend cap)

### case_184: PASS

- Decision: ad_169@scope_196; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_169@scope_196: +$155 (stopped by budget); $0 left; ad_75@scope_196: no room (budget exhausted)

### case_188: PASS

- Decision: ad_34@scope_1156; $32 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_34@scope_1156: +$118 (stopped by ad cap); $32 left
- Step: excluded: ad_33@scope_1156 (not allowed: ad-limit_665 placement rule not met)

### case_189: PASS

- Decision: ad_139@scope_415; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_415: +$130 (stopped by budget); $0 left
- Step: excluded: ad_140@scope_415 (correct_practice_org_share_of_workflow_starts pending at the cutoff)

### case_190: PASS

- Decision: ad_102@scope_1159; $0 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (The peer-inspired creative recommendation cites the Gong cha Vietnam detail correctly (three mint beverages, light blue background, props, 'Mint' text), but the reason's claim that 'the funded CHAGEE ad already wins on order fulfillment' is a vague comparative statement not tied to a specific measured comparison; it is loosely supported by the cost-per-outcome figures but not a clean single-element comparison.; The rationale says the matcha ad 'keeps $135 of cap room unused only because the budget is exhausted' — supported by allocation_steps, but the phrasing 'only because' adds causal emphasis beyond the evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_102@scope_1159: +$135 (stopped by budget); $0 left; ad_101@scope_1159: no room (budget exhausted)

### case_191: PASS

- Decision: ad_118@scope_757; $75 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_118@scope_757: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_117@scope_756 (zero spend cap (ad-limit_201))

### case_192: PASS

- Decision: ad_201@scope_1161; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_201@scope_1161: +$150 (stopped by budget); $0 left
- Step: excluded: ad_200@scope_1161 (not allowed: ad-limit_825 placement rule not met)

### case_193: PASS

- Decision: ad_102@scope_1164; $0 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (The question asks for one idea from the peer creative; the plan gives two creative recommendations (product lineup and call to action), so it does not clearly commit to a single idea.; The second creative recommendation (adding a visible CTA) is not sourced from the peer creative (source_id ad_102) and its reason cites the peer as also no-CTA, which is not a borrowed idea from the peer; this muddies the 'one idea from the peer' request.; The rationale says the peer's 'three-drink festive lineup' inspired the idea, but the proposed change is to show two drinks side by side, which is a reasonable adaptation but the 'festive lineup' framing is loosely tied to the cited detail.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_102@scope_1164: +$135 (stopped by budget); $0 left; ad_101@scope_1164: no room (budget exhausted)

### case_195: PASS

- Decision: ad_127@scope_1390, ad_128@scope_1391; $10 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_128 describes the reference as a hand with black-and-nude nails holding a Salted Caramel bar in front of a blurred moving train with specific timestamps (00:00–00:00.9, 00:00.9–00:02.6); the provided media_summary does not contain these visual details or timestamps, so this creative detail is not supported by the evidence.; Creative recommendation for ad_127 cites an end card at 00:11.6–00:15.0 with two hands holding both bars against a blurred train; this specific visual/timestamp detail is not present in the provided media_summary and is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3}
- Step: allocation: ad_127@scope_1390: +$60 (stopped by ad cap); $100 left; ad_128@scope_1391: +$90 (stopped by ad cap); $10 left
- Step: excluded: ad_129@scope_1390 (featured_bar_substitution_rate 15.38% misses the <= 10% limit)

### case_196: PASS

- Decision: ad_170@scope_198; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_170@scope_198: +$160 (stopped by budget); $0 left; ad_81@scope_198: no room (budget exhausted)

### case_197: PASS

- Decision: ad_76@scope_417; $13 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_76@scope_417: booked the complete $142 block (ad-limit_727); projected 32 outcomes

### case_198: PASS

- Decision: ad_81@scope_1167; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_1167: +$160 (stopped by budget); $0 left; ad_82@scope_1167: no room (budget exhausted)

### case_199: PASS

- Decision: ad_51@scope_419; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2, 'get_video_segments': 2}
- Step: allocation: ad_51@scope_419: +$125 (stopped by budget); $0 left; ad_50@scope_419: no room (budget exhausted)

### case_200: PASS

- Decision: ad_81@scope_200; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_video_segments': 2}
- Step: allocation: ad_81@scope_200: +$160 (stopped by budget); $0 left
- Step: excluded: ad_170@scope_200 (substitution_rate pending at the cutoff)

### case_201: WARN

- Decision: ad_41@scope_760, ad_42@scope_761; $45 of $160 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck's credit to one creative 'does not hold' by asserting the Quick Share video (ad_42) in California was credited with 224 outcomes and only 128 are settled. The facts show the 224 credited outcomes belong to ad_41 (the group-chat video), not ad_42; ad_42's deck credit is 224 with 128 settled (57.14%), but the analyst misattributes the 224 to the wrong creative, making the comparison unsupported/incorrect.; The rationale says 'both approved markets are at their spend caps (California $80, Texas $35)' as the reason $45 stays unallocated. This is misleading: California's scope cap is $80 and is exhausted, but ad_42@scope_760 still has $80 cap room; the $45 is unallocated because the funded placements hit their caps, not because both markets are fully capped.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_41@scope_760: +$80 (stopped by scope room); $80 left; ad_42@scope_760: no room (scope room exhausted); ad_42@scope_761: +$35 (stopped by scope room); $45 left

### case_202: PASS

- Decision: ad_09@scope_421; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_421: +$125 (stopped by budget); $0 left; ad_11@scope_421: no room (budget exhausted)

### case_205: PASS

- Decision: ad_63@scope_1392, ad_64@scope_1393; $0 of $140 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 5, 'get_delivery': 3, 'get_video_segments': 2}
- Step: allocation: ad_63@scope_1392: +$85 (stopped by ad cap); $55 left; ad_64@scope_1393: +$55 (stopped by budget); $0 left
- Step: excluded: ad_164@scope_1392 (install_eligibility_rejection_rate 9.57% misses the <= 5% limit)

### case_207: PASS

- Decision: ad_131@scope_1394, ad_132@scope_1395; $15 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit answer to how many of the $120 can go into next week's budget (the $120 cap effective 2026-08-29 is future; the plan only says $15 stays unallocated, not what next week's budget can support); Rationale says the $105 is 'the full shared cap of $105' and that New York 'stops at the shared cap' — but the shared cap is a combined cap on ad_131+ad_132; ad_132 is stopped by its own $50 ad cap (allocation step shows +$35 stopped by shared cap, but the $70+$35=105 equals the shared cap, so the framing conflates the two); Rationale says 'the New York placement is the one with cap room left ($15)' — computed shows ad_132 cap_room_after_allocation_usd 15.0, but this is shared-cap room, not ad_132-specific room; wording is misleading)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_131@scope_1394: +$70 (stopped by ad cap); $50 left; ad_132@scope_1395: +$35 (stopped by shared cap ad_131+ad_132); $15 left

### case_208: PASS

- Decision: ad_28@scope_766; $0 of $145 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says ad_28@scope_766 is 'the most efficient qualified option,' but ad_29@scope_767 has a lower cost per outcome ($4.73 vs $5.58) and higher outcomes per $100 (21.16 vs 17.91); it is excluded only because its scope cap is $0.00, so the claim should be qualified as 'most efficient among fundable options.'; The rationale describes ad_28 as 'the Dallas–Fort Worth Facebook feed ad that shows four hands holding phones,' but the media summary describes a vertical composition with AT&T branding and four hands; the 'four hands holding phones' phrasing is a slight embellishment not directly stated.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_766: +$145 (stopped by budget); $0 left; ad_29@scope_766: no room (budget exhausted)
- Step: excluded: ad_28@scope_767 (zero scope spend cap); ad_29@scope_767 (zero scope spend cap)

### case_209: PASS

- Decision: ad_55@scope_425; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_55@scope_425: +$130 (stopped by budget); $0 left
- Step: excluded: ad_54@scope_425 (target_company_share_of_booked_demos 77.5% misses the >= 80% limit)

### case_210: WARN

- Decision: ad_136@scope_427; $63 of $125 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit answer to whether the next creative should be revised after the disappointing launch (the creative recommendations are given but the 'should we revise' question is not directly addressed); No explicit statement of what should happen to the test (continue/stop) beyond the follow-up test condition; Creative recommendations are provided for ad_135 and ad_136, but the account note conditions a follow-up creative test for ad_135 on a settled zero count; the plan correctly says no test is proposed, yet still lists a creative recommendation for ad_135, which is inconsistent with that condition; The rationale does not clearly state the test's disposition (e.g., continue ad_136, hold ad_135) as a direct answer to 'what should happen to the test')
- Reasons: R2 conditional test request not proposed (condition not verified by the evaluator)
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_136@scope_427: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_135@scope_427 (primary result pending at the cutoff)

### case_211: PASS

- Decision: ad_51@scope_770; $0 of $125 unallocated; 4 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_51@scope_770: +$125 (stopped by budget); $0 left; ad_50@scope_770: no room (budget exhausted)
- Step: excluded: ad_50@scope_769 (zero scope spend cap); ad_51@scope_769 (zero scope spend cap)

### case_212: PASS

- Decision: ad_123@scope_772, ad_124@scope_773; $43 of $155 unallocated; 3 options evaluated.
- Judge: 3/5 (The rationale says the New York Sport Open Earbuds ad (ad_123) 'wins on net contribution' and is the version to fund, but the question asks which creative version to fund based on net contribution from retained Coastal Collection orders; the plan funds ad_123 in New York and ad_124 in Massachusetts, so it does not clearly answer which single version should be funded — it funds two different creatives.; The rationale states 'each reversed order costs $42.00 of net value' — this figure is not present in computed or options and is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_772: +$77 (stopped by scope room); $78 left; ad_124@scope_772: no room (scope room exhausted); ad_124@scope_773: +$35 (stopped by scope room); $43 left

### case_213: PASS

- Decision: ad_58@scope_774; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_774: +$135 (stopped by budget); $0 left; ad_61@scope_774: no room (budget exhausted)

### case_214: PASS

- Decision: ad_86@scope_778; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale describes ad_86 as 'the home product' ad and ad_85 as 'the clothing-item ad' — the creative copy supports this (ad_86 mentions 'something for your home', ad_85 mentions 'styles'), so this is acceptable but loosely worded.; Minor: the rationale says the funded ad 'converts 11.86% of starts' and frames this as the breakdown that matters, but the question asks which breakdown matters for efficiency; the cost-per-outcome comparison ($4.16 vs $9.56) is the primary deciding breakdown and is correctly stated, so the funnel-step framing is supplementary rather than the deciding breakdown.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_86@scope_778: +$120 (stopped by budget); $0 left; ad_85@scope_778: no room (budget exhausted)

### case_215: PASS

- Decision: ad_82@scope_781; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_82@scope_781: +$160 (stopped by budget); $0 left; ad_81@scope_781: no room (budget exhausted)

### case_216: PASS

- Decision: ad_195@scope_1169; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says the other edit's window "never shows" the required introduction, which matches the gate evidence, but the comparison's varied description attributes arm_01 to 00:07.8–00:12 and arm_02 to 00:00–00:05.2 while the gate for ad_195 references 00:00–00:01.0 — consistent, not contradictory, but the served-window end for ad_195 (00:05.2) is not explicitly tied to the gate reference in the text.; Minor: the follow-up's varied element (longer Quick Share overlay/Accept tap hold) is a plausible single change, but the creative recommendation cites segment 00:09.1–00:10.8 as the strongest CTA pull while 00:10.8–00:12 is marginally higher (0.79 vs 0.77); the claim "strongest CTA pull sits in the later segments" is supported as a group but the single-segment attribution is slightly loose.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_video_segments': 4}
- Step: allocation: ad_195@scope_1169: +$160 (stopped by budget); $0 left
- Step: excluded: ad_194@scope_1169 (not allowed: ad-limit_784 placement rule not met)

### case_217: PASS

- Decision: ad_131@scope_1172; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_1172: +$120 (stopped by budget); $0 left; ad_132@scope_1172: no room (budget exhausted)

### case_218: PASS

- Decision: ad_81@scope_429; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_429: +$160 (stopped by budget); $0 left; ad_82@scope_429: no room (budget exhausted)

### case_219: PASS

- Decision: ad_13@scope_137; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_13@scope_137: +$130 (stopped by budget); $0 left; ad_146@scope_137: no room (budget exhausted)

### case_221: WARN

- Decision: ad_139@scope_1396, ad_140@scope_1397; $15 of $130 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale misstates the shared cap: it says the West Coast ad stops at the shared $115 cap and that the remaining $15 has nowhere to go. In fact the shared cap is $115 (effective 2026-11-10) and the allocation of $75 + $40 = $115 already exhausts it; the $15 is held back because the shared cap is reached, not because ad_140 hits it. The plan also claims ad_140 'stops at the shared $115 cap' while separately noting ad_140's own cap is $55 — the binding constraint on ad_140 is the shared cap, but the wording conflates the two.; The rationale says the Northeast ad 'stops at its own signed cap of $75' — supported (ad-limit_518 cap 75 in force) — but then says the West Coast ad stops at the shared $115 cap; the computed allocation_steps show ad_140 stopped by the shared cap, so this is partly right but the 'remaining $15 has nowhere to go this week' framing is imprecise about which cap binds.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2}
- Step: allocation: ad_139@scope_1396: +$75 (stopped by ad cap); $55 left; ad_140@scope_1397: +$40 (stopped by shared cap ad_139+ad_140); $15 left

### case_222: PASS

- Decision: ad_50@scope_171; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_171: +$125 (stopped by budget); $0 left
- Step: excluded: ad_159@scope_171 (late_gift_delivery_rate pending at the cutoff)

### case_224: PASS

- Decision: ad_97@scope_1398, ad_98@scope_1399; $10 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_98 proposes keeping the existing image and pairing it with an earlier first-order cue, but the cue-timing change is a copy element; attributing the image as the element to keep while changing copy is slightly muddled and the 'copy is the only element that needs to move' claim is not a comparison finding (no comparison was run).; The new-creative-brief recommendation cites 'existing retro-room and studio imagery' as the reference for isolating cue position; this is a reasonable inference from media summaries but is not a measured comparison result, so it should be framed as a proposal rather than a finding.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3}
- Step: allocation: ad_97@scope_1398: +$45 (stopped by ad cap); $85 left; ad_98@scope_1399: +$75 (stopped by ad cap); $10 left
- Step: excluded: ad_99@scope_1398 (seven_day_uninstall_rate 15.0% misses the <= 10% limit)

### case_225: PASS

- Decision: ad_71@scope_432; $75 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_71@scope_432: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_72@scope_431 (primary result pending at the cutoff)

### case_226: PASS

- Decision: ad_76@scope_433; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_76@scope_433: +$155 (stopped by budget); $0 left
- Step: excluded: ad_75@scope_433 (dealer_no_show_rate 19.0% misses the <= 18% limit)

### case_227: PASS

- Decision: ad_124@scope_435; $78 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_435: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_123@scope_435 (primary result pending at the cutoff)

### case_228: PASS

- Decision: ad_198@scope_1174; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The follow-up test's proposed headline "published-URL proof line" is not quoted from any provided copy; the only ad copy given is the CTA line, so the exact test copy is unspecified.; The proposed A/B test varies the on-screen headline, but no headline copy ("One schedule the whole team can see" or a published-URL proof line) appears in the provided creative data; these strings are not supported by the facts.; The creative recommendation citing "Build what you need with" / "Lovable" end-card at 00:12.0–00:15.0 is not supported: the media summary only gives first_cta_at 00:12.5 and a truncated first_frame, with no end-card copy or that timestamp range.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_video_segments': 4, 'get_delivery': 2}
- Step: allocation: ad_198@scope_1174: booked the complete $145 block (ad-limit_814); projected 7 outcomes
- Step: excluded: ad_199@scope_1174 (not allowed: ad-limit_813 placement rule not met)

### case_229: PASS

- Decision: ad_21@scope_1177; $0 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation cites the Lindt on-image text as "Chocolate Gifts, Delivered to your Door", but the provided creative copy for ad_20 reads "Wrapped, ready and delivered straight to their door" with no such on-image text; the quoted wording is not supported by the evidence.; The second creative recommendation (CTA timing) is not tied to a peer-inspired idea and its reference "00:01–00:04" is not present in the computed creative details for ad_21, so that detail is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_21@scope_1177: +$135 (stopped by budget); $0 left; ad_23@scope_1177: no room (budget exhausted)

### case_231: PASS

- Decision: ad_25@scope_438; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_25@scope_438: +$140 (stopped by budget); $0 left
- Step: excluded: ad_24@scope_438 (failed_guide_delivery_rate 9.0% misses the <= 8% limit)

### case_232: PASS

- Decision: ad_101@scope_440; $68 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (The ad_101 creative recommendation to add a visible CTA is not grounded in a comparison that changed that element alone; the stated reason (confirmed cost per outcome and cancellation rate) does not support the claim that the missing CTA is the clearest untested gap.; The ad_102 image recommendation attributes ad_101's confirmed $10.01 cost per outcome to the two-cup image treatment, but the two ads differ in more than the image (different spend, different cohort), so crediting the image alone is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 3, 'get_delivery': 2, 'get_video_segments': 2, 'calc': 1}
- Step: allocation: ad_101@scope_440: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_102@scope_440 (primary result pending at the cutoff)

### case_233: PASS

- Decision: ad_28@scope_301, ad_29@scope_302; $44 of $215 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_301: +$96 (stopped by ad cap); $119 left; ad_29@scope_302: +$75 (stopped by scope room); $44 left
- Step: excluded: ad_29@scope_301 (number_transfer_failure_rate 13.11% misses the <= 10% limit)

### case_234: PASS

- Decision: ad_114@scope_788; $0 of $145 unallocated; 4 options evaluated.
- Judge: 3/5 (The rationale claims 'the ad creative, not the placement, drives efficiency' by comparing ad_114@scope_788 (51.11%) to ad_113@scope_788 (11.24%). Both are in the same scope, so the creative differs, but the analyst also cites the zero-cap Northeast scope (scope_787) as unfundable without noting that ad_114@scope_787 actually has a lower outcome share (11.64%) than ad_114@scope_788 — the cross-scope comparison undercuts the 'creative drives efficiency' claim, which is not supported by a controlled single-element comparison.; The rationale says 'the same ad in the zero-cap Northeast scope and the other ad in the funded scope are both unfundable' — ad_113@scope_788 is fundable (fundable:true, cap room $145) but simply got no room because budget was exhausted; calling it 'unfundable' is inaccurate.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_788: +$145 (stopped by budget); $0 left; ad_113@scope_788: no room (budget exhausted)
- Step: excluded: ad_113@scope_787 (zero scope spend cap); ad_114@scope_787 (zero scope spend cap)

### case_235: PASS

- Decision: ad_55@scope_442; $65 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_54's headline/dashboard scene attributes the CTR gap (3.09% vs 2.19%) to framing alone, but the two ads differ in multiple creative elements (headline angle, dashboard scene, and CTA), so crediting the framing specifically is not a clean single-element comparison.; The new-creative-brief recommendation cites specific metrics ('Total spend $106K → ↑ 32%', 'Price per million tokens $9.51 → ↑ 17%') that do not appear in the provided computed creative copy/media summaries, so those figures are unsupported by the evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2, 'get_ab_test': 1, 'calc': 1}
- Step: allocation: ad_55@scope_442: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_54@scope_442 (primary result pending at the cutoff)

### case_236: WARN

- Decision: ad_13@scope_1179; $25 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: gate ad_12@scope_1179 could not be verified (blocked conservatively)
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 1}
- Step: allocation: ad_13@scope_1179: +$105 (stopped by ad cap); $25 left
- Step: excluded: ad_12@scope_1179 (not allowed: ad-limit_629 placement rule could not be verified)

### case_237: PASS

- Decision: ad_23@scope_1181; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2}
- Step: allocation: ad_23@scope_1181: +$135 (stopped by budget); $0 left
- Step: excluded: ad_21@scope_1181 (not allowed: ad-limit_677 placement rule not met)

### case_238: PASS

- Decision: ad_97@scope_444; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_98 'has no room once the budget is used' — the actual reason it gets nothing is that the $130 budget is exhausted by ad_97 (ad_98 still has $65.00 cap room, per cap_room_after_allocation_usd).; The rationale does not explicitly restate the qualifying-outcome definition as a standalone point, though it does describe it correctly in passing.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_444: +$130 (stopped by budget); $0 left; ad_98@scope_444: no room (budget exhausted)

### case_240: PASS

- Decision: ad_135@scope_1184; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_1184: +$125 (stopped by budget); $0 left; ad_136@scope_1184: no room (budget exhausted)

### case_241: PASS

- Decision: ad_211@scope_1186; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_211@scope_1186: +$140 (stopped by budget); $0 left
- Step: excluded: ad_210@scope_1186 (not allowed: ad-limit_880 placement rule not met)

### case_242: PASS

- Decision: ad_97@scope_1188; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the visual 'cannot be verified from the supplied ad records,' but the gate evidence and creative_recommendations both cite the media file media/puma/app-early-access-1829335934289583.jpg as the early-access version; this is a minor internal inconsistency in wording rather than a wrong number.; The rationale states the funded ad's cost per fulfilled first app order is $4.27, which matches computed, but ad_98 shares the same $4.27 and 133 outcomes, so the differentiator is correctly the placement gate rather than cost — the plan does convey this, though it could be clearer that cost is not the reason ad_98 is excluded.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_97@scope_1188: +$130 (stopped by budget); $0 left
- Step: excluded: ad_98@scope_1188 (not allowed: question placement rule not met)

### case_243: PASS

- Decision: ad_123@scope_447; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the $155 'fills the New York cap exactly, leaving $0 of room, so no further spend can go to either ad in this scope,' but ad_124@scope_447 has cap_room_after_allocation_usd of 155.0; the $0 room applies only to ad_123, and ad_124 is unfunded because the budget is exhausted, not because it lacks cap room.; The rationale calls ad_123 'the only fundable placement,' but ad_124@scope_447 is also marked fundable:true; the correct reason ad_124 gets nothing is that the $155 budget is fully allocated to ad_123.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_447: +$155 (stopped by budget); $0 left; ad_124@scope_447: no room (budget exhausted)

### case_244: PASS

- Decision: ad_150@scope_146; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_150@scope_146: +$140 (stopped by budget); $0 left; ad_24@scope_146: no room (budget exhausted)

### case_245: PASS

- Decision: ad_33@scope_449; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_449: booked the complete $150 block (ad-limit_743); projected 20 outcomes

### case_246: PASS

- Decision: ad_206@scope_1190; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The proposed follow-up A/B test and the creative recommendation to test the CTA are not clearly reconciled as a single change; the plan proposes a CTA test but also lists a separate closing-segment overlay change, which is more than one change and slightly muddies the 'single proposed change' requirement.; The creative recommendation to 'extend the CTA overlay into the closing segment' is an additional creative change beyond the single proposed CTA test, which conflicts with the instruction to keep everything fixed except the single proposed change.; The rationale says 'No priced test-slot terms were provided, so no test spend is committed and the remaining budget stays held' — but unallocated_usd is 0 and the full $125 is allocated, so there is no remaining budget held; this is a minor inconsistency.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_206@scope_1190: +$125 (stopped by budget); $0 left
- Step: excluded: ad_207@scope_1190 (not allowed: ad-limit_856 placement rule not met)

### case_247: PASS

- Decision: ad_132@scope_451; $13 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_132@scope_451: booked the complete $107 block (ad-limit_733); projected 17 outcomes

### case_249: PASS

- Decision: ad_192@scope_792; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The proposed follow-up A/B test does not keep the CTA fixed as the question requires; it varies the CTA (Learn More vs Install Now), which is one of the elements the client said to hold fixed except for the single proposed change.; The proposed test varies the CTA while the question requires the CTA to stay fixed; the single proposed change should be something other than the CTA (e.g., a creative element within the rollout-ready ad_192).; The proposed test's held_fixed list includes 'copy' and 'video asset' but the varied element (CTA) is itself part of the approved creative, creating an internal inconsistency with the instruction to keep the CTA fixed.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_192@scope_792: +$130 (stopped by budget); $0 left
- Step: excluded: ad_193@scope_792 (not allowed: ad-limit_772 placement rule not met)

### case_250: PASS

- Decision: ad_161@scope_175; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 3}
- Step: allocation: ad_161@scope_175: +$130 (stopped by budget); $0 left; ad_54@scope_175: no room (budget exhausted)

### case_251: PASS

- Decision: ad_183@scope_235; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_video_segments': 2}
- Step: allocation: ad_183@scope_235: +$160 (stopped by budget); $0 left; ad_127@scope_235: no room (budget exhausted)

### case_253: PASS

- Decision: ad_67@scope_453; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says ad_67 is 'the only line with room under the scope cap,' but ad_68 also has $72 of cap room (its own ad limit); the binding constraint on ad_68 is the ad cap, not scope room — the statement is imprecise though the allocation outcome is correct.; Minor: 'budget is exhausted by the first line' is accurate, but the plan does not explicitly note that ad_68's $72 ad limit would in any case prevent funding it with the full $145.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_453: +$145 (stopped by budget); $0 left; ad_68@scope_453: no room (budget exhausted)

### case_254: PASS

- Decision: ad_128@scope_454; $80 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_128@scope_454: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_127@scope_454 (primary result pending at the cutoff)

### case_255: PASS

- Decision: ad_61@scope_798; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_61@scope_798: +$135 (stopped by budget); $0 left; ad_58@scope_798: no room (budget exhausted)

### case_256: PASS

- Decision: ad_86@scope_800, ad_86@scope_801; $25 of $120 unallocated; 3 options evaluated.
- Judge: 3/5 (The rationale says the deck's credit for the clothing version (ad_85) 'does not hold up' because only 180 of 252 credited orders are settled qualifying outcomes. This is a mischaracterization: the deck credited 252 outcomes while 180 are settled qualifying outcomes; the 71.43% share is a settlement/qualification ratio, not evidence the credit is invalid. The claim that the credit 'does not hold up' is unsupported.; The rationale states 'both markets are at their spend caps' as the reason the remaining $25 stays unallocated. This is imprecise: scope_800 is at its $60 cap, but scope_801's cap is $35 and it is fully allocated at $35, so the statement is loosely true but the framing conflates ad-level and scope-level caps; the ad_85@scope_800 option also has $60 cap room but is blocked by scope room, which the rationale does not clearly distinguish.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_86@scope_800: +$60 (stopped by scope room); $60 left; ad_85@scope_800: no room (scope room exhausted); ad_86@scope_801: +$35 (stopped by scope room); $25 left

### case_257: PASS

- Decision: ad_63@scope_1192; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 1, 'get_delivery': 2}
- Step: allocation: ad_63@scope_1192: +$140 (stopped by budget); $0 left
- Step: excluded: ad_64@scope_1192 (not allowed: question placement rule not met)

### case_258: PASS

- Decision: ad_108@scope_802, ad_108@scope_803; $35 of $140 unallocated; 3 options evaluated.
- Judge: 3/5 (No comparisons provided even though computed.wants.comparisons is true (the question asks which version to fund, implying a version comparison); Rationale says 'in US Eastern one more event would put it at 0.3%' — this is correct for ad_108@scope_802 (0.3%), but the sentence is ambiguous; more importantly it states 'the cohort can absorb 6 more events before failing' which matches ad_108 (6), acceptable.; Rationale claims 'both markets' spend caps are used up' as reason for $35 unallocated — supported by cap_room_after_allocation_usd 0.0 for both funded options, acceptable.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_108@scope_802: +$70 (stopped by scope room); $70 left; ad_107@scope_802: no room (scope room exhausted); ad_108@scope_803: +$35 (stopped by scope room); $35 left

### case_260: PASS

- Decision: ad_47@scope_457; $60 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative_recommendations reference ad_46's image as a 'vertical 4:5 shot of a woman technician... fitting a champagne-gold NVIDIA-branded server bezel' and ad_47's image as 'one-point perspective down a data center aisle, at least 6 visible rack bays with 3 stacked champagne-gold bezels each' — these specific visual details (aspect ratio, person, rack-bay counts, bezel counts) are not present in the provided media_summary, which only lists colors and materials; the image-scene claims are unsupported.; The second creative recommendation proposes changing ad_46's CTA from 'Learn more' to 'Download' and cites ad_47's 'Download' as the reason, but the comparison attributes the CTA difference to a confirmed cost-per-outcome advantage; the CTA is not isolated as the varied element in any settled comparison, so crediting 'Download' as the driver is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_47@scope_457: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_457 (primary result pending at the cutoff)

### case_261: WARN

- Decision: ad_05@scope_804, ad_05@scope_805; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's 105 credited New York outcomes to ad_01; the deck_credit_fact shows ad_01 was credited 105 with 75 settled qualifying (71.43%), but the plan states 'the deck's 105 credited New York outcomes for ad_01 include only 75 settled qualifying ones' — this is actually consistent with the fact, but the phrasing 'the deck's 105 credited New York outcomes for ad_01' is correct; however the plan says ad_05 wins on cost per outcome in New York at $3.13 vs ad_01 $4.38, which is supported. The unsupported claim is that '$25 stays unallocated because both market caps are exhausted' — the allocation_steps show ad_05@scope_805 stopped by scope room with $25 left, and scope_805 max_spend is $35, so the Chicago cap is exhausted, but the reason given ('both market caps are exhausted') is loosely supported; the real issue is the plan does not address the secondary headroom risk (ad_05@scope_804 has only 12 additional events before fail, ad_05@scope_805 also 12) — not required but the rationale claims 'both stay under the 12% rejection limit' which is true. The clearest unsupported claim: the rationale says ad_01's cost per outcome is $4.38 and 'New York's $60 room is already used by ad_05' — supported. The main error is the statement that the deck's 105 credited outcomes for ad_01 'include only 75 settled qualifying ones (71.43%)' — this is supported by deck_credit_fact. The genuine unsupported claim is that ad_05 'wins on cost per confirmed eligible kit request' in both markets — in Chicago ad_05 is the only option, so no comparison supports 'wins'; and the plan credits ad_05 for the deck's creative without a controlled comparison (comparisons were not requested, so this is a minor issue). Also the rationale does not mention the secondary headroom (only 12 events before fail in each market), which is a material risk given the 12% limit.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_05@scope_804: +$60 (stopped by scope room); $60 left; ad_01@scope_804: no room (scope room exhausted); ad_05@scope_805: +$35 (stopped by scope room); $25 left

### case_263: PASS

- Decision: ad_61@scope_459; $68 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2, 'get_ab_test': 1, 'calc': 1}
- Step: allocation: ad_61@scope_459: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_58@scope_459 (primary result pending at the cutoff)

### case_264: WARN

- Decision: ad_24@scope_1400, ad_25@scope_1401; $0 of $140 unallocated; 2 options evaluated.
- Judge: 2/5 (The plan says nothing is left over for next week's budget, but the question asks how many dollars can go into next week's budget. The $140 shared cap is fully used now, so the answer should be $0 for next week (the $140 cap effective 2026-02-22 is future and not usable). The plan implies this but does not state the dollar figure.; The plan claims the US ad's scope cap is $115, but the scope cap for scope_1400 is $115.0 per computed scopes; this is supported. However, the plan says the US ad is stopped by its own $80 cap (ad-limit_526) — supported by allocation_steps.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_24@scope_1400: +$80 (stopped by ad cap); $60 left; ad_25@scope_1401: +$60 (stopped by budget); $0 left

### case_265: PASS

- Decision: ad_33@scope_808, ad_34@scope_809; $40 of $150 unallocated; 3 options evaluated.
- Judge: 3/5 (The rationale says 'both approved markets are at their spend caps' as the reason for leaving $40 unallocated, but the allocation steps show ad_33@scope_808 stopped by scope room with $75 left and ad_34@scope_809 stopped by scope room with $40 left; the caps are per-scope, and the $40 unallocated is not because both markets are capped in the stated sense — the wording is imprecise/unsupported.; The rationale claims 'no creative element can be credited' from the deck's credit not holding up, but the question asks which version to fund; the deck-credit fact (180 credited vs 126 settled, 70.0%) is supported, yet the leap to 'no creative element can be credited' is an unsupported inference — the comparison did not isolate a single creative element.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_808: +$75 (stopped by scope room); $75 left; ad_34@scope_808: no room (scope room exhausted); ad_34@scope_809: +$35 (stopped by scope room); $40 left

### case_266: WARN

- Decision: ad_54@scope_810, ad_55@scope_811; $30 of $130 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale describes the funded creatives with headlines and formats that are not supported by the evidence: it calls ad_54 the 'Northeast image ad' with the 'AI costs. Clearer ownership.' headline and ad_55 the 'West Coast AI spend changed. Know why.' ad. The computed creatives show ad_54's copy is about tracing AI spend to teams/projects with CTA 'Learn More', and ad_55's copy is about a clearer view of connected AI spend with CTA 'Request a demo'; no such headlines or 'image ad' format are given.; The rationale says the deck credited the Northeast 'Request a demo' ad with 52 outcomes and that only 28 of 52 (53.85%) are settled qualifying demos, so it is not funded. The deck_credit_fact supports the 52 credited / 28 settled / 53.85% figures, but the claim that this is why it is not funded is misleading: ad_55@scope_810 is not funded because scope_810's $65 room is exhausted by ad_54, not because of the credit discrepancy.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_810: +$65 (stopped by scope room); $65 left; ad_55@scope_810: no room (scope room exhausted); ad_55@scope_811: +$35 (stopped by scope room); $30 left

### case_267: PASS

- Decision: ad_47@scope_1194; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The image-subject recommendation (empty data center aisle, no people) is not supported by the provided media_summary, which lists colors only and does not state that the image has no people; the 'people: none' detail is not in the evidence.; The peer-style scene quote attributed to ad_46 ('a woman... using both hands to pull open or install a server front bezel') is not present in the provided media_summary, which only lists colors.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_47@scope_1194: +$120 (stopped by budget); $0 left
- Step: excluded: ad_46@scope_1194 (not allowed: question placement rule not met)

### case_268: PASS

- Decision: ad_202@scope_1196; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit reconciliation of the served cut against the live brief beyond the gate evidence (the superseded preliminary spec requiring the Highlights section is not addressed as a reconciliation point); The follow-up A/B test's single proposed change is stated, but the plan does not explicitly restate that the approved cue, audience, placement, offer, destination, and CTA stay fixed for the follow-up beyond listing them in held_fixed; Creative recommendation cites '44 clicks' for segment 00:03.8–00:05.2, but the evidence only gives 0.84 CTA per 100 starts and 78.48% retention; the click count is not in the provided data; The rationale says the funded cut's failure rate is '3.8 points under the 12% limit' — supported (3.8) — but the 'room for 11 more events and 8.52% if one more lands' is supported; no error there)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 2, 'get_delivery': 2, 'get_video_segments': 4}
- Step: allocation: ad_202@scope_1196: +$130 (stopped by budget); $0 left
- Step: excluded: ad_203@scope_1196 (not allowed: ad-limit_832 placement rule not met)

### case_270: PASS

- Decision: ad_102@scope_812; $0 of $135 unallocated; 4 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the $135 is 'the full cap for that placement' — the scope cap is $135 and the allocation exhausts it, which is consistent, but the phrasing conflates budget with cap.; The rationale calls ad_101@scope_812 'the matcha creative'; both creatives share identical copy offering Da Hong Pao oolong or matcha, so the matcha label is not clearly supported by the creative data (only the media summary differs).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_102@scope_812: +$135 (stopped by budget); $0 left; ad_101@scope_812: no room (budget exhausted)
- Step: excluded: ad_101@scope_813 (zero scope spend cap); ad_102@scope_813 (zero scope spend cap)

### case_272: PASS

- Decision: ad_11@scope_463; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_463: +$125 (stopped by budget); $0 left; ad_09@scope_463: no room (budget exhausted)

### case_273: PASS

- Decision: ad_50@scope_1199; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_1199: +$125 (stopped by budget); $0 left; ad_51@scope_1199: no room (budget exhausted)

### case_274: PASS

- Decision: ad_01@scope_1202; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_1202: +$120 (stopped by budget); $0 left; ad_05@scope_1202: no room (budget exhausted)

### case_275: PASS

- Decision: ad_76@scope_257; $25 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says ad_75 is 'cheaper per outcome at $10.00' — $10.00 is actually higher (worse) than ad_76's $6.32, so 'cheaper' is a wording error even though the number is quoted correctly.; The creative recommendations are framed as changes to ad_76 (the funded ad), but the client asked for a brief for a new still image; the recommendations do not clearly separate 'what to keep from Renault's existing ads' from 'what to borrow from Ford Pro UK' as distinct review findings.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 8}
- Step: allocation: ad_76@scope_257: +$130 (stopped by scope room); $25 left
- Step: excluded: ad_75@scope_257 (dealer_no_show_rate 33.33% misses the <= 18% limit)

### case_276: PASS

- Decision: ad_46@scope_1204; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Does not explicitly answer whether the sizing guide (ad_47) should show its audience more explicitly — it only says the audience framing is not required by the review, without a direct yes/no on making the audience more explicit; The image creative recommendation describes a 'vertical 4:5 medium close-up of a woman... pulling open a speckled champagne-gold server front bezel' — the computed media_summary only lists colors (speckled champagne-gold/beige metallic server front bezels, black rack frames, black long-sleeve top and headband, auburn hair), not a woman, a 4:5 vertical format, or a technician fitting a bezel; these details are not supported by the evidence; The CTA recommendation's reason claims the current copy and CTA 'already support' the AI factory build message, but the gate evidence concerns the copy only; the CTA ('Learn more') is not cited as part of the compliance evidence)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_46@scope_1204: +$120 (stopped by budget); $0 left
- Step: excluded: ad_47@scope_1204 (not allowed: question placement rule not met)

### case_277: PASS

- Decision: ad_139@scope_1207; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_1207: +$130 (stopped by budget); $0 left; ad_140@scope_1207: no room (budget exhausted)

### case_281: PASS

- Decision: ad_136@scope_469; $63 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says ad_135's failure rate has '9 more events tolerable' — computed gives additional_events_before_fail 9, so this is supported; however the phrasing '9 more events tolerable' is slightly ambiguous versus 'before breach' but acceptable.; The rationale states the follow-up test 'would settle after the 2026-10-09 deadline' — this is a reasonable inference from no test pricing being supplied, but the settlement timing is not directly evidenced; it is framed as a proposal, so minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_136@scope_469: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_135@scope_469 (settled count of 0 qualifying outcomes at the cutoff)

### case_282: PASS

- Decision: ad_34@scope_471; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_34@scope_471: booked the complete $150 block (ad-limit_748); projected 25 outcomes

### case_283: PASS

- Decision: ad_41@scope_1210; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation cites a peer detail ('extreme close-up of the phone and an overlaid green chat bubble reading "You're glowing" with read receipts') that is not present in the provided media_summary for ad_44, which only describes colors and a glowing cyan/turquoise element; the 'You're glowing' bubble and read receipts are unsupported.; The second creative recommendation's reference ('no CTA is visible in any shot of the 15-second video') and the '15-second' duration are not supported by the provided creative data, which only lists cta 'Learn More' and copy.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 4, 'get_video_segments': 1}
- Step: allocation: ad_41@scope_1210: +$160 (stopped by budget); $0 left; ad_42@scope_1210: no room (budget exhausted)

### case_285: PASS

- Decision: ad_123@scope_1213; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_1213: +$155 (stopped by budget); $0 left; ad_124@scope_1213: no room (budget exhausted)

### case_287: PASS

- Decision: ad_72@scope_1216; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1216: +$150 (stopped by budget); $0 left; ad_71@scope_1217: no room (budget exhausted)

### case_288: PASS

- Decision: ad_28@scope_1220; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_1220: +$145 (stopped by budget); $0 left; ad_29@scope_1220: no room (budget exhausted)

### case_289: PASS

- Decision: ad_136@scope_822; $0 of $125 unallocated; 4 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_136@scope_822: +$125 (stopped by budget); $0 left; ad_135@scope_822: no room (budget exhausted)
- Step: excluded: ad_135@scope_821 (request rule: max_spend_usd is 0.0, so no positive spend is allowed); ad_136@scope_821 (request rule: max_spend_usd is 0.0, so no positive spend is allowed)

### case_290: PASS

- Decision: ad_128@scope_825; $80 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_128@scope_825: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_127@scope_824 (request rule: In-force operations approval caps spend at $0 because featured-flavor availability is local and cannot be transferred.)

### case_291: PASS

- Decision: ad_128@scope_475; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states the historical outcomes-per-dollar and settled secondary rate are 'not visible as separate numeric values in the records,' which is inaccurate: outcomes_per_100_usd (29.07 and 22.84) and the secondary counts/rates are provided in the records; the projections themselves are correct.; Minor: the rationale does not explicitly restate the 'leave budget unallocated if neither offers positive net value' condition, though it notes the budget is fully allocated.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_128@scope_475: booked the complete $160 block (ad-limit_763); projected 36 outcomes

### case_293: PASS

- Decision: ad_12@scope_292, ad_13@scope_291; $0 of $120 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_video_segments': 1, 'inspect_creative': 2}
- Step: allocation: Two-market bundle: feasible ($100, 17 outcomes, secondary 2/30 (6.67%)); Boston text: feasible ($60, 8 outcomes, secondary 1/20 (5.00%)); Seattle video: rejected (combined secondary 3/20 (15.00%) misses <= 10%); Seattle video + Boston text: feasible ($120, 20 outcomes, secondary 4/40 (10.00%)); chosen: Seattle video + Boston text ($120, 20 outcomes, secondary 4/40 (10.00%))
- Step: excluded: ad_12@scope_291 (seven_day_uninstall_rate 12.07% misses the <= 10% limit)

### case_294: PASS

- Decision: ad_152@scope_150; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_152@scope_150: +$145 (stopped by budget); $0 left; ad_28@scope_150: no room (budget exhausted)

### case_295: PASS

- Decision: ad_01@scope_828; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_828: +$120 (stopped by budget); $0 left; ad_05@scope_828: no room (budget exhausted)

### case_296: PASS

- Decision: ad_124@scope_1402; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_1402: +$155 (stopped by budget); $0 left; ad_123@scope_1402: no room (budget exhausted)

### case_297: PASS

- Decision: ad_127@scope_831; $0 of $160 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale describes ad_127 as a '15-second subway video' and 'Northeast Facebook feed ad'; the 15-second duration is supported by the creative media summary, but 'subway' is not present in the provided creative details, so that descriptor is unsupported.; The rationale says the other Northeast ad (ad_128) is held back 'because the budget is exhausted'; the computed allocation steps support this (budget exhausted after funding ad_127), so this is acceptable, though it could be clearer that ad_128 is fundable but unfunded due to budget.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_831: +$160 (stopped by budget); $0 left; ad_128@scope_831: no room (budget exhausted)
- Step: excluded: ad_127@scope_832 (zero scope spend cap); ad_128@scope_832 (zero scope spend cap)

### case_298: PASS

- Decision: ad_34@scope_477; $75 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_34@scope_477: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_33@scope_477 (primary result pending at the cutoff)

### case_299: PASS

- Decision: ad_135@scope_478; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_478: +$125 (stopped by budget); $0 left; ad_136@scope_478: no room (budget exhausted)

### case_300: PASS

- Decision: ad_107@scope_1223; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation cites source_id delivery_2156 for the product demo segment, but delivery_2156 is not in the provided evidence (only delivery_2159 is referenced); the segment detail is not supported by the given facts.; The rationale says the Pacific scope is ineligible, which is supported, but the plan does not explicitly state the $140 budget is fully allocated with $0 unallocated beyond the cap statement — minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_107@scope_1223: +$140 (stopped by budget); $0 left; ad_108@scope_1223: no room (budget exhausted)

### case_302: PASS

- Decision: ad_117@scope_229; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (The comparison finding states the edited arm's return-rate denominator is 721, but no denominator for ad_181's secondary rate appears in the evidence (secondary num/den are null and pending); this number is unsupported.; The rationale says the control has 'room for 4 more events before it fails,' which matches computed additional_events_before_fail (4), but the comparison finding's framing that the pending result 'could change this if it lands at or under 10%' is a reasonable conditional and not a factual error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_229: +$150 (stopped by budget); $0 left
- Step: excluded: ad_181@scope_229 (eligible_soundgear_clips_return_rate pending at the cutoff)

### case_303: PASS

- Decision: ad_33@scope_1225; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_33@scope_1225: +$150 (stopped by budget); $0 left
- Step: excluded: ad_34@scope_1225 (request rule: A stand-alone tile cannot use this booking.)

### case_304: PASS

- Decision: ad_124@scope_1227; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 5, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 1, 'calc': 1}
- Step: allocation: ad_124@scope_1227: +$155 (stopped by budget); $0 left
- Step: excluded: ad_123@scope_1227 (not allowed: question placement rule not met)

### case_305: PASS

- Decision: ad_213@scope_1229; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_213@scope_1229: +$120 (stopped by budget); $0 left
- Step: excluded: ad_212@scope_1229 (not allowed: ad-limit_892 placement rule not met)

### case_306: PASS

- Decision: ad_63@scope_1232; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: rationale says delivery_2172 'sits in an ineligible scope' — the comparability data shows in_case_scope true and scope_eligible 0, so this is defensible, but the extract's own scope eligibility is not the same as the funded scope; wording is slightly loose.; Minor: rationale describes ad_63 as 'the Battle Royale creative' and the placement as 'Facebook feed placement in designated area A' — supported by creatives and scopes, but the creative label is not the deciding factor and no comparison was run, so it should not be framed as a reason.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_1232: +$140 (stopped by budget); $0 left; ad_64@scope_1232: no room (budget exhausted)

### case_307: PASS

- Decision: ad_42@scope_480; $9 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_42@scope_480: booked the complete $151 block (ad-limit_718); projected 18 outcomes

### case_308: PASS

- Decision: ad_131@scope_482; $8 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative attribution is misassigned: the 'Cut the bull$pend' reclining-chair image ad is ad_132's creative (ad_132 copy/media), not ad_131's; ad_131 is the 'New to LinkedIn Campaign Manager?' sandbox-exercise ad. The rationale labels ad_131 with ad_132's creative.; Minor: the rationale states 'only one may be booked' as a rule, but the limits describe each block as an indivisible signed booking; the 'at most one block' constraint comes from the question, not the limit text — acceptable but slightly conflated.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_482: booked the complete $112 block (ad-limit_734); projected 12 outcomes

### case_309: PASS

- Decision: ad_38@scope_484; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_38@scope_484: +$155 (stopped by budget); $0 left
- Step: excluded: ad_37@scope_484 (invalid_estimate_rate 9.0% misses the <= 8% limit)

### case_311: PASS

- Decision: ad_132@scope_486; $60 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_132@scope_486: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_131@scope_486 (primary result pending at the cutoff)

### case_312: PASS

- Decision: ad_67@scope_838; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_838: +$145 (stopped by budget); $0 left; ad_68@scope_839: no room (budget exhausted)

### case_313: PASS

- Decision: ad_81@scope_1403, ad_82@scope_1404; $0 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_82 proposes moving the ZIP check into the app-and-bag shot at 00:02.7–00:04.8, but the computed creative media summary does not confirm that timestamp or the app-and-bag shot detail; this specific creative element is not clearly supported by the provided evidence.; The third creative recommendation (new creative brief) describes a mint-green-cased smartphone and a brown paper bag with produce/pasta/bread, which is not supported by the computed creative summaries provided.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3}
- Step: allocation: ad_81@scope_1403: +$95 (stopped by ad cap); $65 left; ad_82@scope_1404: +$65 (stopped by budget); $0 left
- Step: excluded: ad_84@scope_1403 (substitution_rate 14.95% misses the <= 10% limit)

### case_314: PASS

- Decision: ad_139@scope_1235; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_1235: +$130 (stopped by budget); $0 left; ad_140@scope_1235: no room (budget exhausted)

### case_315: PASS

- Decision: ad_117@scope_487; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_487: +$150 (stopped by budget); $0 left; ad_118@scope_487: no room (budget exhausted)

### case_316: PASS

- Decision: ad_25@scope_843; $0 of $140 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the US ad_24 placement 'was not funded' because its $140 cap 'was already used up by the Canada booking' — the cap is per-scope, so the accurate reason is that the $140 budget was exhausted by the Canada allocation, not that the US scope's cap was consumed.; The rationale conflates the two US options: it says 'the other US option costs $3.59' and separately that 'the US general-guide placement (ad_24) is blocked entirely because its scope has a $0 spend cap' — these refer to ad_24@scope_841 ($3.59, fundable) and ad_24@scope_840 ($0 cap, excluded) respectively, but the wording is confusing since both are labeled ad_24.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_25@scope_843: +$140 (stopped by budget); $0 left; ad_24@scope_841: no room (budget exhausted)
- Step: excluded: ad_24@scope_840 (zero scope spend cap)

### case_317: PASS

- Decision: ad_151@scope_148; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_151@scope_148: +$145 (stopped by budget); $0 left; ad_28@scope_148: no room (budget exhausted)

### case_318: PASS

- Decision: ad_154@scope_156; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_154@scope_156: +$155 (stopped by budget); $0 left; ad_37@scope_156: no room (budget exhausted)

### case_319: PASS

- Decision: ad_37@scope_1405, ad_38@scope_1406; $0 of $155 unallocated; 3 options evaluated.
- Judge: 4/5 (The New York CTA recommendation attributes the conversion gap (7.45% vs 29.69%) to the CTA being 'the clearest difference,' but the ads differ in copy, image, and CTA, so the CTA alone is not isolated as the cause; this is a weakly supported causal claim.; The creative recommendation for ad_37 proposes adding a model-qualification line but the reference copy is from ad_154, which failed the invalid-estimate limit; the reason correctly notes it needs a controlled test, but the recommendation is not clearly framed as a proposed (unapproved) test rather than a rollout.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_37@scope_1405: +$92 (stopped by ad cap); $63 left; ad_38@scope_1406: +$63 (stopped by budget); $0 left
- Step: excluded: ad_154@scope_1405 (invalid_estimate_rate 13.4% misses the <= 8% limit)

### case_320: PASS

- Decision: ad_117@scope_1407, ad_118@scope_1408; $10 of $150 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_118 proposes a change to the first frame (side-profile ear shot) but the stated reason does not establish that this element alone was tested; it is framed as a refinement, which is acceptable, but the 'reference' timestamp 00:33.0–00:34.7 is not corroborated by the provided media summary.; The new-creative-brief recommendation cites a reference timestamp 00:31.5–00:32.3 and claims 'both funded videos show the ear fit only mid-video,' which is not fully supported: ad_118's media summary indicates the product is visible from the opening, and the analyst's own ad_118 note says it 'already opens with the product visible at 00:00.0.')
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3, 'get_ab_test': 2}
- Step: allocation: ad_117@scope_1407: +$55 (stopped by ad cap); $95 left; ad_118@scope_1408: +$85 (stopped by ad cap); $10 left
- Step: excluded: ad_121@scope_1407 (eligible_soundgear_clips_return_rate 14.94% misses the <= 10% limit)

### case_322: PASS

- Decision: ad_102@scope_488; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_102@scope_488: +$135 (stopped by budget); $0 left; ad_101@scope_488: no room (budget exhausted)

### case_323: PASS

- Decision: ad_05@scope_490; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_05@scope_490: +$120 (stopped by budget); $0 left; ad_01@scope_490: no room (budget exhausted)

### case_325: PASS

- Decision: ad_46@scope_1238; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_1238: +$120 (stopped by budget); $0 left; ad_47@scope_1238: no room (budget exhausted)

### case_326: PASS

- Decision: ad_61@scope_1240; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_61@scope_1240: +$135 (stopped by budget); $0 left
- Step: excluded: ad_58@scope_1240 (not allowed: question placement rule not met)

### case_327: PASS

- Decision: ad_86@scope_492; $60 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_86@scope_492: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_85@scope_492 (primary result pending at the cutoff)

### case_328: PASS

- Decision: ad_117@scope_1409, ad_118@scope_1410; $0 of $150 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 5, 'get_video_segments': 3, 'get_delivery': 7, 'get_ab_test': 2}
- Step: allocation: ad_117@scope_1409: +$90 (stopped by ad cap); $60 left; ad_118@scope_1410: +$60 (stopped by budget); $0 left
- Step: excluded: ad_121@scope_1409 (eligible_soundgear_clips_return_rate 14.94% misses the <= 10% limit)

### case_329: PASS

- Decision: ad_72@scope_493; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_493: +$150 (stopped by budget); $0 left; ad_71@scope_494: no room (budget exhausted)

### case_330: PASS

- Decision: ad_21@scope_848, ad_23@scope_849; $33 of $135 unallocated; 3 options evaluated.
- Judge: 3/5 (Rationale says '$33 stays unallocated because both approved markets are at their caps' — the allocation steps show $33 remains after ad_23@scope_849 was stopped by scope room, but the framing that both markets are at caps is imprecise; the caps are per-variant/scope (ad_21@scope_848 cap 67, ad_23@scope_849 cap 35), and ad_23@scope_848 still had $67 room but was not funded. The stated reason conflates scope caps with market caps.; Rationale says 'no pending results are outstanding before the 2026-12-12 deadline' — this is not supported by any provided fact; the evidence does not state anything about pending results or their timing.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_21@scope_848: +$67 (stopped by scope room); $68 left; ad_23@scope_848: no room (scope room exhausted); ad_23@scope_849: +$35 (stopped by scope room); $33 left

### case_331: PASS

- Decision: ad_85@scope_1243; $0 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (Rationale says the delivery-failure rate has 'room for 8 more failures before it fails (7.14% if one more lands)'; computed gives rate_if_one_more_event_pct = 6.7, not 7.14 (7.14 belongs to ad_86).; Rationale says Meesho 'can set an engagement target only, not an outcome benchmark' and calls delivery_2187 'outside the case scope' — but the extract's comparability lists the same success event (first_paid_delivered_eligible_app_order) and usable_as 'outcome benchmark', so the claim that it cannot benchmark outcomes is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_85@scope_1243: +$120 (stopped by budget); $0 left; ad_86@scope_1243: no room (budget exhausted)

### case_332: PASS

- Decision: ad_46@scope_1411, ad_47@scope_1412; $15 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit statement of the total dollars that can go into next week's budget beyond the $105 allocation (the $15 unallocated is noted, but the 'how many dollars can go into next week's budget' is answered only implicitly); The creative recommendation for ad_47's CTA proposes testing 'Download' against the Northeast ad's 'Learn more' wording, but the reason itself says the CTA should be held as a separate later test rather than bundled — the recommendation is internally inconsistent with the stated test design (audience-explicit variant), though it does not misstate facts; The comparison decision rule and arms are reasonable, but the plan does not explicitly state that the proposed comparison is the 'second variant' test the client asked about, leaving the linkage slightly vague)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_46@scope_1411: +$70 (stopped by ad cap); $50 left; ad_47@scope_1412: +$35 (stopped by shared cap ad_46+ad_47); $15 left

### case_333: PASS

- Decision: ad_71@scope_1414, ad_72@scope_1413; $15 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (Explicit statement of how many dollars can go into next week's budget (the $150 future ad_72 limit effective 2026-05-22) — the plan only says it is 'future' and not usable today, without stating the amount that could go into next week's budget; The creative recommendation for ad_72 claims the current ad 'leads with the address line' and proposes showing the parlour name first, but the media summary shows the on-image text begins 'AMUL PARLOUR NOW OPEN AT' — the claim that the address leads is not clearly supported; The ad_71 creative recommendation asserts the address sits in the 'bottom 24%' of the image, a layout detail not present in the provided media summary)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1413: +$85 (stopped by ad cap); $65 left; ad_71@scope_1414: +$50 (stopped by shared cap ad_71+ad_72); $15 left

### case_334: PASS

- Decision: ad_23@scope_850, ad_23@scope_851; $33 of $135 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the West Midlands cap is 'fully used' and that both markets are at their spend caps, but the West Midlands scope cap is $35 (not $67) and the $33 unallocated is because both approved markets' room is exhausted — the wording conflates the two caps but the allocation itself is correct.; The rationale's claim that ad_23 'wins on cost per confirmed free-gift claim' in the West Midlands is stated against ad_21 London only; there is no ad_21 West Midlands option, so the cross-market comparison is loosely framed though the numbers cited are accurate.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_23@scope_850: +$67 (stopped by scope room); $68 left; ad_21@scope_850: no room (scope room exhausted); ad_23@scope_851: +$35 (stopped by scope room); $33 left

### case_335: PASS

- Decision: ad_34@scope_853; $75 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_34@scope_853: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_33@scope_852 (zero spend cap (ad-limit_283))

### case_336: PASS

- Decision: ad_63@scope_1246; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_1246: +$140 (stopped by budget); $0 left; ad_64@scope_1246: no room (budget exhausted)

### case_337: PASS

- Decision: ad_149@scope_144; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_149@scope_144: +$140 (stopped by budget); $0 left; ad_24@scope_144: no room (budget exhausted)

### case_339: PASS

- Decision: ad_50@scope_498; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_498: +$125 (stopped by budget); $0 left; ad_51@scope_498: no room (budget exhausted)

### case_340: PASS

- Decision: ad_113@scope_854; $0 of $145 unallocated; 4 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_113@scope_854: +$145 (stopped by budget); $0 left; ad_114@scope_854: no room (budget exhausted)
- Step: excluded: ad_113@scope_855 (zero scope spend cap); ad_114@scope_855 (zero scope spend cap)

### case_342: WARN

- Decision: ad_101@scope_860; $0 of $135 unallocated; 4 options evaluated.
- Judge: 2/5 (The rationale claims the funded ad is 'the only placement with both a spend cap and the best qualified efficiency,' but ad_102@scope_860 also has a $135 spend cap and is fundable; the correct reason ad_101@scope_860 wins is that it has the lowest cost per outcome ($6.62 vs $20.97), not that it is the only capped placement.; The rationale says 'The other Los Angeles ad is cheaper per order at $8.39 but sits in a placement with a $0 spend cap' — this conflates two different options: $8.39 is ad_102@scope_859 (which does have a $0 cap), but the other fundable LA ad is ad_102@scope_860 at $20.97 with a $135 cap. The statement is misleading/incorrect as written.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_101@scope_860: +$135 (stopped by budget); $0 left; ad_102@scope_860: no room (budget exhausted)
- Step: excluded: ad_101@scope_859 (zero scope spend cap); ad_102@scope_859 (zero scope spend cap)

### case_343: PASS

- Decision: ad_82@scope_500; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_82@scope_500: booked the complete $160 block (ad-limit_757); projected 29 outcomes

### case_346: PASS

- Decision: ad_93@scope_504; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_93@scope_504: booked the complete $125 block (ad-limit_754); projected 21 outcomes

### case_347: PASS

- Decision: ad_155@scope_158; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_155@scope_158: +$155 (stopped by budget); $0 left; ad_37@scope_158: no room (budget exhausted)

### case_348: PASS

- Decision: ad_33@scope_506; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_506: +$150 (stopped by budget); $0 left; ad_34@scope_506: no room (budget exhausted)

### case_349: PASS

- Decision: ad_25@scope_507; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_25@scope_507: +$140 (stopped by budget); $0 left
- Step: excluded: ad_24@scope_507 (intended_audience_share_of_delivered_guides 77.5% misses the >= 80% limit)

### case_350: PASS

- Decision: ad_81@scope_1249; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_1249: +$160 (stopped by budget); $0 left; ad_82@scope_1249: no room (budget exhausted)

### case_351: PASS

- Decision: ad_38@scope_865; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_38@scope_865: +$155 (stopped by budget); $0 left; ad_37@scope_865: no room (budget exhausted)

### case_352: PASS

- Decision: ad_28@scope_299, ad_29@scope_300; $71 of $215 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_299: +$69 (stopped by ad cap); $146 left; ad_29@scope_300: +$75 (stopped by scope room); $71 left
- Step: excluded: ad_29@scope_299 (number_transfer_failure_rate 13.11% misses the <= 10% limit)

### case_353: PASS

- Decision: ad_107@scope_867, ad_108@scope_868; $35 of $140 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says the Pacific market's cap is $35, but the limit records show a $70 cap for ad_108@scope_867; the $35 figure is the scope room (max_spend_usd) for scope_868, not a stated cap — wording conflates scope room with cap.; Minor: 'no other approved market has room' is a reasonable inference from the two eligible scopes but is stated more absolutely than the evidence shows.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_107@scope_867: +$70 (stopped by scope room); $70 left; ad_108@scope_867: no room (scope room exhausted); ad_108@scope_868: +$35 (stopped by scope room); $35 left

### case_354: PASS

- Decision: ad_54@scope_1252; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_1252: +$130 (stopped by budget); $0 left; ad_55@scope_1252: no room (budget exhausted)

### case_355: PASS

- Decision: ad_187@scope_248; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_187@scope_248: +$130 (stopped by budget); $0 left; ad_139@scope_248: no room (budget exhausted)

### case_358: PASS

- Decision: ad_140@scope_509; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_140@scope_509: +$130 (stopped by budget); $0 left
- Step: excluded: ad_139@scope_509 (correct_practice_org_share_of_workflow_starts 78.16% misses the >= 82% limit)

### case_359: PASS

- Decision: ad_117@scope_1255; $0 of $150 unallocated; 2 options evaluated.
- Judge: 3/5 (The creative recommendation for ad_117 cites a specific timestamp (00:06.2) for when the product appears, which is not present in the provided media summary — the timing detail is unsupported; The ad_117 creative recommendation claims the funded video keeps the product off screen until 00:06.2; no such timestamp exists in the computed creative media summary, so this specific detail is unsupported; The second creative recommendation attributes the fit-focused idea to peer ad_119, but the question asked for an idea from the peer creative referenced in delivery_2203 (ad_122); ad_119 is a different peer ad, so the sourcing is loosely tied to the requested reference extract)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_117@scope_1255: +$150 (stopped by budget); $0 left; ad_118@scope_1255: no room (budget exhausted)

### case_360: PASS

- Decision: ad_68@scope_511; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_68@scope_511: +$145 (stopped by budget); $0 left
- Step: excluded: ad_67@scope_511 (stock_related_cancellation_rate 9.0% misses the <= 8% limit)

### case_361: PASS

- Decision: ad_85@scope_513; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_513: +$120 (stopped by budget); $0 left; ad_86@scope_513: no room (budget exhausted)

### case_362: PASS

- Decision: ad_37@scope_874; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_874: +$155 (stopped by budget); $0 left; ad_38@scope_874: no room (budget exhausted)

### case_364: PASS

- Decision: ad_123@scope_1258; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_1258: +$155 (stopped by budget); $0 left; ad_124@scope_1258: no room (budget exhausted)

### case_365: PASS

- Decision: ad_127@scope_877; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_877: +$160 (stopped by budget); $0 left; ad_128@scope_878: no room (budget exhausted)

### case_366: PASS

- Decision: ad_29@scope_517; $73 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for the new brief attributes the video's 5.08% click rate and 11.32% switch-to-qualification rate to the four-phone visual and price framing, but no comparison isolated those elements, so crediting them is not supported.; The opening-shot recommendation cites a 00:00.0–00:01.1 logo-only intro detail that is not present in the provided creative summary.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 1, 'calc': 1}
- Step: allocation: ad_29@scope_517: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_28@scope_517 (primary result pending at the cutoff)

### case_367: PASS

- Decision: ad_12@scope_880; $65 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_12@scope_880: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_13@scope_879 (request rule: Updated operations approval for participating store pickup slots. Availability is local and cannot be transferred.)

### case_370: PASS

- Decision: ad_42@scope_884; $80 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_42@scope_884: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_41@scope_883 (request rule: max_spend_usd is 0.0; availability is local and cannot be transferred.)

### case_371: PASS

- Decision: ad_75@scope_1261; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_76 cites a CTR comparison (2.19% vs 1.39%) as support, but the client did not request comparisons (computed.wants.comparisons is false); the CTR figures themselves are supported by computed, but the comparison framing is extraneous rather than a required finding.; The ad_76 recommendation attributes the higher CTR to the 'Book Now' CTA and headline, but the CTR difference is not isolated to that element alone (copy and media also differ), so crediting the CTA specifically is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_75@scope_1261: +$155 (stopped by budget); $0 left; ad_76@scope_1261: no room (budget exhausted)

### case_372: PASS

- Decision: ad_118@scope_886; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_118@scope_886: +$150 (stopped by budget); $0 left; ad_117@scope_886: no room (budget exhausted)

### case_374: PASS

- Decision: ad_33@scope_305, ad_34@scope_306; $37 of $207 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_33's product image credits the image with the strongest result, but no comparison isolating the image element was run, so the causal credit is weakly supported.; The comparison's held-fixed list includes 'Spend per arm ($20 media)' even though the test does not fit the budget, which is slightly inconsistent wording.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_33@scope_305: +$88 (stopped by ad cap); $119 left; ad_34@scope_306: +$82 (stopped by scope room); $37 left
- Step: excluded: ad_34@scope_305 (eligible_case_return_rate 12.73% misses the <= 10% limit)

### case_375: PASS

- Decision: ad_113@scope_1415, ad_114@scope_1416; $15 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the shared cap is $130 effective 2026-02-03, but the question states the $130 shared cap is published and effective on 2026-02-03 while the $153 version was effective 2026-01-28; the plan's phrasing is consistent with the question, though the $153 figure is described as 'superseded' rather than as the earlier published cap — minor wording, not a factual error.; The rationale states the $145 ad-level limit for ad_113 takes effect 2026-02-08; this matches the future limit, but the plan does not explicitly note that the $145 is a future ad-level cap distinct from the client's $145 remaining budget — potential ambiguity, not an unsupported claim.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2}
- Step: allocation: ad_113@scope_1415: +$82 (stopped by ad cap); $63 left; ad_114@scope_1416: +$48 (stopped by shared cap ad_113+ad_114); $15 left

### case_376: PASS

- Decision: ad_205@scope_1263; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The plan does not explicitly state the 'video viewers received' comparison (played-window/segment delivery data for delivery_2212 vs delivery_2213) that the question asked to compare against current account clearance.; The creative recommendation cites reference '00:22.5–00:24.4' for the payment-method screen, but the gate evidence places the readable checkout/payment-method screen at '00:21–00:25.5'; the segment window is a CTA-engagement window, not the cited image detail, so the timestamp attribution is imprecise.; The rationale says the played footage 'shows only the purple title card,' while the gate evidence says it shows the purple title card and the start of the end CTA — a slight overstatement.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_205@scope_1263: +$140 (stopped by budget); $0 left
- Step: excluded: ad_204@scope_1263 (not allowed: ad-limit_844 placement rule not met)

### case_377: PASS

- Decision: ad_13@scope_1266; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for the pickup-time scheduling shot (00:04–00:07) is sourced to ad_13 itself, not the peer creative; the client asked for one idea from the peer creative, and only the first recommendation (source_id ad_17) satisfies that. The second is an extra internal idea, not a peer-inspired one.; Minor: the rationale says the peer extract is 'not usable as a benchmark' — supported by comparability.usable_as 'not usable' and mismatched reporting windows — but the plan does not explicitly note the peer's engagement numbers (1296 interactions, 3.5% interaction rate) as the inspiration source beyond the visual detail; acceptable but slightly thin.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_13@scope_1266: +$130 (stopped by budget); $0 left; ad_12@scope_1266: no room (budget exhausted)

### case_378: PASS

- Decision: ad_175@scope_215; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_175@scope_215: +$135 (stopped by budget); $0 left; ad_102@scope_215: no room (budget exhausted)

### case_379: PASS

- Decision: ad_207@scope_1268; $0 of $125 unallocated; 2 options evaluated.
- Judge: 3/5 (The follow-up A/B test's single proposed change is not kept to one element: the creative recommendation adds an on-screen prompt over the opening shot while the comparison's 'varied' field describes recutting the opening to show the laptop and a visible prompt, and the CTA test is also floated — the 'single change' is muddled rather than one clean test; The proposed follow-up test does not clearly keep the CTA fixed as required: one creative recommendation proposes testing the CTA wording itself, which conflicts with the instruction to hold the CTA fixed in the follow-up test; Creative recommendation cites reference '00:00–00:03.7 laptop shot' and 'Apple logo visible' — the played window is 00:00–00:03 and the gate evidence says 'open dark MacBook'; the 00:00–00:03.7 timestamp and 'Apple logo' detail are not in the provided facts; Comparison 'varied' field attributes the olive-sweater arm to a 'two-person interview' and navy arm to 'talking-head demo' — media summaries support interview vs. single speaker, but 'talking-head' is an inference; more importantly the finding correctly notes both presentation and CTA differ, yet a separate creative recommendation then proposes testing the CTA as if its contribution were isolated, which is inconsistent)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_video_segments': 4}
- Step: allocation: ad_207@scope_1268: +$125 (stopped by budget); $0 left
- Step: excluded: ad_206@scope_1268 (not allowed: ad-limit_861 placement rule not met)

### case_380: PASS

- Decision: ad_21@scope_521; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_21@scope_521: +$135 (stopped by budget); $0 left
- Step: excluded: ad_23@scope_521 (approved_poster_share_of_qr_entries 81.67% misses the >= 85% limit)

### case_382: PASS

- Decision: ad_107@scope_525; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_107@scope_525: +$140 (stopped by budget); $0 left
- Step: excluded: ad_108@scope_525 (first_attempt_assigned_test_link_share 91.0% misses the >= 95% limit)

### case_383: PASS

- Decision: ad_85@scope_1417, ad_86@scope_1418; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_85@scope_1417: +$70 (stopped by ad cap); $50 left; ad_86@scope_1418: +$50 (stopped by budget); $0 left

### case_384: PASS

- Decision: ad_92@scope_1271; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states the New Balance delivery_2225 engagement figures (3.02% CTR, 4.28% interaction rate) were measured 'on 23,360 impressions', but no impression count for delivery_2225 appears in the provided facts; the 23,360 figure is unsupported.; The rationale says the New York placement 'is not eligible, so it gets no money' — this is consistent with scope_1272 eligible=0, but the plan does not explicitly note that ad_93 (the other California ad) was also left unfunded because the budget was exhausted, which is a minor omission rather than an error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 4, 'get_video_segments': 1}
- Step: allocation: ad_92@scope_1271: +$125 (stopped by budget); $0 left; ad_93@scope_1271: no room (budget exhausted)

### case_385: PASS

- Decision: ad_98@scope_891; $65 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_98@scope_891: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_97@scope_890 (zero spend cap (ad-limit_315))

### case_386: PASS

- Decision: ad_107@scope_1419, ad_108@scope_1420; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit dollar figure stated for how much can go into next week's budget (the answer is $0 from this cap, which is implied but not stated as a number); The rationale says the $140 cap effective 2026-10-25 is a future term, but the limits list shows the future cap of $140 effective 2026-10-25 for ad_107 only; the shared-cap framing is slightly loose but not materially wrong; The rationale does not explicitly state the next-week budget figure as $0, leaving the first part of the question only implicitly answered)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_107@scope_1419: +$80 (stopped by ad cap); $60 left; ad_108@scope_1420: +$60 (stopped by budget); $0 left

### case_387: PASS

- Decision: ad_81@scope_892; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says ad_81 is 'the only eligible placement,' but ad_82@scope_892 is also fundable/eligible; ad_81 is the only funded placement, not the only eligible one.; Minor: the rationale states the Atlanta placement 'is also the one with cap room' while noting $160 of $160 cap is used leaving $0 — ad_82 actually has $160 cap room; the cap-room framing is imprecise/contradictory.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_892: +$160 (stopped by budget); $0 left; ad_82@scope_892: no room (budget exhausted)

### case_388: PASS

- Decision: ad_216@scope_1273; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit timestamp cited for the in-force handoff (ad-limit_915/916 effective_on 2026-11-18) or the superseded limits (2026-11-16), though the question asked to cite a specific timestamp, image detail, or line of copy; The rationale says the completed test changed 'presentation only — captions in different languages,' but the evidence shows the body copy language differed (English vs Telugu body copy), not captions; this is a minor mischaracterization; The creative recommendation's image reference describes 'one young Black male model' while the media summary only supports 'dark brown skin tones, black hair' — the model description is not directly supported by the provided media summary)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_216@scope_1273: +$120 (stopped by budget); $0 left
- Step: excluded: ad_217@scope_1273 (not allowed: ad-limit_916 placement rule not met)

### case_389: PASS

- Decision: ad_54@scope_527; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_527: +$130 (stopped by budget); $0 left
- Step: excluded: ad_55@scope_527 (target_company_share_of_booked_demos 72.0% misses the >= 75% limit)

### case_390: PASS

- Decision: ad_118@scope_529; $75 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_118@scope_529: +$75 (stopped by ad cap); $75 left
- Step: excluded: ad_117@scope_529 (primary result pending at the cutoff)

### case_391: PASS

- Decision: ad_221@scope_1275; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (The plan does not explicitly state the projected outcome count (19) for the $160 booking, though it is not strictly required; The 'No capicola?' line of copy and the end-card bag detail (carrots, cherry tomatoes, basil, crusty bread) are cited in the creative brief but are not verifiable in the provided media_summary excerpts; The creative recommendation attributes the 'deadpan No capicola? exchange' and the end-card bag contents to ad_221, but the provided media_summary only shows the opening audio line about 'vultures who eat your food'; these specific details are not confirmed in the evidence; The proposed follow-up test's 'earlier CTA/end-card entry' is framed as a single change, but the creative recommendation also proposes briefing a new 15-second cut built around the shared meal table — these are two different changes and could be read as more than one proposed change)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_221@scope_1275: booked the complete $160 block (ad-limit_939); projected 19 outcomes
- Step: excluded: ad_220@scope_1275 (not allowed: ad-limit_940 placement rule not met)

### case_392: PASS

- Decision: ad_24@scope_1421, ad_25@scope_1422; $15 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The ad_25 creative recommendation (shorter headline naming financial services earlier) is not tied to the client's finance-examples question and its reason cites the failed-delivery rate, which is unrelated to headline clarity; it is weakly supported rather than a clean answer to the asked creative question.; The rationale says the Canada ad is 'stopped by the shared cap' while also noting $15 of room under its own $60 cap — consistent with the allocation steps, but the phrasing could be clearer that the shared cap is the binding constraint.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_24@scope_1421: +$80 (stopped by ad cap); $60 left; ad_25@scope_1422: +$45 (stopped by shared cap ad_24+ad_25); $15 left

### case_393: PASS

- Decision: ad_144@scope_129; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_144@scope_129: +$120 (stopped by budget); $0 left; ad_01@scope_129: no room (budget exhausted)

### case_394: PASS

- Decision: ad_193@scope_896; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (Explicit statement that the qualifying outcome definition (one first paid app order after an attributed new install, fulfilled at a participating store) is the success event being optimized; The creative recommendation cites the 00:03.2–00:07.1 segment's 0.94 CTA clicks per 100 starts versus 0.44 in the opening segment as a reason to move the selector earlier, but this is a within-delivery segment comparison, not a controlled A/B change of that element alone; the causal framing ('may lift early engagement') is speculative rather than established; The proposed test's held-fixed list omits the 'cue' (approved cue) explicitly named in the question, though copy is listed as fixed)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_193@scope_896: +$130 (stopped by budget); $0 left
- Step: excluded: ad_192@scope_896 (not allowed: ad-limit_777 placement rule not met)

### case_395: PASS

- Decision: ad_86@scope_530; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_86@scope_530: +$120 (stopped by budget); $0 left
- Step: excluded: ad_85@scope_530 (first_order_delivery_failure_rate 11.0% misses the <= 10% limit)

### case_396: PASS

- Decision: ad_46@scope_898, ad_47@scope_899; $25 of $120 unallocated; 3 options evaluated.
- Judge: 4/5 (Rationale says '$25 stays unallocated because both approved markets are at their spend caps' — the West Coast scope cap is $35 and the Northeast scope cap is $60, both fully used, so this is consistent with the allocation steps; however the phrasing 'both approved markets are at their spend caps' is slightly imprecise since ad_47@scope_898 still has $60 of ad cap room (the analyst does note this later).; The rationale's claim that ad_47 in the Northeast 'gets nothing because that market's room is already used by ad_46' is supported by the allocation steps (scope room exhausted), though ad_47@scope_898 has a lower cost per outcome than ad_47@scope_899 ($5.26 vs $7.26) — the analyst does not flag this trade-off, a minor gap in reasoning.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_898: +$60 (stopped by scope room); $60 left; ad_47@scope_898: no room (scope room exhausted); ad_47@scope_899: +$35 (stopped by scope room); $25 left

### case_397: PASS

- Decision: ad_209@scope_1277; $0 of $160 unallocated; 2 options evaluated.
- Judge: 3/5 (The creative recommendation for the opening-second engagement is self-contradictory and misattributes the comparison: it proposes borrowing the subway-rider framing 'since the 15-second ad's opening second drew more CTA clicks per 100 starts,' but its own reason states the 6-second ad was stronger (0.39 vs 0.31). The 15-second ad did not draw more CTA clicks, so the stated basis is wrong.; The comparison 'varied' field claims the A/B test varied only 'the creative presentation' (15s subway lifestyle vs 6s flavor-first). The two arms differ in multiple elements (duration, opening shot, flavor legibility, audio), so crediting the outcome to a single creative element is not supported by a one-element comparison.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_209@scope_1277: +$160 (stopped by budget); $0 left
- Step: excluded: ad_208@scope_1277 (not allowed: ad-limit_873 placement rule not met)

### case_398: PASS

- Decision: ad_135@scope_900; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The question asks which additional spend can actually be used before the next operating cutoff; the plan funds $125 but does not explicitly frame the answer as the usable additional spend versus the future limit (ad-limit_322 effective 2026-10-11) that is not yet available, so the 'before the next operating cutoff' framing is only implicitly addressed.; Minor: the rationale states the $125 is the full in-force limit, which is supported, but does not note that the future limit (effective 2026-10-11) is beyond the decision window and thus not usable today.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_900: +$125 (stopped by budget); $0 left; ad_136@scope_901: no room (budget exhausted)

### case_399: PASS

- Decision: ad_123@scope_233; $0 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (The question asks whether the team can apply the proposed creative edit in New York before the next flight; the plan addresses this only indirectly (it says the edit cannot be approved until the return rate confirms), but does not clearly state the answer to the timing question.; The comparison finding attributes the order gain to the added opening line ('Because only the opening line changed, the order gain is attributable to that line'), but the treatment's return rate is pending and the secondary metric differs between arms; crediting the creative element is not fully supported since the outcome comparison is confounded by the unconfirmed return rate.; The plan states the control 'can absorb 3 more return events before breaching the limit' and '19 tolerated in the cohort' — these match computed, but the framing 'before breaching' vs 'before fail' is a minor wording nuance; acceptable.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 1}
- Step: allocation: ad_123@scope_233: +$155 (stopped by budget); $0 left
- Step: excluded: ad_182@scope_233 (coastal_collection_return_rate pending at the cutoff)

### case_400: PASS

- Decision: ad_46@scope_902; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states the West Coast ad 'still has $60.00 of its own $60.00 limit unused (its scope row allows $95.00)' — this is supported by computed cap_room_after_allocation_usd 60.0, ad_cap 60.0, scope_cap 95.0, but the phrasing is slightly confusing; not an error.; The rationale does not explicitly state the total usable additional spend before the cutoff ($120.00 in-force on ad_46, with ad_47's $60.00 blocked only by budget exhaustion, not by cap), which would more directly answer 'which additional spend can we actually use'.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_902: +$120 (stopped by budget); $0 left; ad_47@scope_903: no room (budget exhausted)

### case_401: PASS

- Decision: ad_46@scope_1423, ad_47@scope_1424; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Explicit statement of the credit rule (first confirmed delivery of the assigned AI factory guide after an eligible ad click) as the success-event definition; The creative recommendation for ad_46 proposes keeping its image as a control visual, but the comparison's held_fixed list places the test on ad_47's placement (scope_1423 is Northeast, yet the comparison arms reference the sizing-guide copy which is ad_47's copy) — the placement/creative pairing is muddled and could confuse which ad the test runs on; The ad_46 image recommendation is not a change to a single element tied to a comparison finding; it is a hold-fixed suggestion, so crediting it as a creative recommendation is weakly supported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_46@scope_1423: +$70 (stopped by ad cap); $50 left; ad_47@scope_1424: +$50 (stopped by budget); $0 left

### case_402: PASS

- Decision: ad_67@scope_1425, ad_68@scope_1426; $10 of $145 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_68 claims 'Both funded ads currently open on the dancing cartoon scene with no on-screen text and no CTA visible in any shot' — the media_summary is truncated and does not establish the opening scene, on-screen text, or CTA visibility, so this creative detail is not fully supported.; The ad_68 recommendation attributes the lower cancellation rate (4.88%) to leading copy with availability, but no comparison isolating that element was run, so crediting the copy element is not supported by a controlled comparison.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3, 'get_ab_test': 2}
- Step: allocation: ad_67@scope_1425: +$52 (stopped by ad cap); $93 left; ad_68@scope_1426: +$83 (stopped by ad cap); $10 left
- Step: excluded: ad_70@scope_1425 (stock_related_cancellation_rate 13.04% misses the <= 8% limit)

### case_404: PASS

- Decision: ad_67@scope_1427, ad_68@scope_1428; $0 of $145 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 3, 'get_video_segments': 3}
- Step: allocation: ad_67@scope_1427: +$87 (stopped by ad cap); $58 left; ad_68@scope_1428: +$58 (stopped by budget); $0 left
- Step: excluded: ad_70@scope_1427 (stock_related_cancellation_rate 13.04% misses the <= 8% limit)

### case_406: PASS

- Decision: ad_114@scope_534; $73 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_534: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_113@scope_534 (primary result pending at the cutoff)

### case_407: PASS

- Decision: ad_51@scope_1279; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 5, 'get_video_segments': 2}
- Step: allocation: ad_51@scope_1279: +$125 (stopped by budget); $0 left
- Step: excluded: ad_50@scope_1279 (not allowed: question placement rule not met)

### case_408: PASS

- Decision: ad_114@scope_536; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_536: +$145 (stopped by budget); $0 left
- Step: excluded: ad_113@scope_536 (post_publish_verification_failure_rate 11.0% misses the <= 10% limit)

### case_409: PASS

- Decision: ad_212@scope_1281; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The proposed follow-up test varies the delivered image (tipping vs upright dresser), but the upright-dresser image is the one that fails the in-force trafficking note (ad-limit_897/898 require a tilted dresser with open drawers); testing it 'inside the clearance' is questionable since that visual is non-compliant for this slot.; The proposed test's held-fixed list includes 'Copy' and 'CTA' but the varied element is described only as 'the delivered image only' — acceptable, though the upright arm would not clear the trafficking note, so the test as framed may not be runnable in-scope.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_212@scope_1281: +$120 (stopped by budget); $0 left
- Step: excluded: ad_213@scope_1281 (not allowed: ad-limit_897 placement rule not met)

### case_411: PASS

- Decision: ad_171@scope_202; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The question asks where the creative edit could be repeated; the plan only funds Hyderabad and notes Pune is ineligible, but does not explicitly state there is no other eligible placement to repeat the edit in (i.e., no repeat location identified).; Minor: the rationale says the comparison was 'reported on 2026-07-26' — no such date appears in the provided facts, so this specific date is unsupported.; Minor: the rationale states the control 'gets no money because the budget is exhausted' — supported by allocation steps, but the phrasing could imply the control was rejected on merit rather than budget; acceptable but slightly vague.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_171@scope_202: +$120 (stopped by budget); $0 left; ad_85@scope_202: no room (budget exhausted)

### case_412: PASS

- Decision: ad_146@scope_135; $0 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (The rationale claims the new opening can be credited because 'the only change was the added first sentence, with offer, CTA, media, body copy, market and dates held fixed' — but the comparison's varied element is the caption sentence, and the creative copy shows ad_146 adds a new opening line while ad_13's copy differs; the claim that body copy was held fixed is contradicted by the creatives (ad_146 has an extra first sentence, so body copy is not identical).; The rationale states the two delivery blocks are '48 orders on $528.08 and 144 orders on $352.08' — these per-delivery spend figures are not in the provided data (only pooled spend $880.16 and outcome counts 48/144 are given), so the split spend numbers are unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_146@scope_135: +$130 (stopped by budget); $0 left; ad_13@scope_135: no room (budget exhausted)

### case_413: PASS

- Decision: ad_127@scope_1284; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_1284: +$160 (stopped by budget); $0 left; ad_128@scope_1284: no room (budget exhausted)

### case_414: PASS

- Decision: ad_92@scope_321, ad_93@scope_322; $41 of $184 unallocated; 3 options evaluated.
- Judge: 3/5 (Creative recommendation for ad_92 'Headline copy' claims the funded California ad 'already says "See available sizes" but only after the product line' and that existing size-cue ads 'put that message first' — but ad_173 (the cited source) has the same 'See available sizes' line after the product line, and its headline is 'Check available Air Monarch IV sizes before ordering.' The claim that the size cue is placed first in existing ads is not supported by the copy shown.; Creative recommendation for ad_92 'Call to action' says the funded California ad uses 'Shop Now' while size-cue ads use a size-specific CTA — but ad_173 and ad_218 both use 'Shop Now', not a size-specific CTA. The stated contrast is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 5}
- Step: allocation: ad_92@scope_321: +$73 (stopped by ad cap); $111 left; ad_93@scope_322: +$70 (stopped by scope room); $41 left
- Step: excluded: ad_93@scope_321 (eligible_air_monarch_iv_return_rate 13.11% misses the <= 10% limit)

### case_415: PASS

- Decision: ad_166@scope_185; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_166@scope_185: +$145 (stopped by budget); $0 left; ad_67@scope_185: no room (budget exhausted)

### case_416: PASS

- Decision: ad_107@scope_1429, ad_108@scope_1430; $15 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The question asks how many dollars can go into next week's budget; the plan states $15 unallocated but does not explicitly frame it as the amount available for next week's budget (the $140 future ad cap dated 2026-10-25 is mentioned but not connected to the next-week figure).; Minor: the rationale says the Pacific ad 'still has $15.00 of ad-cap room but cannot use it because the shared cap is reached' — this is consistent with computed cap_room_after_allocation_usd 15.0 and the shared cap of $125, so supported, but the framing of $15 as next week's budget is left implicit rather than stated.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 3, 'get_ab_test': 1}
- Step: allocation: ad_107@scope_1429: +$80 (stopped by ad cap); $60 left; ad_108@scope_1430: +$45 (stopped by shared cap ad_107+ad_108); $15 left

### case_417: PASS

- Decision: ad_24@scope_540; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_24@scope_540: +$140 (stopped by budget); $0 left; ad_25@scope_540: no room (budget exhausted)

### case_418: PASS

- Decision: ad_72@scope_542; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_542: +$150 (stopped by budget); $0 left; ad_71@scope_543: no room (budget exhausted)

### case_419: WARN

- Decision: ad_01@scope_906, ad_05@scope_907; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck credit: the 63 credited outcomes and the 45-of-63 (71.43%) settled figure belong to ad_05 in New York City, not to the New York ad being funded (ad_01). ad_01 has 63 confirmed eligible kit requests with no deck-credit discrepancy.; The rationale says the New York ad wins at $3.56 versus $4.98 'for the same ad in New York' — but $4.98 is ad_05, a different creative, so this is not a same-ad comparison and the framing is wrong.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_906: +$60 (stopped by scope room); $60 left; ad_05@scope_906: no room (scope room exhausted); ad_05@scope_907: +$35 (stopped by scope room); $25 left

### case_421: PASS

- Decision: ad_24@scope_546; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the FinServ ad's '$70 ceiling leaves $70 of room unused because the budget is exhausted' — the $70 cap room is accurate, but the reason the budget is exhausted is that the full $140 went to ad_24, which is stated correctly elsewhere; wording slightly conflates cap room with budget exhaustion.; The rationale states the counting rule (one download per eligible person, credited only when PDF delivery is confirmed, first qualifying download per person) which matches the client's requirement, but does not explicitly tie it to the 'unique_confirmed_intended_guide_download' event name — acceptable but slightly vague.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_24@scope_546: +$140 (stopped by budget); $0 left; ad_25@scope_546: no room (budget exhausted)

### case_422: PASS

- Decision: ad_01@scope_547; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_547: +$120 (stopped by budget); $0 left; ad_05@scope_547: no room (budget exhausted)

### case_423: PASS

- Decision: ad_64@scope_909; $70 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the funded ad's scope allows $140.00 but the ad cap binds, while the computed scope_cap for scope_909 is $140.00 and ad_cap is $70.00 — this is consistent, but the phrasing 'its scope allows $140.00' could be clearer that the $70.00 ad cap is the binding in-force limit.; The rationale states 'room for 19 more rejected events before it fails' — supported by computed additional_events_before_fail of 19, but it omits the rate_if_one_more_event (2.08%) which was available; not an error, just less complete.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_64@scope_909: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_63@scope_908 (request rule: In-force limit for this ad in scope_908 is $0.00 effective 2026-09-15; availability is local and cannot be transferred, so no additional spend can be funded here. The $140.00 version is superseded and the $140.00 version effective 2026-09-19 is future as of 2026-09-16.)

### case_424: PASS

- Decision: ad_157@scope_165; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_157@scope_165: +$120 (stopped by budget); $0 left; ad_46@scope_165: no room (budget exhausted)

### case_425: PASS

- Decision: ad_97@scope_1287; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_1287: +$130 (stopped by budget); $0 left; ad_98@scope_1287: no room (budget exhausted)

### case_426: PASS

- Decision: ad_21@scope_297, ad_23@scope_298; $46 of $181 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_21@scope_297: +$58 (stopped by ad cap); $123 left; ad_23@scope_298: +$77 (stopped by scope room); $46 left
- Step: excluded: ad_23@scope_297 (rejected_eligible_area_claim_rate 10.17% misses the <= 8% limit)

### case_427: PASS

- Decision: ad_185@scope_244; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_185@scope_244: +$125 (stopped by budget); $0 left; ad_135@scope_244: no room (budget exhausted)

### case_429: PASS

- Decision: nothing funded; $140 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: none
- Step: excluded: ad_107@scope_548 (first_attempt_assigned_test_link_share 93.0% misses the >= 94% limit); ad_108@scope_548 (first_attempt_assigned_test_link_share 92.0% misses the >= 94% limit)

### case_430: PASS

- Decision: ad_67@scope_913, ad_68@scope_914; $38 of $145 unallocated; 3 options evaluated.
- Judge: 3/5 (Explicit statement of available spend room per approved market (Greater London $72, West Midlands $35) as a standalone answer; Claims 'both approved markets are at their spend caps' as the reason for holding back $38, but the $38 is unallocated because scope room is exhausted after allocations, not because markets are 'at caps' in a way that misstates the room; the room figures ($72 and $35) are not clearly stated as the available room per market.; States '20 more events before it fails' for Greater London — computed says additional_events_before_fail is 20, which matches; however the rationale attributes the 3.35 points and 4.82% correctly. No error there.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 5}
- Step: allocation: ad_67@scope_913: +$72 (stopped by scope room); $73 left; ad_68@scope_913: no room (scope room exhausted); ad_68@scope_914: +$35 (stopped by scope room); $38 left

### case_431: PASS

- Decision: ad_24@scope_550; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_24@scope_550: +$140 (stopped by budget); $0 left
- Step: excluded: ad_25@scope_550 (intended_audience_share_of_delivered_guides 78.69% misses the >= 84% limit)

### case_432: PASS

- Decision: ad_23@scope_552; $68 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit answer to whether the next creative should be revised (the client's core question) — the plan only implies it via the proposed comparison and recommendations; No explicit statement of what should happen to the test beyond 'wait for the settled count' (e.g., whether to hold, pause, or proceed); Rationale states ad_21 secondary headroom as '1.94 points of room' and 'would still pass at 6.26%' — these figures belong to ad_23 (30 of 495), not ad_21 (which is 2.03 points and 6.12%); the numbers are misattributed to the wrong ad; Rationale says 'the West Midlands scope is ineligible' as a reason for leaving $68 unallocated, but the actual stated reason for the unallocated amount is the ad cap being reached; the West Midlands point is true but not the operative cause and is presented as if it were)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_23@scope_552: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_21@scope_552 (primary result pending at the cutoff)

### case_433: PASS

- Decision: ad_24@scope_253; $30 of $140 unallocated; 1 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 5, 'query_performance': 1, 'inspect_creative': 3, 'get_delivery': 1, 'get_video_segments': 1}
- Step: allocation: ad_24@scope_253: +$110 (stopped by scope room); $30 left

### case_434: PASS

- Decision: ad_64@scope_918; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_64@scope_918: +$140 (stopped by budget); $0 left; ad_63@scope_916: no room (budget exhausted)

### case_435: PASS

- Decision: ad_220@scope_1289; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says 'Chicago stays at $0 because that scope is not eligible' — supported by scope_1290 eligible=0, but Chicago was not part of the client's question, so it is extraneous rather than wrong.; Minor: the creative recommendation for the end card cites segment CTA pull (0.96/0.98 per 100 starts) as a reason to keep it, but those figures come from the winning delivery's segments and are not a controlled comparison isolating the end card; the 'keep' recommendation is defensible on the approved-package basis but the causal framing is slightly loose.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_video_segments': 4}
- Step: allocation: ad_220@scope_1289: +$160 (stopped by budget); $0 left
- Step: excluded: ad_221@scope_1289 (not allowed: ad-limit_945 placement rule not met)

### case_436: PASS

- Decision: ad_68@scope_920; $73 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale states the Greater London ad's "$15.0 scope cap is also local and non-transferable" — the $15.0 figure is the scope cap in computed.scopes, but the non-transferability reason in the evidence pertains to the ad's in-force max_spend of $0.0, so attributing non-transferability to the scope cap is a slight conflation.; Minor: the rationale says the $145.0 approval "only takes effect 2026-12-21" — this is a future limit (ad-limit_342) correctly flagged as future, but describing it as an "approval" that takes effect is acceptable only as a future term; wording is slightly loose.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_68@scope_920: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_67@scope_919 (request rule: In-force max_spend_usd is 0.0 effective 2026-12-16; availability is local and cannot be transferred.)

### case_437: PASS

- Decision: ad_127@scope_237; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_237: +$160 (stopped by budget); $0 left
- Step: excluded: ad_183@scope_237 (featured_bar_substitution_rate pending at the cutoff)

### case_438: PASS

- Decision: ad_163@scope_179; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_163@scope_179: +$135 (stopped by budget); $0 left; ad_58@scope_179: no room (budget exhausted)

### case_440: PASS

- Decision: ad_29@scope_556; $7 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_29@scope_556: booked the complete $138 block (ad-limit_712); projected 19 outcomes

### case_441: WARN

- Decision: ad_47@scope_921, ad_47@scope_922; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims ad_46 'gets nothing because the Northeast cap is already full' and that '$25 stays unallocated because no approved market has room left.' This is wrong: ad_46@scope_921 has cap_room_after_allocation_usd of 60.0 and fundable=true; the $25 is unallocated because the client's allocations only used $95 of the $120 budget, not because caps are exhausted.; The rationale says 'both markets' spend caps are used up' as the reason for holding back $25 — the West Coast scope cap is 35 and was fully allocated, but the Northeast ad_46 cap room (60) remains open, so the blanket 'no approved market has room left' claim is unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_47@scope_921: +$60 (stopped by scope room); $60 left; ad_46@scope_921: no room (scope room exhausted); ad_47@scope_922: +$35 (stopped by scope room); $25 left

### case_442: PASS

- Decision: ad_12@scope_294, ad_13@scope_293; $20 of $120 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says the bundle's combined uninstall rate is '2 of 30, or 6.67%' — this matches the computed allocation step, but the per-market projected rates (Seattle 1/12 = 8.33%, Boston 1/18 = 5.56%) are not stated, though they are within the 12% per-market cap.; Minor: the rationale does not explicitly note that the bundle overlaps and excludes both standalone buys (buy-at-most-once), though the chosen option is consistent with that constraint.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_video_segments': 1, 'inspect_creative': 2}
- Step: allocation: Two-market bundle: feasible ($100, 17 outcomes, secondary 2/30 (6.67%)); Boston text: feasible ($60, 8 outcomes, secondary 1/20 (5.00%)); Seattle video: rejected (combined secondary 3/20 (15.00%) misses <= 10%); Seattle video + Boston text: rejected (scope scope_293 secondary 3/20 (15.00%) misses per-scope <= 12%); chosen: Two-market bundle ($100, 17 outcomes, secondary 2/30 (6.67%))
- Step: excluded: ad_12@scope_293 (seven_day_uninstall_rate 12.07% misses the <= 10% limit)

### case_443: PASS

- Decision: ad_63@scope_923; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_923: +$140 (stopped by budget); $0 left; ad_64@scope_924: no room (budget exhausted)

### case_444: WARN

- Decision: ad_85@scope_925, ad_86@scope_926; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the remaining $25 stays unallocated because 'every approved market is at its spend cap' and 'the home-goods ad has no room left in Hyderabad.' This is wrong: ad_86@scope_925 has cap_room_after_allocation_usd of 60.0 and is fundable, and the allocation_steps show ad_86@scope_925 was skipped only because scope_925's scope room was exhausted by ad_85, not because the ad itself has no room. The stated reason contradicts the facts.; The rationale says 'All outcome counts are settled, so no results are pending before the 2026-11-21 deadline,' but the deck-credit discussion itself references a planning deck figure (147) that is not a settled qualifying count, so the blanket 'no results pending' framing is at best imprecise.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_925: +$60 (stopped by scope room); $60 left; ad_86@scope_925: no room (scope room exhausted); ad_86@scope_926: +$35 (stopped by scope room); $25 left

### case_446: PASS

- Decision: ad_101@scope_324, ad_102@scope_323; $54 of $176 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_102@scope_323: +$51 (stopped by ad cap); $125 left; ad_101@scope_324: +$71 (stopped by scope room); $54 left
- Step: excluded: ad_101@scope_323 (paid_pickup_cancellation_rate 10.71% misses the <= 8% limit)

### case_447: PASS

- Decision: ad_05@scope_930; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_05 'uses the full eligible scope cap of $120' — the $120 is the budget allocation, and the scope cap is also $120, so the statement is loosely worded but not wrong.; The rationale says the other New York ad 'has $120 of cap room but no budget left' — supported (cap_room_after_allocation_usd 120.0, funded 0), though it could clarify that scope_929 is ineligible while ad_01@scope_930 is the eligible-but-unfunded option.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_05@scope_930: +$120 (stopped by budget); $0 left; ad_01@scope_930: no room (budget exhausted)

### case_448: PASS

- Decision: ad_97@scope_1292; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_1292: +$130 (stopped by budget); $0 left; ad_98@scope_1292: no room (budget exhausted)

### case_449: PASS

- Decision: ad_173@scope_206; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 4}
- Step: allocation: ad_173@scope_206: +$125 (stopped by budget); $0 left; ad_92@scope_206: no room (budget exhausted)

### case_450: PASS

- Decision: ad_128@scope_933; $0 of $160 unallocated; 4 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_128@scope_933: +$160 (stopped by budget); $0 left; ad_127@scope_933: no room (budget exhausted)
- Step: excluded: ad_127@scope_932 (zero scope spend cap); ad_128@scope_932 (zero scope spend cap)

### case_451: PASS

- Decision: ad_50@scope_1294; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_50@scope_1294: +$125 (stopped by budget); $0 left
- Step: excluded: ad_51@scope_1294 (not allowed: question placement rule not met)

### case_452: PASS

- Decision: ad_72@scope_1297; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_72@scope_1297: +$150 (stopped by budget); $0 left
- Step: excluded: ad_71@scope_1296 (not allowed: question placement rule not met)

### case_453: PASS

- Decision: ad_98@scope_558; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_98@scope_558: +$130 (stopped by budget); $0 left
- Step: excluded: ad_97@scope_558 (seven_day_uninstall_rate 11.0% misses the <= 10% limit)

### case_454: PASS

- Decision: ad_215@scope_1299; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1}
- Step: allocation: ad_215@scope_1299: +$155 (stopped by budget); $0 left
- Step: excluded: ad_214@scope_1299 (not allowed: ad-limit_909 placement rule not met)

### case_455: PASS

- Decision: ad_217@scope_1301; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The plan cites the go-live cue as the served Telugu body copy and the shared studio image, but does not cite a specific timestamp (e.g., the in-force limit effective_on 2026-11-18) as an alternative anchor; the question asked for a timestamp, image detail, or line of copy, and the line of copy is provided, so this is a minor gap rather than an error.; The rationale says the English arm is 'excluded by the language rule, not by performance' — supported — but the comparison finding correctly notes the comparison is between whole ads, not a single element; this is handled well.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3, 'get_ab_test': 1}
- Step: allocation: ad_217@scope_1301: +$120 (stopped by budget); $0 left
- Step: excluded: ad_216@scope_1301 (request rule: In-force Hyderabad handoff requires the offer explanation in Telugu body copy; ad_216's delivered body copy is English, so it cannot go live today.)

### case_456: PASS

- Decision: ad_194@scope_1303; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (The plan does not explicitly state that the completed test's observed lift cannot be banked as a number beyond noting the arms differ as a whole; it does address this but could be clearer on 'how much lift can be used' (answer: none as a causal number, only the whole-ad benchmark).; The creative recommendation citing reference '00:10.8–00:12' for the Quick Share labeled screen conflicts with the gate evidence, which places the labeled screen at 00:08.8–00:10.8; the 00:10.8–00:12 segment is cited for retention (88.7%) but the labeled-screen timestamp is misattributed.; The third creative recommendation says the funded edit's played window begins at 00:07.8 so the cue is not being tested, but the 'SAMSUNG presents' cue is required to be visible in the served window per the handoff; the reasoning is slightly muddled though the keep-instruction is correct.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 2, 'get_delivery': 2, 'get_video_segments': 4}
- Step: allocation: ad_194@scope_1303: +$160 (stopped by budget); $0 left
- Step: excluded: ad_195@scope_1303 (not allowed: ad-limit_789 placement rule not met)

### case_457: PASS

- Decision: ad_167@scope_189; $0 of $150 unallocated; 2 options evaluated.
- Judge: 3/5 (Reconciliation of the assignment audit, paid receipts, and rejected codes is not actually performed — the plan only says those counts are absent and restates the 81 purchases and 27 of 321 rejected codes without reconciling them against the audit or paid receipts; The 'one paid receipt-verified purchase per eligible campaign code' counting rule is not explicitly applied or confirmed in the rationale; The plan asserts 'both historical arms used the full uncropped image' — this is not supported by the provided records (no evidence about how historical arms rendered the image); The comparison 'varied' element is described as adding a caption, but the ad_167 copy also prepends a sentence; the claim that the only change was the added caption is consistent with computed creatives, so acceptable, though the 'held_fixed' claim of 'matched audit window' is not evidenced in the records)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1}
- Step: allocation: ad_167@scope_189: +$150 (stopped by budget); $0 left; ad_71@scope_189: no room (budget exhausted)

### case_458: PASS

- Decision: ad_159@scope_169; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_159@scope_169: +$125 (stopped by budget); $0 left; ad_50@scope_169: no room (budget exhausted)

### case_459: WARN

- Decision: ad_24@scope_1306; $30 of $140 unallocated; 2 options evaluated.
- Judge: 2/5 (The plan concludes the test should be booked on Standard with results read 2026-02-26, but the client asked whether a meaningful test can run by the February 25 readout. Standard's fits_deadline is false (result_date 2026-02-26, one day late), and Accelerated fits_deadline true but fits_sample false (13 available per arm vs 16 needed). So no option satisfies both sample and deadline; the plan should state that a meaningful opening-copy test cannot be completed by the February 25 readout, rather than recommending booking Standard.; The 'choose the larger sample if both fit' rule is misapplied: the plan picks Standard as 'the larger qualifying option' even though Standard does not fit the deadline, so it is not a qualifying option for the stated readout.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 5, 'get_delivery': 2}
- Step: allocation: ad_24@scope_1306: +$110 (stopped by scope room); $30 left; ad_25@scope_1306: no room (scope room exhausted)

### case_460: PASS

- Decision: ad_123@scope_935; $0 of $155 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says ad_123@scope_935 is 'the most efficient qualified delivery,' but ad_124@scope_936 has better efficiency ($3.71 per outcome, 26.95 outcomes per $100, $10.32 net per dollar); that option is correctly excluded for a zero scope cap, but the superlative is imprecise without noting the exclusion.; The rationale calls ad_124@scope_935 'the other New York ad' and 'the second New York scope has a zero spend cap' — both scopes are New York; the wording conflates ad vs scope but the underlying facts (ad_124@scope_935 less efficient, scope_936 zero cap) are supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_935: +$155 (stopped by budget); $0 left; ad_124@scope_935: no room (budget exhausted)
- Step: excluded: ad_123@scope_936 (zero scope spend cap); ad_124@scope_936 (zero scope spend cap)

### case_461: PASS

- Decision: ad_97@scope_560; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_560: +$130 (stopped by budget); $0 left; ad_98@scope_560: no room (budget exhausted)

### case_462: PASS

- Decision: ad_11@scope_939; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_939: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_09@scope_938 (zero spend cap (ad-limit_355))

### case_463: PASS

- Decision: ad_92@scope_940, ad_93@scope_941; $28 of $125 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of which creative version (ad_92 vs ad_93) should be funded as the single credited version — the plan funds two different creatives across markets rather than resolving the deck's credit to one version; Rationale says 'the California ad wins on cost per retained order at $3.31 versus $4.73 for the same ad in California' — this is self-contradictory wording (comparing ad_92 to ad_93 in the same market, not 'the same ad'); Rationale says 'both approved markets are at their spend caps: California is full at $62 and New York at $35' — New York's scope cap is $35 and is full, but California's scope cap is $62 and is full; the phrasing conflates ad caps and scope caps, though the numbers match)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_940: +$62 (stopped by scope room); $63 left; ad_93@scope_940: no room (scope room exhausted); ad_93@scope_941: +$35 (stopped by scope room); $28 left

### case_464: PASS

- Decision: ad_11@scope_943; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_943: +$125 (stopped by budget); $0 left; ad_09@scope_943: no room (budget exhausted)

### case_465: PASS

- Decision: ad_37@scope_1431, ad_38@scope_1432; $10 of $155 unallocated; 3 options evaluated.
- Judge: 3/5 (The creative recommendation for ad_38 claims its CTA is 'the one element that differs from the California ad's CTA wording' and attributes the 9.32% vs 29.69% conversion gap to it; but ad_37 and ad_38 differ in copy, CTA, and media (silver vs matte black render), so crediting the CTA alone violates the single-element-change rule and is unsupported.; The ad_38 CTA recommendation is a comparison finding presented without a controlled test; the plan itself notes it is a hypothesis, but the stated reason still asserts the CTA is the sole differing element, which the creatives contradict.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3}
- Step: allocation: ad_37@scope_1431: +$57 (stopped by ad cap); $98 left; ad_38@scope_1432: +$88 (stopped by ad cap); $10 left
- Step: excluded: ad_154@scope_1431 (invalid_estimate_rate 13.4% misses the <= 8% limit)

### case_466: PASS

- Decision: ad_11@scope_562; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_562: +$125 (stopped by budget); $0 left
- Step: excluded: ad_09@scope_562 (late_gift_fulfillment_rate 7.0% misses the <= 6% limit)

### case_467: PASS

- Decision: ad_13@scope_945; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_13@scope_945: +$130 (stopped by budget); $0 left; ad_12@scope_946: no room (budget exhausted)

### case_468: PASS

- Decision: ad_123@scope_947; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_947: +$155 (stopped by budget); $0 left; ad_124@scope_948: no room (budget exhausted)

### case_469: PASS

- Decision: ad_37@scope_1309; $0 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (Rationale says ad_38 'has no cap room left after the budget is used' — the computed cap_room_after_allocation_usd for ad_38 is 155.0; it is unfunded because the budget was exhausted, not because it lacks cap room.; Rationale calls delivery_2278's scope 'ineligible California scope' — the extract shows in_case_scope true and scope_eligible 0; the 'ineligible' framing is loosely supported but the extract's scope eligibility is 0, so wording is imprecise.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_1309: +$155 (stopped by budget); $0 left; ad_38@scope_1309: no room (budget exhausted)

### case_470: PASS

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: none
- Step: excluded: ad_101@scope_564 (observed net value is not positive); ad_102@scope_564 (observed net value is not positive)

### case_471: PASS

- Decision: ad_153@scope_152; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_153@scope_152: +$150 (stopped by budget); $0 left; ad_33@scope_152: no room (budget exhausted)

### case_472: WARN

- Decision: ad_51@scope_949, ad_51@scope_950; $28 of $125 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck's credit for the Cozy Cottage video (ad_50) is overstated, saying 'of the 184 outcomes it credits, only 136 (73.91%) are settled qualifying orders.' This misattributes the 184 figure: per the facts, ad_50 in the Northeast was credited 184 by the deck, of which 136 (73.91%) are settled qualifying outcomes. The 184 outcomes belong to ad_51@scope_949, not ad_50. The analyst conflated the two variants' numbers.; The rationale says 'all counts here are settled, so no result is pending past the 2026-12-20 deadline' — this is consistent with outcome_count_status 'settled', but the framing around the 184/136 mix-up makes the settled-count claim misleading as applied to ad_50.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 3, 'get_video_segments': 3}
- Step: allocation: ad_51@scope_949: +$62 (stopped by scope room); $63 left; ad_50@scope_949: no room (scope room exhausted); ad_51@scope_950: +$35 (stopped by scope room); $28 left

### case_473: PASS

- Decision: ad_38@scope_952; $78 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_38@scope_952: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_37@scope_951 (zero spend cap (ad-limit_371))

### case_474: PASS

- Decision: ad_182@scope_231; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_182@scope_231: +$155 (stopped by budget); $0 left; ad_123@scope_231: no room (budget exhausted)

### case_477: PASS

- Decision: ad_12@scope_568; $14 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_12@scope_568: booked the complete $116 block (ad-limit_719); projected 18 outcomes

### case_479: PASS

- Decision: ad_181@scope_227; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_video_segments': 2}
- Step: allocation: ad_181@scope_227: +$150 (stopped by budget); $0 left; ad_117@scope_227: no room (budget exhausted)

### case_480: PASS

- Decision: ad_58@scope_955; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_955: +$135 (stopped by budget); $0 left; ad_61@scope_956: no room (budget exhausted)

### case_481: PASS

- Decision: ad_107@scope_572; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_107@scope_572: +$140 (stopped by budget); $0 left; ad_108@scope_572: no room (budget exhausted)

### case_482: WARN

- Decision: ad_101@scope_574; $68 of $135 unallocated; 2 options evaluated.
- Judge: 2/5 (Rationale claims 'no in-force limit exists for the second Los Angeles ad' — the limits list only shows ad-limit_113 for ad_101; asserting no limit exists for ad_102 is not supported by the evidence.; Creative recommendation attributes ad_101's 48 fulfilled orders to the two-cup image ('the two-cup image is the clearest visible difference'), but the two ads differ in multiple elements (item_count 2 vs 1, colors, layout, copy context); crediting a single creative element requires a comparison that changed that element alone, which is not established.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_101@scope_574: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_102@scope_574 (settled count of 0 qualifying outcomes at the cutoff)

### case_483: PASS

- Decision: ad_67@scope_1312; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says delivery_2282 'sits in a non-eligible scope,' but the comparability data shows in_case_scope true and scope_eligible 0; the not-usable verdict is correctly grounded in the different success event (outbound_click vs fulfilled_featured_multipack_order) and different reporting window, so the conclusion stands but the scope wording is loosely supported.; The rationale states 'No results are pending,' which is consistent with confirmed statuses but is an inference not explicitly stated in the evidence; it is not contradicted.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_1312: +$145 (stopped by budget); $0 left; ad_68@scope_1312: no room (budget exhausted)

### case_484: PASS

- Decision: ad_63@scope_957; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_957: +$140 (stopped by budget); $0 left; ad_64@scope_959: no room (budget exhausted)

### case_485: PASS

- Decision: ad_46@scope_1315; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_1315: +$120 (stopped by budget); $0 left; ad_47@scope_1315: no room (budget exhausted)

### case_486: PASS

- Decision: ad_165@scope_183; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_165@scope_183: +$140 (stopped by budget); $0 left; ad_63@scope_183: no room (budget exhausted)

### case_487: PASS

- Decision: ad_05@scope_576; $60 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_05@scope_576: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_01@scope_576 (primary result pending at the cutoff)

### case_488: PASS

- Decision: ad_75@scope_961; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says London's 88 qualifying outcomes come 'from 352 bookings (25.0%)', but 352 is the test_drive_booked count and 25.0% is the attended/test_drive_booked share, not a share of bookings per se; wording is slightly loose though the underlying numbers are supported.; The rationale states the West Midlands scope 'allows $130' and its ad limit is '$77' — both supported (scope_cap 130, ad_cap 77) — but it does not explicitly note that ad_76 is fundable and would have $77 of room if budget remained; this is a minor omission rather than an error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_961: +$155 (stopped by budget); $0 left; ad_76@scope_962: no room (budget exhausted)

### case_490: PASS

- Decision: ad_75@scope_317, ad_76@scope_318; $41 of $204 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_75 attributes the London ad's lower booking-to-attendance (46.0% vs 51.72%) to the booking cue/CTA, but the two ads differ in multiple elements (copy, CTA, imagery), so the comparison does not isolate the cue alone.; Creative recommendation for ad_76 proposes adding a reminder/confirmation step to cut no-shows, but no evidence in the data supports that this change would reduce the no-show rate.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_317: +$85 (stopped by ad cap); $119 left; ad_76@scope_318: +$78 (stopped by scope room); $41 left
- Step: excluded: ad_76@scope_317 (dealer_no_show_rate 20.69% misses the <= 18% limit)

### case_491: PASS

- Decision: ad_132@scope_964; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale calls ad_132 a 'Texas Facebook ad' but the creative copy references LinkedIn Ads; the platform field says Facebook, so this is a labeling ambiguity rather than a hard error.; Minor: '92.86% of this ad's sandbox drafts became published campaigns' is the complement of the failure rate (182 of 196), which is supported, but framing it as a 'funnel' conversion is a slight interpretive stretch.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_132@scope_964: +$120 (stopped by budget); $0 left; ad_131@scope_964: no room (budget exhausted)

### case_492: PASS

- Decision: ad_124@scope_967; $78 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_967: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_123@scope_966 (request rule: In-force max_spend_usd is 0.0; availability is local and cannot be transferred.)

### case_494: PASS

- Decision: ad_09@scope_1318; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation's 'reason' asserts that making the saving visually dominant 'should lift gift-shopper engagement' — a speculative causal claim not supported by any comparison (comparisons are empty and the peer ad is not usable as a benchmark).; The proposed change bundles multiple elements (price-tag shape, ornaments, offer framing) rather than a single element, and the 'reason' references the client's own 5% saving as a driver, which is not evidenced.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_09@scope_1318: +$125 (stopped by budget); $0 left; ad_11@scope_1318: no room (budget exhausted)

### case_495: PASS

- Decision: ad_131@scope_1433, ad_132@scope_1434; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2}
- Step: allocation: ad_131@scope_1433: +$70 (stopped by ad cap); $50 left; ad_132@scope_1434: +$50 (stopped by budget); $0 left

### case_497: PASS

- Decision: ad_113@scope_581; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_113@scope_581: +$145 (stopped by budget); $0 left; ad_114@scope_581: no room (budget exhausted)

### case_498: PASS

- Decision: ad_68@scope_583; $73 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_68@scope_583: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_67@scope_583 (primary result pending at the cutoff)

### case_499: PASS

- Decision: ad_41@scope_970; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_41@scope_970: +$160 (stopped by budget); $0 left; ad_42@scope_971: no room (budget exhausted)

### case_500: PASS

- Decision: ad_139@scope_1435, ad_140@scope_1436; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 3, 'get_video_segments': 2}
- Step: allocation: ad_139@scope_1435: +$75 (stopped by ad cap); $55 left; ad_140@scope_1436: +$55 (stopped by budget); $0 left

### case_501: PASS

- Decision: ad_164@scope_181; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_164@scope_181: +$140 (stopped by budget); $0 left; ad_63@scope_181: no room (budget exhausted)

### case_502: PASS

- Decision: ad_01@scope_1321; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_1321: +$120 (stopped by budget); $0 left; ad_05@scope_1321: no room (budget exhausted)

### case_503: PASS

- Decision: ad_186@scope_246; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_186@scope_246: +$125 (stopped by budget); $0 left; ad_135@scope_246: no room (budget exhausted)

### case_505: PASS

- Decision: ad_117@scope_975, ad_118@scope_976; $40 of $150 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of how much available room exists in each approved market (California $75, Florida $35) beyond the allocation narrative; Does not address ad_118@scope_975 (California) as an approved market with room that delivery-level results support — it has $75 cap room and is fundable, yet was left unfunded without justification; Rationale says 'no approved market has room left' but ad_118@scope_975 has cap_room_after_allocation_usd 75.0 and is fundable — the claim that no approved market has room is contradicted by the facts; The deck-credit correction (108 of 162, 66.67%) is supported, but the plan does not explain why ad_118 in California is excluded despite having room and passing the secondary limit)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_975: +$75 (stopped by scope room); $75 left; ad_118@scope_975: no room (scope room exhausted); ad_118@scope_976: +$35 (stopped by scope room); $40 left

### case_507: PASS

- Decision: ad_37@scope_586; $0 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of which creative keeps the invalid estimate rate at or below 8% as a comparative answer (ad_38 at 6.0% also meets the cap with 2.0 points of cushion, but the plan only discusses ad_37's headroom); The rationale says ad_37 'is the only option that can absorb the full $155 because the other ad's cap room is $155 but the budget is exhausted after the first booking' — this is misleading: ad_38 has $155 cap room and is fundable; it simply wasn't funded because the budget was allocated to ad_37 first, not because it couldn't absorb the spend; The rationale says 'the New York scope is not eligible, so nothing is booked there' — supported (scope_587 eligible=0), but the plan does not note that ad_38 also meets the 8% cap with 2.0 points of cushion and 19 additional events before fail, which is relevant to the secondary constraint question)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_586: +$155 (stopped by budget); $0 left; ad_38@scope_586: no room (budget exhausted)

### case_510: PASS

- Decision: ad_132@scope_590; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative description 'coffee-and-smoke scene' is not supported by the media summary, which describes a woman holding a white mug with 'Cut the bull$pend.' text and colors red, white, brown, silver — no smoke is mentioned.; The rationale does not explicitly restate the counting rule as a constraint on the decision beyond describing it, but it does address it adequately.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_132@scope_590: +$120 (stopped by budget); $0 left
- Step: excluded: ad_131@scope_590 (first_sandbox_publish_failure_rate 11.0% misses the <= 10% limit)

### case_512: WARN

- Decision: ad_11@scope_980, ad_11@scope_981; $28 of $125 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale mislabels the creative: ad_11 is the AirPods Max 2 version, but the deck-credit claim is inverted. The deck credited 238 units for ad_09 (Apple Watch) in Twin Cities, of which 154 (64.71%) are settled qualifying outcomes — the plan says 'the deck's 238 credited units for the Apple Watch version are only 154 settled qualifying outcomes (64.71%)' which is actually correct, but it also states ad_11 has 'the strongest delivery-level results' while the deck credit belongs to ad_09; the plan conflates the two.; The rationale says 'The Apple Watch version gets nothing because the Twin Cities cap is fully used by the AirPods version' — this is consistent with the allocation steps, but the plan never addresses that ad_09 has the deck credit the question asks about; it should clarify the credited creative is ad_09 and explain why ad_11 is still funded on cost-per-outcome grounds.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_980: +$62 (stopped by scope room); $63 left; ad_09@scope_980: no room (scope room exhausted); ad_11@scope_981: +$35 (stopped by scope room); $28 left

### case_513: PASS

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (Did not explicitly identify which inventory-approved product-card image matches the LA placement (the two-cup green-topped matcha card, ad_101, is the one whose artwork matches the in-force rule; ad_102's single-cup Da Hong Pao image does not); States the latest closed cancellation cohort rate 'cannot be reported because no closed cohort rows were supplied,' but the data provides confirmed closed cohort results (ad_101: 31 of 348 = 8.91%; ad_102: 18 of 306 = 5.88%), so this claim is weakly supported/incorrect; Says ad_101 'would fail with even one more cancellation (9.2%)' — the computed rate_if_one_more_event is 9.2%, but the cohort already fails at 8.91%, so framing it as a future failure is misleading)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: none
- Step: excluded: ad_101@scope_1323 (paid_pickup_cancellation_rate 8.91% misses the <= 8% limit); ad_102@scope_1323 (not allowed: ad-limit_659 placement rule not met)

### case_514: PASS

- Decision: ad_93@scope_983; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_93@scope_983: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_92@scope_982 (request rule: In-force operations approval leaves $0.0 available for ad_92 in scope_982: approved colorway and sizes available to ship; availability is local and cannot be transferred.)

### case_515: PASS

- Decision: ad_71@scope_1438, ad_72@scope_1437; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (Explicit statement of whether the recommended comparison addresses the draft creative question (the plan implies it but does not directly answer 'does it address the question?'); Creative recommendations cite headline text (e.g., 'ALL OF AMUL.', 'ALL IN ONE PLACE.', 'AMUL PARLOUR NOW OPEN AT', 'VIDYA NAGAR...') that is not present in the provided creative copy/media summaries; the media_summary for ad_72 only lists colors and a partial layout, and ad_71's copy does not contain the quoted lines, so these quoted creative details are unsupported.; The claim that ad_72 'puts the brand line first and the parlour location lower down' and that ad_71 has 'YOUR FAVOURITE FLAVOURS, NOW CLOSER TO YOU.' is not supported by the given creative copy.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1437: +$85 (stopped by ad cap); $65 left; ad_71@scope_1438: +$65 (stopped by budget); $0 left

### case_516: PASS

- Decision: ad_11@scope_1325; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_11@scope_1325: +$125 (stopped by budget); $0 left
- Step: excluded: ad_09@scope_1325 (not allowed: question placement rule not met)

### case_517: PASS

- Decision: ad_33@scope_1328; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_1328: +$150 (stopped by budget); $0 left; ad_34@scope_1328: no room (budget exhausted)

### case_518: PASS

- Decision: ad_127@scope_594; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_594: booked the complete $160 block (ad-limit_764); projected 31 outcomes

### case_519: PASS

- Decision: ad_24@scope_984; $0 of $140 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_24@scope_984: +$140 (stopped by budget); $0 left; ad_25@scope_986: no room (budget exhausted)
- Step: excluded: ad_24@scope_985 (zero scope spend cap)

### case_520: PASS

- Decision: ad_13@scope_596; $7 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_13@scope_596: booked the complete $123 block (ad-limit_724); projected 13 outcomes

### case_521: PASS

- Decision: ad_75@scope_598; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_598: +$155 (stopped by budget); $0 left; ad_76@scope_598: no room (budget exhausted)

### case_522: PASS

- Decision: ad_93@scope_600; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_93@scope_600: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_92@scope_600 (primary result pending at the cutoff)

### case_523: PASS

- Decision: ad_85@scope_1439, ad_86@scope_1440; $15 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The ad_86 creative recommendation attributes the weaker cost per outcome to the visual ('the visual is the first thing to test'), but no comparison isolated the image element, so the causal claim about the image is not supported by a single-element comparison.; The ad_86 proposed change (adding a delivery-check cue to the image) is not clearly tied to the stated PIN-code eligibility copy question, which concerns copy wording rather than imagery.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_1439: +$70 (stopped by ad cap); $50 left; ad_86@scope_1440: +$35 (stopped by shared cap ad_85+ad_86); $15 left

### case_525: PASS

- Decision: ad_108@scope_601; $70 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale says '7 more events absorbable before it would fail' for ad_108, but computed shows additional_events_before_fail of 7 with max_events_tolerated_in_cohort of 7 — the phrasing is defensible but slightly ambiguous versus the exact computed field.; Rationale attributes the $70 unallocated remainder to the ad cap and US Pacific ineligibility, which is supported, but does not explicitly note the scope cap of $140; minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_108@scope_601: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_107@scope_601 (primary result pending at the cutoff)

### case_526: PASS

- Decision: ad_97@scope_990, ad_98@scope_991; $30 of $130 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of which creative version (ad_97 vs ad_98) is the recommended funded version beyond the allocation listing; No explicit confirmation that the success event definition matches the client's stated definition (it is restated but not tied to the 'first paid app order after ad-attributed new install, once fulfilled' wording as the chosen counting rule); Rationale says 'Texas has no ad-level in-force limit, so no further limit-based booking quote is available there' — but the $30 unallocated is because Texas scope room is exhausted ($35 cap), not because of absence of an ad-level limit; the stated reason is misleading though the allocation outcome is correct; Rationale frames ad_98@scope_990 as 'not funded' due to 57.14% settled, but the actual binding reason is that Colorado scope room ($65) is already exhausted by ad_97; the settled-outcome framing is a secondary point and could mislead)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_990: +$65 (stopped by scope room); $65 left; ad_98@scope_990: no room (scope room exhausted); ad_98@scope_991: +$35 (stopped by scope room); $30 left

### case_528: PASS

- Decision: ad_174@scope_211; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_174@scope_211: +$130 (stopped by budget); $0 left; ad_97@scope_211: no room (budget exhausted)

### case_529: WARN

- Decision: ad_93@scope_994, ad_93@scope_995; $28 of $125 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale says the deck's 200 credited California outcomes are for ad_92 and that only 140 of those 200 settled as retained orders, but the deck_credit_fact attributes the 200 credited outcomes to ad_92 in California while the question credits one creative; the plan then funds ad_93, yet the deck credit fact belongs to ad_92, so the rationale conflates which creative the deck credited and which is funded.; The rationale states 'the deck's 200 credited California outcomes for ad_92 are not all qualifying, since only 140 of those 200 (70.0%) settled as retained orders' — this is supported, but it is presented as the reason to fund ad_93, while the deck credit was for ad_92; the creative-credit logic is internally inconsistent.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_93@scope_994: +$62 (stopped by scope room); $63 left; ad_92@scope_994: no room (scope room exhausted); ad_93@scope_995: +$35 (stopped by scope room); $28 left

### case_531: PASS

- Decision: ad_177@scope_219; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2}
- Step: allocation: ad_177@scope_219: +$140 (stopped by budget); $0 left; ad_107@scope_219: no room (budget exhausted)

### case_532: PASS

- Decision: ad_11@scope_1441; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_1441: +$125 (stopped by budget); $0 left; ad_09@scope_1441: no room (budget exhausted)

### case_533: PASS

- Decision: ad_41@scope_1442, ad_42@scope_1443; $10 of $160 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3}
- Step: allocation: ad_41@scope_1442: +$60 (stopped by ad cap); $100 left; ad_42@scope_1443: +$90 (stopped by ad cap); $10 left
- Step: excluded: ad_45@scope_1442 (eligible_fold8_return_rate 15.0% misses the <= 10% limit)

### case_534: PASS

- Decision: ad_131@scope_1331; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_1331: +$120 (stopped by budget); $0 left; ad_132@scope_1331: no room (budget exhausted)

### case_535: PASS

- Decision: ad_63@scope_605; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_605: +$140 (stopped by budget); $0 left; ad_64@scope_605: no room (budget exhausted)

### case_536: PASS

- Decision: ad_204@scope_1333; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The question asks to 'compare the video viewers received' — the plan does not explicitly compare viewer/engagement metrics (impressions, clicks, CTR, interaction rate, or segment retention/CTA rates) between the two videos; it only compares cost per outcome and secondary rates.; The creative recommendation citing video-segment_586 (00:21.9–00:23.4, 0.61 CTA per 100 starts, 78.49% retention) as 'the best CTA rate in the funded video's played window' is supported by the segment data, but the recommendation to 'keep the current edit' is a creative judgment not tied to a controlled comparison — acceptable as a keep recommendation, though weakly framed.; The proposed follow-up varies CTA only ('Learn More' vs 'Sign Up'), which is a valid single-element isolation, but the rationale 'the other arm used Sign Up and settled at $7.87' conflates the whole-ad difference with the CTA effect; the plan does acknowledge the completed test cannot credit a single element, so this is a minor tension rather than an error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_204@scope_1333: +$140 (stopped by budget); $0 left
- Step: excluded: ad_205@scope_1333 (not allowed: ad-limit_849 placement rule not met)

### case_537: PASS

- Decision: ad_55@scope_996, ad_55@scope_997; $30 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says the $30 is unallocated 'because both markets' spend caps are used up' — accurate for the two approved scopes, but the phrasing could be clearer that it is scope room, not a global cap, that binds.; Minor: the deck-credit correction is stated correctly (35 of 65 = 53.85% settled), but the rationale does not explicitly note that ad_54's own no-show rate (17.97%) also passes the limit — it is excluded on cost-per-outcome and cap room, which is the right reason, but the wording 'gets nothing because the Northeast cap is exhausted' is the only justification given.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_55@scope_996: +$65 (stopped by scope room); $65 left; ad_54@scope_996: no room (scope room exhausted); ad_55@scope_997: +$35 (stopped by scope room); $30 left

### case_538: WARN

- Decision: ad_23@scope_999; $0 of $135 unallocated; 4 options evaluated.
- Judge: 2/5 (Claims the funded ad has 'the best secondary rate at 3.51%' — false: ad_23@scope_998 has 3.45% and ad_21@scope_998 has 4.92%, both lower than 3.51%.; Calls the creative 'the silent shushing-Santa video' — the media summary only says 'Completely silent (no music, sound effects, or voiceover)' with a purple card first frame; no shushing-Santa element is supported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_23@scope_999: +$135 (stopped by budget); $0 left; ad_21@scope_999: no room (budget exhausted)
- Step: excluded: ad_21@scope_998 (zero scope spend cap); ad_23@scope_998 (zero scope spend cap)

### case_539: PASS

- Decision: ad_143@scope_127; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_143@scope_127: +$120 (stopped by budget); $0 left; ad_01@scope_127: no room (budget exhausted)

### case_541: PASS

- Decision: ad_139@scope_250; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 1}
- Step: allocation: ad_139@scope_250: +$130 (stopped by budget); $0 left; ad_187@scope_250: no room (budget exhausted)

### case_542: PASS

- Decision: ad_108@scope_606; $0 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_108@scope_606: +$140 (stopped by budget); $0 left
- Step: excluded: ad_107@scope_606 (live_mode_misrouting_rate 3.0% misses the <= 2% limit)

### case_543: PASS

- Decision: ad_85@scope_1003; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_85 is 'the only eligible placement,' but ad_86@scope_1003 is also fundable/eligible; the accurate statement is that scope_1003 is the only eligible scope and ad_85 is the more efficient of the two fundable options.; The funnel-step breakdown (15.57% of first app order starts becoming paid/delivered/eligible) is supported, but the claim that 'efficiency is set at that conversion' is an interpretive assertion rather than a fact; the cost-per-outcome comparison is the direct efficiency evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_1003: +$120 (stopped by budget); $0 left; ad_86@scope_1003: no room (budget exhausted)

### case_544: PASS

- Decision: ad_117@scope_1006; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_1006: +$150 (stopped by budget); $0 left; ad_118@scope_1007: no room (budget exhausted)

### case_545: PASS

- Decision: ad_98@scope_608; $65 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_98@scope_608: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_97@scope_608 (primary result pending at the cutoff)

### case_546: WARN

- Decision: ad_29@scope_1008, ad_29@scope_1009; $38 of $145 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credit: it says 'ad_28 in Dallas–Fort Worth: planning deck credited 88; 64 of those 88 (72.73%) are settled qualifying outcomes,' but the deck credit fact belongs to ad_28, while the funded creative is ad_29 — the credit claim is attached to the wrong variant relative to the funding decision.; The rationale states 'both markets' spend caps are used up' as the reason for $38 unallocated, but the allocation steps show ad_29@scope_1008 stopped by scope room ($73 left) and ad_29@scope_1009 stopped by scope room ($38 left); the unallocated amount is $38, not explained by both caps being exhausted in the way described.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_29@scope_1008: +$72 (stopped by scope room); $73 left; ad_28@scope_1008: no room (scope room exhausted); ad_29@scope_1009: +$35 (stopped by scope room); $38 left

### case_547: PASS

- Decision: ad_124@scope_1011; $0 of $155 unallocated; 4 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_1011: +$155 (stopped by budget); $0 left; ad_123@scope_1011: no room (budget exhausted)
- Step: excluded: ad_123@scope_1010 (request rule: max spend is USD 0.0); ad_124@scope_1010 (request rule: max spend is USD 0.0)

### case_548: PASS

- Decision: ad_113@scope_609; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_113@scope_609: +$145 (stopped by budget); $0 left; ad_114@scope_609: no room (budget exhausted)

### case_550: PASS

- Decision: ad_145@scope_131; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_145@scope_131: +$125 (stopped by budget); $0 left; ad_09@scope_131: no room (budget exhausted)

### case_551: PASS

- Decision: ad_136@scope_613; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_136@scope_613: +$125 (stopped by budget); $0 left
- Step: excluded: ad_135@scope_613 (first_exercise_test_failure_rate 13.0% misses the <= 12% limit)

### case_552: WARN

- Decision: ad_63@scope_1013, ad_64@scope_1014; $35 of $140 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credit: the deck credited 210 first app opens to ad_64 in designated area A, but the plan says the Battle Royale ad (ad_63) was credited with 210; ad_63's 210 is its settled qualifying outcome count, not the deck credit.; The claim that the football-season ad's $70 of room in area A 'goes unused' is wrong: ad_64@scope_1013 has cap_room_after_allocation_usd of 70.0 and is fundable, so room exists but was not allocated.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_1013: +$70 (stopped by scope room); $70 left; ad_64@scope_1013: no room (scope room exhausted); ad_64@scope_1014: +$35 (stopped by scope room); $35 left

### case_553: PASS

- Decision: ad_139@scope_615; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_615: +$130 (stopped by budget); $0 left; ad_140@scope_615: no room (budget exhausted)

### case_554: PASS

- Decision: ad_114@scope_617; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_617: +$145 (stopped by budget); $0 left; ad_113@scope_617: no room (budget exhausted)

### case_555: PASS

- Decision: ad_64@scope_619; $70 of $140 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_64@scope_619: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_63@scope_619 (primary result pending at the cutoff)

### case_556: PASS

- Decision: ad_28@scope_1015, ad_29@scope_1016; $38 of $145 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says '$38 stays unallocated because both approved markets are at their spend caps ($72 and $35)', but the $38 is unallocated because the funded scopes' room is exhausted; ad_29@scope_1015 still has $72 of cap room (it is unfunded by choice, not by cap), so the stated reason is slightly overstated.; The rationale does not explicitly note that ad_29@scope_1015 (Dallas–Fort Worth video) remains fundable with $72 room but was passed over on cost-per-outcome grounds; this is implied but not stated.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_1015: +$72 (stopped by scope room); $73 left; ad_29@scope_1015: no room (scope room exhausted); ad_29@scope_1016: +$35 (stopped by scope room); $38 left

### case_557: PASS

- Decision: ad_51@scope_1018; $63 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the plan says '$62 of its $125 scope cap is used,' but the $62 is the in-force ad cap (ad-limit_431), not the scope cap; the scope cap is $125 and cap_room_after_allocation is $0.0.; The rationale states the $125 release 'only takes effect 2026-12-21' — supported as a future term, but the plan could clarify it is a future limit (ad-limit_430) rather than an active one.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_51@scope_1018: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_50@scope_1017 (request rule: In-force max spend is 0.0; updated operations approval for playset SKU stock before the gift-delivery promise. Availability is local and cannot be transferred.)

### case_559: PASS

- Decision: ad_51@scope_622; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_51@scope_622: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_50@scope_622 (primary result pending at the cutoff)

### case_561: PASS

- Decision: ad_67@scope_187; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_187: +$145 (stopped by budget); $0 left
- Step: excluded: ad_166@scope_187 (stock_related_cancellation_rate pending at the cutoff)

### case_562: PASS

- Decision: ad_54@scope_623; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_623: +$130 (stopped by budget); $0 left; ad_55@scope_623: no room (budget exhausted)

### case_565: PASS

- Decision: ad_184@scope_239; $0 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what to wait for regarding the first-publication verification status of the newer ad's deliveries (delivery_694/695) versus the pooled arm_02 figures; Claims arm_02 is 'delivery_694 plus delivery_695' with $5.60 and 8.77% (50 of 570), but the delivery-level reports show delivery_694 has 25 verified outcomes and delivery_695 has 85 (total 110), and the secondary counts are not shown at delivery level; the pooled arm figures are supported but the delivery attribution is not evidenced; States 'no results are pending' and 'all confirmed as of 2026-08-28' — the delivery-level verified counts (25 and 85) do not reconcile with the pooled 110 in a way the evidence supports as a clean assigned-arm readout)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 3, 'inspect_creative': 2}
- Step: allocation: ad_184@scope_239: +$120 (stopped by budget); $0 left; ad_131@scope_239: no room (budget exhausted)

### case_567: PASS

- Decision: ad_37@scope_1025; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_1025: +$155 (stopped by budget); $0 left; ad_38@scope_1026: no room (budget exhausted)

### case_568: PASS

- Decision: ad_09@scope_627; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_09 'uses the whole $125 scope cap' and is 'the only eligible placement,' but ad_11@scope_627 is also fundable (cap room $62); the budget exhaustion, not ineligibility, is why ad_11 gets nothing.; The claim that ad_11's '$62 ad cap room cannot be used' is loosely worded—the cap room exists but the budget is exhausted, which the plan does state.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_627: +$125 (stopped by budget); $0 left; ad_11@scope_627: no room (budget exhausted)

### case_569: PASS

- Decision: ad_51@scope_1444; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_51@scope_1444: +$125 (stopped by budget); $0 left; ad_50@scope_1444: no room (budget exhausted)

### case_570: PASS

- Decision: ad_12@scope_1335; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 1}
- Step: allocation: ad_12@scope_1335: +$130 (stopped by budget); $0 left
- Step: excluded: ad_13@scope_1335 (not allowed: ad-limit_635 placement rule not met)

### case_571: PASS

- Decision: ad_23@scope_628; $68 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (Creative recommendation for ad_21 attributes the conversion gap to the CTA/end-card and headline, but the comparison is only proposed (no completed A/B), so crediting those specific elements as the cause is not supported by a controlled comparison.; The claim that ad_21 'relies on spoken audio only' and that ad_23 'keeps its CTA visible from 00:00.0' is supported, but the causal inference that this drove the 60-vs-0 outcome is weakly supported given no analyzed comparison.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_23@scope_628: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_21@scope_628 (settled count of 0 qualifying outcomes at the cutoff)

### case_572: PASS

- Decision: ad_131@scope_1337; $0 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (Explicit statement of which creative elements must stay visible beyond the ad copy line (e.g., CTA 'Learn More', media/layout) — only the copy line is named; The rationale quotes 'Create a draft in the sandbox, then publish your first test campaign.' as if it appears in the copy, but that exact line is not in the provided ad_copy; the actual copy is 'New to LinkedIn Campaign Manager? Use the sandbox exercise to take your first campaign from draft to published.'; The draft-to-publish-before-benefit ordering is asserted but the provided copy does not clearly separate a 'high-level benefit' from the step, so the ordering claim is weakly supported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_131@scope_1337: +$120 (stopped by budget); $0 left
- Step: excluded: ad_132@scope_1337 (not allowed: question placement rule not met)

### case_573: PASS

- Decision: ad_113@scope_1340; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_113@scope_1340: +$145 (stopped by budget); $0 left; ad_114@scope_1340: no room (budget exhausted)

### case_574: PASS

- Decision: ad_33@scope_1027; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_33 is 'the only placement with room under its in-force cap,' but ad_34 also has in-force cap room ($75) and is fundable; the real reason ad_34 gets nothing is budget exhaustion, which the plan does state.; The rationale's claim that 'no pending audit or test result is outstanding' is not directly evidenced in the facts, though no pending status appears in the data.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_1027: +$150 (stopped by budget); $0 left; ad_34@scope_1028: no room (budget exhausted)

### case_575: WARN

- Decision: ad_34@scope_1029, ad_34@scope_1030; $40 of $150 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credit: it says the deck credited 160 orders to 'the other Mumbai version' (ad_33), but the deck_credit_fact shows ad_33 was credited 160 with 112 settled (70.0%), while ad_34@scope_1029 actually has 160 qualifying outcomes. The claim 'of the 160 orders it credited to the other Mumbai version, only 112 (70.0%) are settled' conflates the two variants and is unsupported as stated.; The rationale describes ad_34 as 'the burgundy-case woman-in-blazer creative' — the media summary supports a burgundy case with black tailored blazer, but the ad_copy for both ad_33 and ad_34 is identical, so crediting the creative element to ad_34 alone is not established by a controlled comparison.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_34@scope_1029: +$75 (stopped by scope room); $75 left; ad_33@scope_1029: no room (scope room exhausted); ad_34@scope_1030: +$35 (stopped by scope room); $40 left

### case_576: PASS

- Decision: ad_61@scope_1032; $68 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_61@scope_1032: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_58@scope_1031 (request rule: In-force max_spend_usd 0.0: Updated operations approval for workspaces that can connect both assigned test channels. Availability is local and cannot be transferred.)

### case_577: PASS

- Decision: ad_51@scope_630; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_51@scope_630: +$125 (stopped by budget); $0 left
- Step: excluded: ad_50@scope_630 (late_gift_delivery_rate 9.0% misses the <= 8% limit)

### case_578: PASS

- Decision: ad_108@scope_632; $70 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states ad_107 'could absorb 7 more events before failing (0.26% if one more lands)' — those headroom figures (7 events, 0.26%) belong to ad_108's cohort (0 of 380), not ad_107's (0 of 564, which tolerates 11 events, 0.18% if one more lands). The numbers are real but attributed to the wrong option.; The rationale calls ad-limit_124 'the only in-force spend limit on the account'; the evidence shows it is the only listed limit, but the scope cap of $140 is also in play, so 'only limit' is loosely worded.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_108@scope_632: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_107@scope_632 (settled count of 0 qualifying outcomes at the cutoff)

### case_579: PASS

- Decision: ad_210@scope_1342; $0 of $140 unallocated; 2 options evaluated.
- Judge: 3/5 (No specific timestamp cited for the go-live decision (only a date, 2026-02-20, is given; the question asked for a specific timestamp, image detail, or line of copy — image detail is provided but no timestamp); The 'clean audience-message test' is conflated with the follow-up headline A/B test; no distinct audience-message test is proposed; Claims the financial-services ad's CTA is a "Read the guide" button, but the computed creative data shows ad_210's CTA is "Download" — the "Read the guide" button is not supported by the evidence; The follow-up test is described as changing only the headline, but the creative recommendation proposes a headline that names the financial-services edition while the held-fixed list includes the 'approved cue' — this is internally inconsistent and the 'approved cue' is not defined in the evidence)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_210@scope_1342: +$140 (stopped by budget); $0 left
- Step: excluded: ad_211@scope_1342 (not allowed: ad-limit_885 placement rule not met)

### case_580: PASS

- Decision: ad_82@scope_634; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_82@scope_634: +$160 (stopped by budget); $0 left
- Step: excluded: ad_81@scope_634 (substitution_rate 11.0% misses the <= 10% limit)

### case_581: PASS

- Decision: ad_67@scope_1344; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_67@scope_1344: +$145 (stopped by budget); $0 left
- Step: excluded: ad_68@scope_1344 (not allowed: question placement rule not met)

### case_582: PASS

- Decision: ad_72@scope_1347; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale says delivery_2331 'ran on an ineligible Parbhani scope' — the comparability data shows in_case_scope true and scope_eligible 0, so 'ineligible scope' is a slightly loose characterization but broadly consistent with scope_eligible 0.; Rationale says the past report 'can inform engagement' — acceptable framing, but the extract's events (outbound_click) differ from the success event, so this is a soft claim rather than a supported benchmark statement.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1347: +$150 (stopped by budget); $0 left; ad_71@scope_1348: no room (budget exhausted)

### case_584: WARN

- Decision: ad_42@scope_1033, ad_42@scope_1034; $45 of $160 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck credit: it says 'ad_41 in California: planning deck credited 154; 88 of those 154 (57.14%) are settled qualifying outcomes,' but the deck_credit_fact shows the 154 credited outcomes belong to ad_42 in California (154 retained orders, 22.38% of 688 placed), while ad_41 has only 88 retained orders. The 57.14% figure is ad_41's 88/154 ratio, not a credit to ad_41.; The rationale claims '$45 stays unallocated because both markets are at their spend caps ($80 California, $35 Texas),' but the allocation_steps show $45 remains because scope room was exhausted, and the client's note asked to use available room where delivery-level results support it; the framing that both markets are 'at their spend caps' conflates scope room with the client's $160 budget and is misleading.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_42@scope_1033: +$80 (stopped by scope room); $80 left; ad_41@scope_1033: no room (scope room exhausted); ad_42@scope_1034: +$35 (stopped by scope room); $45 left

### case_585: PASS

- Decision: ad_118@scope_1035, ad_118@scope_1036; $40 of $150 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_118@scope_1035: +$75 (stopped by scope room); $75 left; ad_117@scope_1035: no room (scope room exhausted); ad_118@scope_1036: +$35 (stopped by scope room); $40 left

### case_586: PASS

- Decision: ad_75@scope_638; $16 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_638: booked the complete $139 block (ad-limit_728); projected 29 outcomes

### case_587: PASS

- Decision: ad_58@scope_1351; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_1351: +$135 (stopped by budget); $0 left; ad_61@scope_1351: no room (budget exhausted)

### case_588: PASS

- Decision: ad_218@scope_1353; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_218@scope_1353: +$125 (stopped by budget); $0 left
- Step: excluded: ad_219@scope_1353 (not allowed: ad-limit_933 placement rule not met)

### case_589: PASS

- Decision: ad_50@scope_1037; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says the Midwest ad's $62 approval 'cannot be used today' because it is local capacity that cannot be transferred and the budget is already spent — the local-capacity point is supported, but the plan does not explicitly note that the $62 is a separate in-force cap on ad_51@scope_1038 that simply wasn't funded because the $125 budget was fully allocated to ad_50; this is a slight conflation of reasons rather than an error.; Minor: the rationale does not explicitly state the net contribution figure ($7,505.12 / $4.56 net per dollar) for the funded option, though the question asks about net contribution; the cost-per-outcome and secondary rate are given instead.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_1037: +$125 (stopped by budget); $0 left; ad_51@scope_1038: no room (budget exhausted)

### case_590: PASS

- Decision: ad_131@scope_640; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_640: +$120 (stopped by budget); $0 left; ad_132@scope_640: no room (budget exhausted)

### case_591: PASS

- Decision: ad_124@scope_1039, ad_124@scope_1040; $43 of $155 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_1039: +$77 (stopped by scope room); $78 left; ad_123@scope_1039: no room (scope room exhausted); ad_124@scope_1040: +$35 (stopped by scope room); $43 left

### case_592: PASS

- Decision: ad_75@scope_315, ad_76@scope_316; $57 of $204 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_315: +$69 (stopped by ad cap); $135 left; ad_76@scope_316: +$78 (stopped by scope room); $57 left
- Step: excluded: ad_76@scope_315 (dealer_no_show_rate 20.69% misses the <= 18% limit)

### case_593: PASS

- Decision: ad_139@scope_1041; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_1041: +$130 (stopped by budget); $0 left; ad_140@scope_1041: no room (budget exhausted)

### case_595: PASS

- Decision: ad_71@scope_1355; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_71@scope_1355: +$150 (stopped by budget); $0 left
- Step: excluded: ad_72@scope_1356 (not allowed: question placement rule not met)

### case_596: PASS

- Decision: ad_41@scope_162; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 3, 'get_video_segments': 2}
- Step: allocation: ad_41@scope_162: +$160 (stopped by budget); $0 left; ad_156@scope_162: no room (budget exhausted)

### case_597: PASS

- Decision: ad_11@scope_642; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_642: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_09@scope_642 (primary result pending at the cutoff)

### case_598: PASS

- Decision: ad_33@scope_303, ad_34@scope_304; $65 of $207 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_33@scope_303: +$60 (stopped by ad cap); $147 left; ad_34@scope_304: +$82 (stopped by scope room); $65 left
- Step: excluded: ad_34@scope_303 (eligible_case_return_rate 12.73% misses the <= 10% limit)

### case_599: PASS

- Decision: ad_58@scope_1358; $0 of $135 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_58@scope_1358: +$135 (stopped by budget); $0 left
- Step: excluded: ad_61@scope_1358 (not allowed: question placement rule not met)

### case_600: PASS

- Decision: ad_63@scope_1445, ad_64@scope_1446; $10 of $140 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_63 (adding an on-image CTA) is not tied to the client's stated question about explaining the first session more plainly; it is a tangential creative idea rather than a comparison addressing the question, and no comparison supports attributing any effect to that element.; The new-creative-brief recommendation (ad_variant_id null) proposes a new static ad but is not framed as a controlled comparison with a held-fixed arm, so it does not itself test the client's question; the only proper comparison is the proposed area B copy test.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3, 'get_ab_test': 2}
- Step: allocation: ad_63@scope_1445: +$50 (stopped by ad cap); $90 left; ad_64@scope_1446: +$80 (stopped by ad cap); $10 left
- Step: excluded: ad_164@scope_1445 (install_eligibility_rejection_rate 9.57% misses the <= 5% limit)

### case_601: WARN

- Decision: ad_13@scope_1361; $0 of $130 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims Dunkin' delivery_2348 is a 'Seattle delivery' and 'on the same audience' — the facts only say same_audience_as_eligible_scopes is true and in_case_scope is false; it is a peer ad, not a Seattle client delivery.; The rationale says the Dunkin' benchmark is 'on the same success event and reporting window' — the reporting window matches (2026-05-20..2026-05-26) and the success event matches, but the rationale also implies it can directly set an engagement target; the peer's CTR 3.52% and interaction 4.82% are peer benchmarks, which is acceptable as a benchmark but the framing as a Seattle delivery is wrong.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 5, 'get_video_segments': 1}
- Step: allocation: ad_13@scope_1361: +$130 (stopped by budget); $0 left; ad_12@scope_1361: no room (budget exhausted)

### case_602: PASS

- Decision: ad_131@scope_1047; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_131 is 'the only placement with an eligible organization,' but the eligible-organization count is per scope (scope_1047 has 1 eligible; scope_1048 and scope_1049 have 0), and ad_132 shares the same scope_1047 — the phrasing is slightly loose though the underlying facts (scope_1047 eligible=1, others=0) support the allocation.; The rationale's statement that 'New York and the second Texas scope have no eligible organizations' is supported (eligible=0 for scope_1048 and scope_1049), but the plan does not explicitly note that ad_132 sits in the same eligible scope_1047 and was simply outcompeted on cost per outcome rather than lacking eligibility.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_1047: +$120 (stopped by budget); $0 left; ad_132@scope_1047: no room (budget exhausted)

### case_603: WARN

- Decision: ad_67@scope_1050; $0 of $145 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims the fulfilled-per-started breakdown (9.09% vs 12.0%) is 'the breakdown that matters' because the primary metric is cost per fulfilled order, but ad_68 actually has the higher fulfillment share (12.0% vs 9.09%), so this breakdown does not support choosing ad_67 and the stated reasoning is internally inconsistent/unsupported.; The rationale says ad_67 is 'the only eligible placement,' but scope_1050 is eligible and ad_68@scope_1050 is also fundable; the ineligibility applies to scope_1051 and scope_1052, not to ad_68.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_1050: +$145 (stopped by budget); $0 left; ad_68@scope_1050: no room (budget exhausted)

### case_604: PASS

- Decision: ad_71@scope_644; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_71@scope_644: +$150 (stopped by budget); $0 left; ad_72@scope_643: no room (budget exhausted)

### case_605: PASS

- Decision: ad_68@scope_1053, ad_68@scope_1054; $38 of $145 unallocated; 3 options evaluated.
- Judge: 3/5 (The rationale says the deck's credit for ad_67 is overstated because 'only 140 of its 224 credited outcomes (62.5%) are settled qualifying orders' — but the deck credited ad_67 with 224 outcomes, and the 224 figure belongs to ad_68@scope_1053. The deck_credit_fact states ad_67 was credited 224 with 140 settled (62.5%), so the '224 credited' framing conflates ad_67's credited count with ad_68's outcome count; the 62.5% share is supported but the surrounding claim is muddled/incorrect.; The rationale says '$38 stays unallocated because both markets' spend caps are fully used' — supported by allocation_steps (scope room exhausted in both), but the phrasing 'both markets' spend caps' is loose; the caps are scope-level (72 and 35), which is acceptable but imprecise.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_68@scope_1053: +$72 (stopped by scope room); $73 left; ad_67@scope_1053: no room (scope room exhausted); ad_68@scope_1054: +$35 (stopped by scope room); $38 left

### case_606: PASS

- Decision: ad_50@scope_1364; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_1364: +$125 (stopped by budget); $0 left; ad_51@scope_1364: no room (budget exhausted)

### case_607: PASS

- Decision: ad_37@scope_1367; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_1367: +$155 (stopped by budget); $0 left; ad_38@scope_1367: no room (budget exhausted)

### case_608: PASS

- Decision: ad_29@scope_1056; $0 of $145 unallocated; 4 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the funded placement is 'the only placement with spend room,' but ad_28@scope_1056 also has $145 cap room and is fundable; the funded option is the most efficient, not the only one with room.; The rationale's claim that 'the same video in the zero-cap Dallas–Fort Worth placement shows $9.18' is supported (ad_29@scope_1055 = $9.18), but the region-plus-creative framing is slightly loose since both are the same region; the distinguishing factor is the scope cap, not region.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_29@scope_1056: +$145 (stopped by budget); $0 left; ad_28@scope_1056: no room (budget exhausted)
- Step: excluded: ad_28@scope_1055 (zero scope spend cap); ad_29@scope_1055 (zero scope spend cap)

### case_609: PASS

- Decision: ad_140@scope_646; $65 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_140@scope_646: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_139@scope_646 (primary result pending at the cutoff)

### case_610: PASS

- Decision: ad_123@scope_1369; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation cites ad_variant_id ad_182 as a sibling ad, but ad_182 is not among the options or gates; it appears only in computed.creatives, so its status as a fundable/eligible sibling is not established by the evidence.; The rationale states the Massachusetts placement is 'not eligible today' — supported by scope_1370 eligible=0 — but does not note that ad_124 was excluded specifically for failing the placement rule (headphones, not open-ear earbuds), which is the more direct reason it cannot be funded.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 6}
- Step: allocation: ad_123@scope_1369: +$155 (stopped by budget); $0 left
- Step: excluded: ad_124@scope_1369 (not allowed: question placement rule not met)

### case_611: PASS

- Decision: ad_135@scope_1058; $0 of $125 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale attributes the passing-change review behavior to ad_135's copy ('tells developers to check the assigned change passes the exercise tests before submitting their first review'), but that copy actually belongs to ad_136; ad_135's copy is about running prompts across models and reviewing demos, not diffs. This is a creative-detail misattribution.; The rationale says the 'zero-cap Northeast scope and the ineligible West Coast scope cannot be funded' — accurate — but it also implies the $125 scope cap is 'now used up' as if it were a hard constraint; the cap room after allocation is $0.0, which is consistent, so this is fine, though the phrasing 'further spend would need a new scope or a raised cap' is a reasonable inference.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_1058: +$125 (stopped by budget); $0 left; ad_136@scope_1058: no room (budget exhausted)
- Step: excluded: ad_135@scope_1059 (zero scope spend cap); ad_136@scope_1059 (zero scope spend cap)

### case_612: PASS

- Decision: ad_197@scope_1371; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The follow-up test's held-fixed list omits the CTA as a fixed element (the CTA is the single proposed change, so this is arguably correct, but the question's 'keep ... CTA fixed wherever they are not the single proposed change' is only implicitly handled); The qualifying-outcome rule (four lines active + transfers within seven days of click) is stated in the question but not explicitly restated as the applied definition in the rationale; The third creative recommendation is labeled as a follow-up test change but is attached to video-segment_538 and framed around the price shot; the proposed change (CTA text only) is consistent, but the 'reason' ties the CTA isolation to the price shot's CTA clicks, which is a weak/indirect support rather than a clean single-element comparison; The comparisons entry notes a 'presentation difference' flagged by the handoff, which is not clearly evidenced in the provided records; this is a mild unsupported qualifier)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_197@scope_1371: +$145 (stopped by budget); $0 left
- Step: excluded: ad_196@scope_1371 (not allowed: ad-limit_801 placement rule not met)

### case_613: PASS

- Decision: ad_180@scope_225; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_180@scope_225: +$145 (stopped by budget); $0 left; ad_113@scope_225: no room (budget exhausted)

### case_614: PASS

- Decision: ad_21@scope_1373; $19 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for 00:03.3–00:04.8 attributes the peak CTA (1.47 per 100 starts) to the booth reveal/purple board, but the segment data alone does not isolate that element; the sign-off gate reference is 00:01–00:05, so the causal attribution to this specific window is somewhat overstated.; The claim that trimming the closing shutter brings the cut 'well under six seconds' is a reasonable inference but not directly evidenced by the segment data (the played window is 00:00–00:06.1).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2}
- Step: allocation: ad_21@scope_1373: +$116 (stopped by ad cap); $19 left
- Step: excluded: ad_23@scope_1373 (not allowed: ad-limit_683 placement rule not met)

### case_617: PASS

- Decision: ad_92@scope_1066; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor wording error: the rationale defines a retained order as kept through the 'exercise return window' instead of the 'return window' — a typo not supported by the facts.; The rationale states the New York ad 'lost on the primary metric' and discusses its return rate, but comparisons were not requested (computed.wants.comparisons=false); this is extra context rather than a required item, and the numbers cited (7.64%, 2.36 points, 14 events, $5.95) are all supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_1066: +$125 (stopped by budget); $0 left; ad_93@scope_1067: no room (budget exhausted)

### case_618: PASS

- Decision: ad_41@scope_1447, ad_42@scope_1448; $0 of $160 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3, 'get_video_segments': 3}
- Step: allocation: ad_41@scope_1447: +$95 (stopped by ad cap); $65 left; ad_42@scope_1448: +$65 (stopped by budget); $0 left
- Step: excluded: ad_45@scope_1447 (eligible_fold8_return_rate 15.0% misses the <= 10% limit)

### case_619: PASS

- Decision: ad_82@scope_647; $80 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_82@scope_647: +$80 (stopped by ad cap); $80 left
- Step: excluded: ad_81@scope_647 (primary result pending at the cutoff)

### case_620: WARN

- Decision: ad_64@scope_1068, ad_64@scope_1069; $35 of $140 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck's credit for the Battle Royale version (ad_63) is overstated, saying 'only 72 of its 120 credited outcomes (60.0%) are settled qualifying first app opens.' This misattributes ad_64's numbers to ad_63: the deck_credit_fact shows ad_63 was credited 120 with 72 settled (60.0%), but the rationale frames it as if ad_63 had 120 credited outcomes while the plan elsewhere treats ad_64 as the winner. The 120/72 figures belong to ad_63, not ad_64, and the statement conflates the two variants.; The rationale says 'no other quoted ad has room' to justify leaving $35 unallocated, but ad_63@scope_1068 has cap_room_after_allocation_usd of 70.0 and is fundable; the actual reason ad_63 gets nothing is that scope_1068's $70 room is consumed by ad_64, not that no ad has room. The wording is imprecise/unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_64@scope_1068: +$70 (stopped by scope room); $70 left; ad_63@scope_1068: no room (scope room exhausted); ad_64@scope_1069: +$35 (stopped by scope room); $35 left

### case_621: PASS

- Decision: ad_85@scope_648; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_648: +$120 (stopped by budget); $0 left; ad_86@scope_648: no room (budget exhausted)

### case_622: PASS

- Decision: ad_97@scope_1070; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_97@scope_1070: +$130 (stopped by budget); $0 left; ad_98@scope_1071: no room (budget exhausted)

### case_624: PASS

- Decision: ad_117@scope_1074; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_1074: +$150 (stopped by budget); $0 left; ad_118@scope_1074: no room (budget exhausted)

### case_625: PASS

- Decision: ad_76@scope_1375; $27 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_76@scope_1375: +$128 (stopped by ad cap); $27 left
- Step: excluded: ad_75@scope_1375 (not allowed: ad-limit_695 placement rule not met)

### case_626: PASS

- Decision: ad_81@scope_649; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_649: booked the complete $160 block (ad-limit_758); projected 26 outcomes

### case_627: PASS

- Decision: ad_203@scope_1377; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 5, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_203@scope_1377: +$130 (stopped by budget); $0 left
- Step: excluded: ad_202@scope_1377 (not allowed: ad-limit_837 placement rule not met)

### case_628: PASS

- Decision: ad_81@scope_1449, ad_82@scope_1450; $10 of $160 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 5, 'get_video_segments': 3, 'get_delivery': 3}
- Step: allocation: ad_81@scope_1449: +$60 (stopped by ad cap); $100 left; ad_82@scope_1450: +$90 (stopped by ad cap); $10 left
- Step: excluded: ad_84@scope_1449 (substitution_rate 14.95% misses the <= 10% limit)

### case_629: PASS

- Decision: ad_76@scope_1078; $78 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_76@scope_1078: +$77 (stopped by ad cap); $78 left
- Step: excluded: ad_75@scope_1077 (request rule: Availability is local and cannot be transferred, so the Greater London approval cannot be spent in another market)

### case_631: PASS

- Decision: ad_97@scope_1451, ad_98@scope_1452; $0 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (The ad_98 creative recommendation proposes pairing the existing image with a first-order cue in the headline, but the comparison's held-fixed list and the stated test isolate cue position only on ad_97; the ad_98 recommendation is a vague extension not clearly tied to the client's single comparison question.; The third creative recommendation (new brief) is a new variant rather than a comparison of the cue position alone, which slightly muddies the 'isolate the cue position' rationale it cites.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3}
- Step: allocation: ad_97@scope_1451: +$80 (stopped by ad cap); $50 left; ad_98@scope_1452: +$50 (stopped by budget); $0 left
- Step: excluded: ad_99@scope_1451 (seven_day_uninstall_rate 15.0% misses the <= 10% limit)

### case_632: PASS

- Decision: ad_168@scope_194; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2}
- Step: allocation: ad_168@scope_194: +$155 (stopped by budget); $0 left; ad_75@scope_194: no room (budget exhausted)

### case_634: PASS

- Decision: ad_37@scope_653; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_37 is 'the only line with room under the in-force ceiling,' but the ceiling (ad-limit_129, cap $77.0) applies to ad_38, not ad_37; ad_37 has no stated cap. The allocation outcome is still correct (ad_38 gets nothing because budget is exhausted), but the stated reason conflates the cap with the budget.; The rationale does not explicitly restate the qualifying-outcome definition (first completed trade-in estimate for a supported device and condition), though it uses the correct event name; this is a small gap rather than an error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_653: +$155 (stopped by budget); $0 left; ad_38@scope_653: no room (budget exhausted)

### case_635: PASS

- Decision: ad_139@scope_654; $0 of $130 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_654: +$130 (stopped by budget); $0 left; ad_140@scope_654: no room (budget exhausted)

### case_638: PASS

- Decision: ad_188@scope_1453; $0 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 10, 'get_ab_test': 2, 'get_delivery': 3, 'get_video_segments': 1}
- Step: allocation: ad_188@scope_1453: +$150 (stopped by budget); $0 left; ad_71@scope_1453: no room (budget exhausted)

### case_639: PASS

- Decision: nothing funded; $150 of $150 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1}
- Step: allocation: none
- Step: excluded: ad_71@scope_1455 (not allowed: question placement rule not met); ad_188@scope_1455 (not allowed: question placement rule not met)

### case_640: PASS

- Decision: ad_189@scope_1458; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 4}
- Step: allocation: ad_189@scope_1458: +$120 (stopped by budget); $0 left; ad_85@scope_1458: no room (budget exhausted)

### case_641: PASS

- Decision: ad_190@scope_1460; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_190@scope_1460: +$120 (stopped by budget); $0 left; ad_85@scope_1460: no room (budget exhausted)

### case_642: PASS

- Decision: ad_191@scope_1462; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the Spanish audit is 'still pending (secondary-report_2494, settling 2026-10-26, before the 2026-10-27 deadline)', but the question states the audit handoff already records 0 misroutes among 98 adjudicated checkouts; the pending report is a future secondary report, and the worst-case bound is sourced from the question, not from that pending report. The framing conflates the two.; The comparison finding attributes the cost-per-outcome improvement to the Spanish copy, but the two arms also differ in outcomes (14 vs 28) and the Spanish arm's secondary audit is unresolved; the copy-language attribution is stated more strongly than the evidence supports, though the varied element (copy language) is correctly identified.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 1}
- Step: D4 ('ad_191', 'scope_1462'): pending secondary funded on the client's stated bound (recomputed)
- Step: allocation: ad_191@scope_1462: +$140 (stopped by budget); $0 left; ad_107@scope_1462: no room (budget exhausted)

### case_643: PASS

- Decision: ad_107@scope_1464; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale attributes the 0.99% (1 of 101) misrouting rate to the English control ad_107, but the question states both arms used the same video and the audit in question is for the Spanish delivery; the 1-of-101 figure is the funded option's confirmed secondary, which is fine, but calling it the English control's rate is a slight mislabeling.; The comparison finding claims the outcome difference is attributable to the Spanish copy because only copy language changed, yet the Spanish arm's routing audit is pending and its secondary bound fails; attributing the outcome difference to copy alone is weakly supported given the pending audit and the fact that the Spanish arm is not fundable.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_107@scope_1464: +$140 (stopped by budget); $0 left
- Step: excluded: ad_191@scope_1464 (live_mode_misrouting_rate pending: the worst-case rate 3% misses the <= 2% limit)

