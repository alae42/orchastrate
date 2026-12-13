# Evaluation report

Run evaluated: `20261213T011526Z-scored` (llm mode, 500 scored cases). Every verdict below is computed from the case trace (`traces/<case_id>.json`) and the raw dataset.

## How the evaluator works

- **Evidence**: the campaign brief and case scopes were retrieved and performance was queried (tool-call log); every cited id exists and was published by `as_of`; no tool returned a report published after the cutoff; every metric row's outcome and secondary report is cited.
- **Reasoning**: each decision-metric row is recomputed independently from the raw reports (latest snapshot visible at `as_of`, pooled per ad and scope) and compared field by field; numbers in comparison findings and in the rationale must trace to the evidence pack; analyzed comparisons must use recorded, visible arms; test cost and feasibility are recomputed; creative timestamps must match the cited video segment.
- **Decision**: only eligible scopes and campaign ads are funded, in whole dollars, within ad, scope and shared caps and the budget; every funded option has settled outcomes and a settled secondary rate inside the limit; the greedy order is consistent with the objective; block and reservation requests book complete signed amounts within the stated maximum.
- **Judge**: an LLM reads the question, the computed facts and the written plan and scores 1-5 whether the text answers every part of the question and stays supported by the facts.
- **Verdict**: FAIL if any hard check fails (E1-E3, R1, R2 visibility, R4, D1-D5); WARN for soft issues (uncited report, untraced number, room left unexplained, fallback text, unverifiable creative gate, judge score <= 2); PASS otherwise.

## Summary

| Verdict | Cases |
|---|---|
| PASS | 470 |
| WARN | 30 |
| FAIL | 0 |

LLM judge: mean score 4.39 over 500 cases (2: 29, 3: 41, 4: 134, 5: 296).

Findings by check:

| Check | Count |
|---|---|
| J | 29 |
| gate | 1 |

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

## Verdict per case

### case_36: PASS

- Decision: ad_09@scope_1379; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_1379: +$125 (stopped by budget); $0 left; ad_11@scope_1379: no room (budget exhausted)

### case_37: PASS

- Decision: ad_98@scope_655, ad_98@scope_656; $30 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says both markets' spend caps are 'used up' and there is 'no remaining room under their caps' — this is true after allocation (cap_room_after_allocation_usd is 0.0 for both), but the phrasing could be clearer that the room was consumed by the allocation rather than pre-existing.; Minor: the rationale does not explicitly restate the success-event definition (first paid app order after an ad-attributed new install, once fulfilled), though it uses the correct cost-per-outcome figures consistent with that definition.)
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 3/5 (No explicit statement of what should happen to the test beyond the proposed comparison (e.g., whether to pause/keep the current ad_46 cohort running while the test is proposed); Creative recommendations credit specific elements (CTA, image, copy) to ad_47's performance, but no comparison changed those elements alone — the ad_46 vs ad_47 difference is confounded across multiple elements, so per the rules these elements cannot be credited individually; The rationale says 'the West Coast scope is ineligible' — supported (scope_339 eligible=0), fine, but the creative reasons attribute ad_47's 60 downloads to its CTA/image/copy without an isolated comparison)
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
- Judge: 4/5 (The follow-up A/B test is not framed as a single isolated creative edit with the approved cue, audience, placement, offer, destination, and CTA explicitly held fixed; the second recommendation proposes moving the CTA cue earlier, which conflicts with keeping the approved cue fixed.; The second creative recommendation proposes moving the "Shop now" CTA cue earlier, but the question requires keeping the approved cue fixed; this is not a valid single-edit test under the stated constraint.; The comparison finding correctly notes the arms differ in whole footage, but the proposed follow-up test does not clearly isolate one creative element while holding the approved cue fixed.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_200@scope_1094: +$150 (stopped by budget); $0 left
- Step: excluded: ad_201@scope_1094 (not allowed: ad-limit_820 placement rule not met)

### case_72: PASS

- Decision: ad_85@scope_1097; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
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

### case_75: WARN

- Decision: ad_54@scope_1102; $0 of $130 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims the current ad_54 artwork shows model-level cards ("Claude Opus 4.6," "Highest spend") that fail the ownership visual check, but the gate for ad_54 is compliant: its on-image subheadline states the required team/project/key ownership breakdown and the CTA is "Learn More." This contradicts the facts and wrongly implies a refresh must add the breakdown.; The rationale says ad_54 is the only unit that passes the signed placement note because of its CTA, but ad_55 is excluded for failing the placement rule (ad-limit_641) including the ownership-breakdown artwork requirement, not solely the CTA; the framing is imprecise though the exclusion itself is correct.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The creative recommendation for ad_33 proposes adding a CTA label, but no comparison isolated a CTA change (CTA label was held fixed and absent in both arms), so crediting/attributing a CTA benefit is not supported by a controlled comparison.; The ad_33 media_summary in computed is truncated and does not explicitly confirm 'seven angled smartphones' or the 'Stack Leatherette / A Finer Way To Stack' text, so that creative detail is only weakly supported.)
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
- Judge: 4/5 (The creative recommendation for ad_58 attributes ad_61's better performance to the copy/CTA change, but the comparison between ad_58 and ad_61 is not a controlled single-element test (different ads, different spend, different cohorts), so crediting the copy element alone is weakly supported.; The proposed comparison lists 'spend per arm' as held fixed, but no priced test option exists in the pack, so this constraint is asserted rather than evidenced.)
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

### case_150: PASS

- Decision: ad_50@scope_723, ad_51@scope_724; $28 of $125 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says 'both approved markets are at their spend caps' as the reason for leaving $28 unallocated, but the Northeast still has $62 of scope room for ad_51 (cap_room_after_allocation_usd 62.0); the actual binding constraint is that ad_51@scope_723 was not funded, so the statement overstates the cap situation.; The rationale's claim that 'the Northeast has no room left after the Cozy Cottage booking' is only true for ad_50; ad_51@scope_723 retains $62 of room, so the framing is slightly misleading though the allocation itself is consistent with the computed allocation steps.)
- Reasons: all evidence, reasoning and decision checks passed.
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

### case_156: PASS

- Decision: ad_09@scope_725, ad_11@scope_726; $28 of $125 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says 'no approved placement has cap room left' for the $28, but ad_11@scope_725 still shows cap_room_after_allocation_usd of 62.0; the actual reason it can't be funded is that scope_725's $62 scope room is exhausted by ad_09, not that no placement has room — wording is slightly imprecise though the allocation outcome is correct.; Minor: the rationale calls the deck's credit to the AirPods ad unsupported and cites 121 vs 187, which is supported, but it does not explicitly note that 187 is ad_09's own settled count (the deck appears to have swapped creatives) — a small gap in clarity, not an error.)
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 4/5 (Minor: the rationale says the incumbent has 'only 3 events of cushion' and that 3 more returns would push it to 9.53% — this matches computed (additional_events_before_fail 3, rate_if_one_more_event_pct 9.53), but the phrasing '3 more returns' vs '3 more events' is slightly loose; still supported.; Minor: creative recommendation for ad_92 references 'product image and headline' and a 'studio product shot' — the media summary supports a plain white background product shot, but 'headline' is not clearly evidenced as a distinct element; weakly supported.)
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
- Judge: 4/5 (The rationale describes ad_01 as 'the drill-and-toddler image' and ad_05 as 'the other New York ad'; the creative media summaries do not mention a toddler, so that descriptor is not supported by the evidence.; The rationale states the dashboard's 27 is 'a rolling 14-day figure including repeat household submissions and pending checks' — the evidence only shows a confirmed_eligible_kit_request count of 27 in event_counts; the 14-day/repeat/pending explanation is not supported by the provided facts.)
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
- Judge: 4/5 (No explicit statement of the projected/expected outcome counts for the test arms (only cost and per-arm affordability are given); Creative recommendation for ad_54 image cites specific dashboard figures ('$884K spent this week', 'Claude Opus 4.6 / $598,400', '984M / Total tokens consumed') that are not present in the provided media_summary, so those quoted details are unsupported; The comparison's held-fixed 'Media (same AI cost-ownership image)' and the ad_54 image recommendation assert the image shows per-team/per-project cost ownership, which the media_summary does not confirm)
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

### case_201: PASS

- Decision: ad_41@scope_760, ad_42@scope_761; $45 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says the remaining $45 stays unallocated because both approved markets are at their spend caps, but the allocation steps show ad_42@scope_760 had $80 of cap room and was skipped because the California scope room was exhausted by ad_41, not because California was at its cap; the stated reason is imprecise.; The rationale's claim that the deck's credit to one creative is unsupported is a reasonable inference from the planning_deck_credited_outcomes (224) versus ad_42's own retained orders (128), but the deck itself is not in evidence, so the framing is slightly stronger than the facts strictly show.)
- Reasons: all evidence, reasoning and decision checks passed.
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

### case_210: PASS

- Decision: ad_136@scope_427; $63 of $125 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit answer to whether the next creative should be revised after the disappointing launch (the creative recommendations are given but the 'should we revise' question is not directly addressed); No explicit statement of what should happen to the test (continue/stop) beyond the follow-up test condition; Creative recommendations are provided for ad_135 and ad_136, but the account note conditions a follow-up creative test for ad_135 on a settled zero count; the plan correctly says no test is proposed, yet still lists a creative recommendation for ad_135, which is inconsistent with that condition; The rationale does not clearly state the test's disposition (e.g., continue ad_136, hold ad_135) as a direct answer to 'what should happen to the test')
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 4/5 (The rationale says the Massachusetts video 'takes the full $35 scope cap' — supported — but the claim that 'both approved markets are at their spend caps' is imprecise: New York's room was exhausted by ad_123's $77, yet ad_124@scope_772 still shows $77 cap room; the $43 unallocated is better explained by the allocation steps (scope room exhausted for the funded variants), not by both markets being at cap.; The rationale does not explicitly address the deck's credit: computed shows ad_124@scope_772 has planning_deck_credited_outcomes of 176 versus 110 retained eligible outcomes (62.5%), which is the creative the deck credited; the plan funds ad_123 instead but never reconciles that discrepancy, leaving the 'latest performance deck credits one creative' part of the question only implicitly answered.)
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
- Judge: 3/5 (The follow-up A/B test is not framed as a single proposed change on the rollout-ready creative (ad_195); the Quick Share isolation is proposed on the non-renewable edit's window (00:09.1–00:10.8), which is not part of the rollout-ready served window (00:00–00:05.2); The Quick Share demo shot at 00:09.1–00:10.8 belongs to the non-renewable edit's played window (00:07.8–00:12), not the rollout-ready ad_195 window (00:00–00:05.2); proposing to isolate it on ad_195 is inconsistent with the rollout-ready creative; The creative recommendation cites segment CTA rates from delivery_2084 (the excluded edit) as the basis for a test on ad_195, mixing evidence across edits)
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
- Judge: 3/5 (No explicit statement of what counts as a qualifying publication is fully tied to the success event definition beyond a brief gloss (partially addressed); The follow-up A/B test is described but the single proposed change is muddled: one recommendation says 'keep the played window as fixed baseline' (not a test change) while another proposes swapping the headline to a 'published-URL proof line' that is not an approved line of copy; Creative recommendation cites headline "One schedule the whole team can see" and a 'published-URL proof line' as on-screen copy, but no such copy appears in the provided creatives/media summaries; the only ad_copy given is 'Build the assigned starter workflow, check that it works, and verify the URL after you publish.'; Third creative recommendation invents a new brief with specific end-card text 'Build what you need with' / 'Lovable' at 00:12.0–00:15.0 and 'Thursday–Sunday shifts, approved leave' details not present in the evidence)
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
- Judge: 3/5 (No follow-up A/B test is proposed on the rollout-ready creative (the creative_recommendations are all 'keep as-is' items, not a single-change test with cue/audience/placement/offer/destination/CTA held fixed); The pickup-time selector recommendation cites reference '00:04.0–00:07.0' and quotes 'Pickup time', '3–6 mins', 'or schedule', '11:10-11:15', '11:15-11:20', but the played window for ad_192 is 00:00–00:03.9 and no such shot or copy appears in the provided evidence — unsupported creative detail; The opening-frame recommendation quotes overlays 'STARBUCKS® REWARDS', '[FUNKY MUSIC]', 'Coffee break?' and a 'green iced Starbucks drink' that are not in the provided media_summary/segment evidence — unsupported)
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

### case_256: WARN

- Decision: ad_86@scope_800, ad_86@scope_801; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's 252 credited outcomes to the clothing version (ad_85); the computed event_counts show planning_deck_credited_outcomes: 252 belongs to ad_86@scope_800, and ad_85's qualifying count is 180 with no deck-credited figure. The claim 'only 180 of those were first paid, delivered, eligible orders' is therefore wrong.; The rationale calls ad_86 the 'home-goods version' and ad_85 the 'clothing version', but the scope audience is 'New app shoppers who saved an eligible clothing item' for both scopes, and the creative copy/media summaries do not establish a clothing vs home-goods split for ad_85; ad_86's copy mentions home, but labeling ad_85 'clothing version' is unsupported.)
- Reasons: J judge score 2/5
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
- Judge: 3/5 (Comparisons were requested (wants.comparisons=true) but the comparisons list is empty; the deck-credit vs qualifying-count discrepancy is described in prose but no structured comparison finding is provided; Rationale states 'every approved market is at its spend cap' as the reason for $35 unallocated, but the allocation steps show room was exhausted by scope room (ad_108@scope_802 stopped by scope room, ad_108@scope_803 stopped by scope room); the framing is loosely supported but conflates scope room with cap; The rationale's claim that ad_107 'gets nothing because Eastern room is already used' is supported by allocation_steps, but the plan does not present the requested comparison finding (ad_108 vs ad_107 cost per outcome) as a structured comparison despite comparisons being requested)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_108@scope_802: +$70 (stopped by scope room); $70 left; ad_107@scope_802: no room (scope room exhausted); ad_108@scope_803: +$35 (stopped by scope room); $35 left

### case_260: PASS

- Decision: ad_47@scope_457; $60 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_46 proposes changing its CTA from "Learn more" to "Download" and cites ad_47's confirmed $5.29 cost per outcome as the reason, but ad_47 differs from ad_46 in many elements (copy, media, audience history), so the CTA alone is not isolated as the cause; this is a weakly supported attribution rather than a clean single-element comparison.; The proposed comparison lists "spend per arm" as held fixed but no per-arm spend figure is given in the evidence, so that detail is asserted rather than supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_47@scope_457: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_457 (primary result pending at the cutoff)

### case_261: PASS

- Decision: ad_05@scope_804, ad_05@scope_805; $25 of $120 unallocated; 3 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 4/5 (Rationale says 'both approved markets are at their caps' as the reason the remaining $40 stays unallocated; the allocation steps show the $40 remains because scope room is exhausted (Mumbai $75 cap used, Delhi NCR $35 scope room used), which is consistent, but the phrasing 'both approved markets are at their caps' is slightly loose since Delhi NCR's cap is a scope room of $35 rather than a market-wide cap.; The rationale's statement that 'the deck's credit to one creative cannot be verified because no comparison rows are in the pack' is reasonable, but the client's question explicitly asks which version to fund based on the deck's credit; the plan does not directly address that the deck credited ad_34 (planning_deck_credited_outcomes 180) versus ad_33, leaving the 'which version' framing only implicitly answered via cost-per-outcome.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_808: +$75 (stopped by scope room); $75 left; ad_34@scope_808: no room (scope room exhausted); ad_34@scope_809: +$35 (stopped by scope room); $40 left

### case_266: WARN

- Decision: ad_54@scope_810, ad_55@scope_811; $30 of $130 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credit: it says the 52 outcomes belong to the Northeast ad_55 record, but the 52 attended qualified demos are ad_54@scope_810's own qualifying_outcomes; ad_55@scope_810 has 28 qualifying outcomes (with planning_deck_credited_outcomes 52, which is a separate field, not the attended count).; It claims ad_55 has 'no room left in the Northeast after ad_54 fills the $65 scope cap,' but the limit ad-limit_241 gives ad_55 its own $65 cap on scope_810, and computed shows ad_55@scope_810 cap_room_after_allocation_usd 65.0 and fundable true — so the stated reason for not funding it there is unsupported.)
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
- Judge: 3/5 (No explicit follow-up A/B test proposed on the rollout-ready creative (the creative_recommendations only cover today's booking and a new brief, not a defined test with arms/hypothesis); The 'single proposed change' framing is not cleanly honored: multiple creative changes are proposed (hold dialog longer, move CTA earlier, new brief) rather than one isolated change with everything else held fixed; The pacing recommendation cites '44 clicks' for segment 00:03.8–00:05.2, but the evidence only gives 0.84 CTA per 100 starts and 78.48% retention; the 44-click figure is not in the provided data; The new-creative-brief recommendation cites ad-limit_827 (a superseded spec) as its source and asserts the superseded spec required the Highlights draft, which conflicts with the in-force handoff; using a superseded limit as justification is weakly supported)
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
- Judge: 4/5 (The rationale states the historical outcomes-per-dollar and settled secondary rate are 'not visible as separate numeric values in the pack,' but the pack does provide outcomes_per_100_usd (29.07 and 22.84) and secondary rate/counts; this is a vague/incorrect framing though the projections themselves match the computed block_forecast.; The rationale does not explicitly state the unallocated-budget fallback condition (leave budget unallocated if neither offers positive net value), though it notes the budget is fully allocated; minor gap in addressing that part.)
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

### case_330: WARN

- Decision: ad_21@scope_848, ad_23@scope_849; $33 of $135 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale says both approved markets are at their caps and that the West Midlands has $0 left after booking, but the West Midlands scope cap is $35 and the allocation is $35, leaving $33 unallocated — the plan's own allocation steps show $33 left, so the claim that both markets are at their caps is wrong; the $33 is unallocated because scope_849's cap is $35, not because both markets are exhausted.; The rationale says the London video is the stronger buy at $6.47 versus $19.24 for the West Midlands version, but it omits the relevant comparison that ad_23 in London costs $11.32 per claim — the plan does mention this later, but the headline comparison is incomplete.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The creative recommendation for ad_71 proposes moving the parlour name (Panchvati, Nashik) to the first line, but the cited reference for ad_71 is a street address ("PLOT NO.-29..." / "WALUJ MAHANAGAR...") that does not contain the parlour name; the ad_copy mentions Panchvati but the on-image text order claim is only weakly tied to the evidence.; The rationale states the shared cap is $135 effective 2026-05-18, which matches the question and computed constraints, but the plan does not explicitly reconcile the $158 cap from 2026-05-12 as superseded in the same sentence as the $135 figure — it does mention it later, so this is minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1413: +$85 (stopped by ad cap); $65 left; ad_71@scope_1414: +$50 (stopped by shared cap ad_71+ad_72); $15 left

### case_334: WARN

- Decision: ad_23@scope_850, ad_23@scope_851; $33 of $135 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck credited 182 claims on ad_21 and that only 104 are confirmed; the facts show the opposite: ad_21 has 104 confirmed claims and a planning_deck_credited_outcomes of 182, while ad_23@scope_850 has 182 confirmed claims. The statement 'The deck's credit for 182 claims on ad_21' is unsupported/incorrect.; The rationale says ad_21 'gets nothing because London's $67 placement room is already used up' — the allocation steps confirm no room remains after ad_23@scope_850 takes $67, so this is supported; however the framing that ad_21 loses purely on cost is muddled by the incorrect deck-credit claim.)
- Reasons: J judge score 2/5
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

### case_353: WARN

- Decision: ad_107@scope_867, ad_108@scope_868; $35 of $140 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims 'no in-force ad limit exists for ad_108 in the East' as the reason the remaining $35 stays unallocated, but the limits list shows ad-limit_291 is in force for ad_108@scope_867 with a $70 cap; the actual reason is that scope_867 room is exhausted (allocation_steps: 'ad_108@scope_867: no room (scope room exhausted)').; The rationale says 'both approved markets are at their spend caps ($70 East, $35 Pacific)' — the $35 is the Pacific scope cap, but the East cap is $70 and the plan's own allocation_steps attribute the stop to scope room, not an ad cap; the wording conflates scope caps with ad caps and is inconsistent with the stated 'no in-force ad limit' claim.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The creative_recommendations list includes a second item (pickup-time scheduling shot) sourced from ad_13 itself, not from the peer creative; the question asked for one idea from the peer creative, so this extra self-referential recommendation is beyond scope though not factually wrong.; The rationale's claim that the text ad 'still has $130 of cap room' is supported by computed cap_room_after_allocation_usd 130.0, but framing it as available 'if you want to add spend later' slightly overstates since the budget is exhausted and scope cap is 130.)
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

### case_396: WARN

- Decision: ad_46@scope_898, ad_47@scope_899; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale mislabels ad_46 as 'the DGX guide copy' and ad_47 as 'the download-CTA ad' in a way that conflates creatives: ad_46's CTA is 'Learn more' and ad_47's CTA is 'Download', but the rationale then says 'The Northeast download-CTA ad (ad_47) was not funded there because that market's $60 of room was already used by the cheaper ad' — this is consistent with the data, but the earlier phrase 'the Northeast ad that leads with the DGX guide copy (ad_46)' is vague since both ads reference the DGX guide; the distinguishing element is the CTA, not the guide copy.; The rationale claims 'The West Coast has no room left after its $35 cap' — supported (scope_cap 35, cap_room_after_allocation 0).)
- Reasons: J judge score 2/5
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
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_212@scope_1281: +$120 (stopped by budget); $0 left
- Step: excluded: ad_213@scope_1281 (not allowed: ad-limit_897 placement rule not met)

### case_411: PASS

- Decision: ad_171@scope_202; $0 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (Where the creative edit could be repeated beyond Hyderabad (e.g., other eligible scopes) is not addressed; Pune is ineligible, so no repeat location is identified.; Claims the improvement 'can be credited to that single creative edit' — the comparison varied the added opening line, but the analyst's own held_fixed list and the data do not establish that the opening line alone drove the outcome; the credit claim is stronger than the evidence supports.; States the control ad_85 'has no room left because the budget is exhausted, though it still has $120 of cap room' — conflates budget exhaustion with cap room in a confusing/contradictory way; the allocation step says no room due to budget exhausted, but cap_room_after_allocation is $120.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_171@scope_202: +$120 (stopped by budget); $0 left; ad_85@scope_202: no room (budget exhausted)

### case_412: WARN

- Decision: ad_146@scope_135; $0 of $130 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims the new opening can be credited because 'the only change was the added first sentence, with offer, CTA, media, body copy, market and dates held fixed.' The comparison's varied element is the caption sentence, but the creative copy shows ad_146's body copy is identical to ad_13's original sentence, so the added sentence is the only copy difference — however the comparison's held_fixed list does not include 'body copy' as unchanged in the way claimed; more importantly the analyst asserts a single-element change supports crediting, which the comparison does support, but the rationale also states the two delivery blocks are 'both in Seattle and both settled' with specific spend figures ($528.08 and $352.08) that do not appear in computed or referenced_deliveries — delivery_536 and delivery_537 report only outcome counts (48 and 144), not per-block spend; the $528.08/$352.08 split is invented.; The rationale says the incumbent 'sits at 8.73% (88 of 1008), 1.27 points under' — supported. But it says the new opening has 'room for 8 more events before it fails' — supported by computed (additional_events_before_fail 8).)
- Reasons: J judge score 2/5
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
- Judge: 2/5 (The rationale mislabels the comparison: it says '$3.56 in New York versus $4.98 for the same ad in New York' — $4.98 is ad_05 in New York, not the same ad as ad_01; the comparison is stated incorrectly.; The rationale claims 'New York has $60 of approved room and Chicago $35, and both are now fully used; the remaining $25 stays unallocated because no approved market has any spend room left.' This is wrong: ad_05@scope_906 (New York) still has $60 of cap room after allocation (cap_room_after_allocation_usd 60.0), so an approved market does have room. The claim that no approved market has spend room is unsupported.)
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
- Judge: 4/5 (Minor: the rationale says the deck's credit to one creative is 'not supported' and attributes the 224 figure to the London version it credits; the 224 planning-deck credited outcomes actually belong to ad_68@scope_913 (the other London version), not ad_67. The comparison of 224 credited vs 140 fulfilled is correctly tied to ad_68, but the wording 'the London version it credits' is ambiguous and could mislead.; Minor: 'no ad-level limit row for the West Midlands ad' is accurate (only ad_67 and ad_68 at scope_913 have limit rows), but the plan does not explicitly note that ad_68@scope_913 was left unfunded because scope_913 room was exhausted by ad_67 — this is implied by 'both approved markets are at their caps' but not stated for the unfunded option.)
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
- Judge: 3/5 (A clean follow-up A/B test on the rollout-ready creative (ad_220) changing exactly one element while holding cue, audience, placement, offer, destination, and CTA fixed — the plan only says 'test any rewrite separately' and proposes no concrete single-variable test; Creative recommendation #2 cites the end card with 'the grocery bag' and the 'Spend less. Smile more.' tagline and Shop Now CTA, but the provided media_summary/creative data does not confirm a grocery bag image or that exact tagline; this creative detail is unsupported; The 'strongest CTA pull' claim attributes 0.96/0.98 to the winning delivery's end segments, but the comparison of segments across deliveries is not established as a single-element change; the CTA-pull attribution is weakly supported)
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

### case_441: PASS

- Decision: ad_47@scope_921, ad_47@scope_922; $25 of $120 unallocated; 3 options evaluated.
- Judge: 3/5 (The rationale claims ad_47 'wins on cost per unique confirmed guide download ... at $7.30 on the West Coast, against $5.28 for the other version' — but $7.30 is worse than $5.28, so the West Coast comparison does not support ad_47 winning there; the claim is internally contradictory/unsupported.; The rationale says 'The deck's credit for the other version does not hold up: it counts 57 planning-deck outcomes against 39 confirmed guide downloads' — the 57 planning-deck credited outcomes belong to ad_46@scope_921 per event_counts, but the framing conflates the deck's credit with ad_46's confirmed downloads without clear support; the comparison of 57 vs 39 is stated but the conclusion 'does not hold up' is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 2/5 (The rationale claims the deck's credit to one creative 'does not hold' because the credited ad shows 147 deck-credited outcomes against 105 actual orders. This is wrong: the 147 deck-credited outcomes belong to ad_85@scope_925 (which has 147 actual qualifying outcomes), while ad_86@scope_925 has 105 actual outcomes and 147 planning_deck_credited_outcomes. The analyst conflated the two options and drew an unsupported conclusion.; The rationale says 'the Hyderabad cap is already used by the better-performing ad' as the reason ad_86@scope_925 gets nothing. The allocation_steps show ad_86@scope_925 was stopped because scope room was exhausted by ad_85's $60 allocation, which is consistent, but the framing that the cap is 'used by the better-performing ad' is a reasonable inference; however the deck-credit claim is the material error.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_925: +$60 (stopped by scope room); $60 left; ad_86@scope_925: no room (scope room exhausted); ad_86@scope_926: +$35 (stopped by scope room); $25 left

### case_446: PASS

- Decision: ad_101@scope_324, ad_102@scope_323; $54 of $176 unallocated; 3 options evaluated.
- Judge: 3/5 (The test is framed around the Da Hong Pao (oolong) ad, but the success event is a fulfilled paid featured tiramisu drink order; the plan does not clearly tie the larger-crop test to the tiramisu drink outcome the client asked about; No explicit statement of whether the 2026-07-24 decision deadline supports the test (it only says no review date is attached); The creative recommendation for ad_101 proposes enlarging cups in the Orange County creative, but ad_101's media summary describes two cups (matcha and tiramisu) and the plan calls it the 'matcha ad' in the rationale while funding it as the 'tiramisu tea ad' — inconsistent labeling of the same ad; The rationale calls ad_101@scope_323 the 'Los Angeles matcha ad' and ad_101@scope_324 the 'Orange County tiramisu tea ad', but both share the same ad_101 copy offering both Da Hong Pao and matcha; the matcha/tiramisu distinction is not supported by the creative data)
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
- Judge: 3/5 (The assignment audit, paid-receipt and rejected-code reconciliation is not actually performed — the plan says those counts are 'not in the pack' and only restates 81 purchases and 27 of 321 rejected codes, without reconciling the audit or confirming one paid receipt-verified purchase per eligible campaign code.; The plan does not explicitly state the per-code counting rule (one paid receipt-verified purchase per eligible campaign code) as applied to the 81 outcomes.; The plan claims 'both historical arms used the full uncropped image' — this is not supported by the provided facts (no evidence about historical arm artwork is given).; The plan says the assignment audit/paid-receipt/rejected-code counts are 'not in the pack', but the pack does contain the rejected-code counts (27 of 321, 30 of 327) and outcome counts; the reconciliation was requested and should have been attempted rather than dismissed.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1}
- Step: allocation: ad_167@scope_189: +$150 (stopped by budget); $0 left; ad_71@scope_189: no room (budget exhausted)

### case_458: PASS

- Decision: ad_159@scope_169; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_159@scope_169: +$125 (stopped by budget); $0 left; ad_50@scope_169: no room (budget exhausted)

### case_459: PASS

- Decision: ad_24@scope_1306; $30 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Explicit statement of which enrollment roster is latest/eligible and which approved slot quotes apply (the superseded vs in-force limit distinction is not called out); Rationale says ad_25 'has no room' because the scope cap is exhausted, but computed shows ad_25 cap_room_after_allocation_usd of 110.0; the real reason it is unfunded is the shared scope cap already consumed by ad_24, which is stated but the 'no room' phrasing is imprecise; Creative recommendation for ad_24 describes the in-image button as 'Read the guide' while the ad CTA is 'Download'; this is consistent with the gate evidence but the rationale could be clearer that the button text is artwork, not the CTA)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 5}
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

### case_463: WARN

- Decision: ad_92@scope_940, ad_93@scope_941; $28 of $125 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the California black ad's 200 credited outcomes are 'only 70.0% of its 140 settled retained orders' — this is inverted and wrong: 140 retained orders are 70.0% of the 200 deck-credited outcomes, not the reverse. The stated comparison (200 vs 140) is also internally contradictory.; The rationale says '$28 stays unallocated because both approved markets are at their spend caps' — the allocation steps show $28 remains because scope room was exhausted ($62 and $35 caps), which is consistent, but the framing that both markets are 'at their spend caps' is acceptable; the main error is the inverted percentage claim.)
- Reasons: J judge score 2/5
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

### case_472: PASS

- Decision: ad_51@scope_949, ad_51@scope_950; $28 of $125 unallocated; 3 options evaluated.
- Judge: 4/5 (The client asked for comparisons (computed.wants.comparisons is true), but the plan's comparisons list is empty; the rationale does compare net-per-dollar figures, but no structured comparison finding is provided.; Minor: the rationale says both markets are 'already at their spend caps' as the reason for holding back $28, but the allocation steps show the $28 is simply leftover budget after scope room is exhausted, not a cap on the total budget; wording is slightly imprecise though the numbers are supported.; The rationale's comparison of ad_51 vs ad_50 net-per-dollar is supported by computed values, but it is presented only in prose rather than as a requested comparison entry.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 3, 'get_video_segments': 3, 'get_ab_test': 3}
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
- Judge: 4/5 (The creative recommendation for ad_117 (test showing the purple case/clip-on fit earlier) has no supporting comparison or computed creative detail tying that element to an outcome; it is a speculative idea rather than a supported finding.; The claim that the opening-line edit 'can be applied in California now' is stated as settled, but the decision deadline is 2026-07-20 and the plan does not explicitly frame rollout timing against that deadline; minor vagueness.)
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
- Judge: 4/5 (Creative recommendation for ad_75 attributes the West Midlands ad's higher booking-to-attendance share (51.72% vs 46.0%) to its copy/CTA, but the two ads differ in multiple elements (copy, CTA, and media), so crediting the headline/booking cue alone is not a clean single-element comparison.; Creative recommendation for ad_76 proposes adding a reminder/confirmation step to cut no-shows, but no evidence in the data supports that this change would reduce the no-show rate; it is speculative.)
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

### case_505: WARN

- Decision: ad_117@scope_975, ad_118@scope_976; $40 of $150 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credited outcomes: it says 'the California ad_118 record shows 162 planning-deck-credited outcomes but only 108 retained orders,' but the 162 planning-deck-credited outcomes belong to ad_117@scope_975 (which also has 162 retained orders), while ad_118@scope_975 has 108 retained orders and no planning-deck-credited figure. The claim that the deck's credit 'does not hold up' is therefore unsupported and contradicts the facts.; The rationale states 'both funded placements have settled counts, so their cost per outcome is confirmed' — this is fine, but the creative-credit conclusion drawn from it is wrong.)
- Reasons: J judge score 2/5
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

### case_512: PASS

- Decision: ad_11@scope_980, ad_11@scope_981; $28 of $125 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says ad_09 'gets nothing because the Twin Cities cap is already used' — the allocation steps show ad_09@scope_980 had no room because scope room was exhausted by ad_11, which is consistent, but the phrasing attributes the cap to ad_09's own limit rather than the shared scope room; minor imprecision.; The rationale states 'no in-force ad limit exists for Chicago, so only the $35 scope cap applies there' — supported (limits list only covers scope_980), but the $35 figure is the scope max_spend, not a stated 'scope cap' limit; wording is slightly loose though the number is correct.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_980: +$62 (stopped by scope room); $63 left; ad_09@scope_980: no room (scope room exhausted); ad_11@scope_981: +$35 (stopped by scope room); $28 left

### case_513: WARN

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Judge: 2/5 (Misattributes the creative: the plan calls ad_101 the 'matcha two-cup card' and ad_102 the 'oolong single-cup card', but computed creatives show ad_101 has 2 cups (matcha layer) and ad_102 has 1 cup (milk tea/cocoa, no matcha). The exclusion reason is identical for both ads ('Single-serve oolong artwork is excluded'), so the plan's claim that ad_101 is the matcha two-cup card that should be preserved is not supported by the creative data.; The plan says ad_101 'would fail with one more event at 9.2%' — computed gives rate_if_one_more_event_pct 9.2 for ad_101, but also additional_events_before_fail -4, meaning it is already over; the 'one more event' framing is misleading though the 9.2 figure itself is supported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: none
- Step: excluded: ad_101@scope_1323 (request rule: Single-serve oolong artwork is excluded from this placement.); ad_102@scope_1323 (request rule: Single-serve oolong artwork is excluded from this placement.)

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
- Judge: 3/5 (The rationale says the deck's credit of 154 outcomes to the other Colorado ad (ad_98@scope_990) 'is not a settled count for that event (it shows 88).' This is misleading: the 154 figure is the planning_deck_credited_outcomes for ad_98@scope_990, while 154 is also the settled qualifying_outcomes for ad_97@scope_990. The analyst conflates the two and implies the deck credited 154 to ad_98 when the settled count for ad_98 is 88; the deck credit is a separate field (154) and the statement is confusingly worded rather than a clean correction.; The rationale claims 'The Texas ad is the only option with room left in its market' — but ad_98@scope_990 has cap_room_after_allocation_usd of 65.0 (room exists in Colorado for ad_98), so this claim is unsupported/incorrect.)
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
- Judge: 2/5 (Rationale states 'the deck's 200 credited outcomes for the white ad' — the 200 planning_deck_credited_outcomes belong to ad_92@scope_994, but the plan attributes them to the white ad while also saying 'only 140 of 450 placed orders were retained'; the 200 credited figure is for ad_92 (white), yet the text conflates the black ad's 200 qualifying outcomes with the deck's 200 credited outcomes, creating an unsupported/confused claim.; Rationale says 'both market caps are used up' as the reason for $28 unallocated — the allocation_steps show ad_93@scope_994 stopped by scope room ($63 left) and ad_93@scope_995 stopped by scope room ($28 left); the $28 unallocated is because scope_995 room is exhausted, not 'both caps', and ad_92@scope_994 had no room. Wording is imprecise/unsupported.)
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
- Judge: 4/5 (The question asks to compare the video viewers received with the current account clearance; the plan reports the secondary misrouting clearance (0 of 275) but does not explicitly compare viewer/engagement figures (impressions, clicks, CTR, interaction rate) between the two videos.; The follow-up A/B is described as testing 'Sign Up' vs 'Learn More' CTA, but the question requires keeping the CTA fixed wherever it is not the single proposed change; the plan does keep CTA as the single change, which is acceptable, though the rationale that the other arm's $7.87 is 'worth isolating' conflates the whole-ad result with a CTA effect.; The creative recommendation citing video-segment_586 (0.61 CTA per 100 starts, 78.49% retention) as 'the best CTA rate' is supported by the segment data, but the claim that it is the strongest CTA response is only true within the funded video's window, which the plan does state.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_204@scope_1333: +$140 (stopped by budget); $0 left
- Step: excluded: ad_205@scope_1333 (not allowed: ad-limit_849 placement rule not met)

### case_537: PASS

- Decision: ad_55@scope_996, ad_55@scope_997; $30 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the $30 is held back 'because both markets are at their spend caps,' but the allocation steps show scope_997 stopped at $35 room with $30 left; the cap explanation is broadly consistent with the allocation steps but the phrasing conflates ad cap and scope room.; The rationale's statement that the deck's credit 'is not supported by the data' is an interpretive claim; the underlying numbers (65 planning-deck-credited vs 35 attended qualified demos for ad_54) are supported, but the causal framing is editorial rather than a computed finding.)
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
- Judge: 4/5 (The rationale says the treatment arm's pooled $3.55 comes from adding delivery_713 from scope_252, but the provided data only names delivery_712 in the clean pool and never identifies delivery_713 or its scope; the scope_252 ineligibility is supported, but the specific delivery id is not in the evidence.; The rationale states the retry roster cannot be joined to first-install subjects; the comparison finding asserts an 'unlinked retry roster' but no retry-roster data appears in the provided facts, so this is weakly supported.)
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

### case_546: PASS

- Decision: ad_29@scope_1008, ad_29@scope_1009; $38 of $145 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says both markets' spend caps are used up, but the $38 unallocated is because each scope's room is exhausted after allocation (Dallas–Fort Worth $72 cap, Houston $35 cap), which is consistent with the allocation steps; wording is slightly loose but not wrong.; The rationale's closing sentence about the deck's 88 outcomes is somewhat confusingly phrased (it attributes 88 to the video in Dallas–Fort Worth, which matches the option's qualifying_outcomes of 88 and the deck-credited 88 for ad_28), but the underlying numbers are supported.)
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 2/5 (The rationale claims 'the football-season ad's 210 credited opens are only 60.0% of its 126 eligible first app opens' — this is inverted and wrong. The computed data shows 210 is the planning_deck_credited_outcomes and 126 is the eligible first app opens; the 60.0% figure is eligible_attributed_first_app_open / planning_deck_credited_outcomes (126/210), not 210/126. The stated comparison is unsupported and misstates the relationship.; The rationale says 'no in-force limit rows exist for area B or for the other ads' — this is consistent with the limits list (only ad_63@scope_1013 and ad_64@scope_1013 have rows), so this part is fine, but the surrounding claim about area B being 'capped at $35' is a scope cap (max_spend_usd 35.0), not a limit row; the wording conflates the two.)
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

### case_556: WARN

- Decision: ad_28@scope_1015, ad_29@scope_1016; $38 of $145 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck credited the video with 88 households and that only 64 of those 88 are confirmed completions. The facts show 88 is ad_28@scope_1015's qualifying outcomes and ad_29@scope_1015's planning_deck_credited_outcomes is 88 with 64 confirmed; the analyst conflated the two options and misattributed the 88 to the video's cohort incorrectly.; The rationale says the Dallas video 'gets nothing because Dallas room is fully used by the stronger still ad' — but ad_29@scope_1015 has cap_room_after_allocation_usd of 72.0 and is fundable; the reason it got nothing is the allocation step (scope room exhausted by ad_28), not that the video lacks room. The stated reason is unsupported.)
- Reasons: J judge score 2/5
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

### case_575: PASS

- Decision: ad_34@scope_1029, ad_34@scope_1030; $40 of $150 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says the deck's single-creative credit cannot be verified because no comparison or delivery IDs were supplied; the pack does contain event counts showing ad_33's planning_deck_credited_outcomes (160) versus its retained eligible outcomes (112), so the credit discrepancy is partly observable, though the analyst's caution is defensible.; The rationale describes ad_33 as 'the multi-colour product showcase' and ad_34 as 'the burgundy-case studio shot'; these creative details are supported by the media summaries, but the rationale does not explicitly tie the deck's credited creative to ad_34, leaving the 'which version' answer implicit rather than stated.)
- Reasons: all evidence, reasoning and decision checks passed.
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

### case_584: PASS

- Decision: ad_42@scope_1033, ad_42@scope_1034; $45 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says 'Both markets are now at their spend caps ($80 and $35)' — the $35 is the Texas scope cap, not an ad cap; the ad cap of $80 applies to ad_42@scope_1033 only, so the phrasing conflates scope and ad caps (minor imprecision).; The rationale says 'California has no room left for the group-chat video' — supported by cap_room_after_allocation_usd 0.0 for ad_42@scope_1033 and the ad-limit_457 cap of 80, but the group-chat video (ad_41) also has its own ad-limit_456 cap of 80; the statement is acceptable but slightly loose.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_42@scope_1033: +$80 (stopped by scope room); $80 left; ad_41@scope_1033: no room (scope room exhausted); ad_42@scope_1034: +$35 (stopped by scope room); $45 left

### case_585: WARN

- Decision: ad_118@scope_1035, ad_118@scope_1036; $40 of $150 unallocated; 3 options evaluated.
- Judge: 2/5 (The deck-credit claim is wrong: the analyst says the getaway version's 234 credited outcomes are 66.67% of its 156 retained orders, but 234 is ad_118's planning_deck_credited_outcomes and 156 is ad_117's retained orders; the computed 66.67% is retained_eligible_soundgear_clips_order / planning_deck_credited_outcomes for ad_117 (156/234), not 234/156.; The rationale says the sister-getaway version gets nothing because California's $75 scope cap is fully used by the funded video, but the cap is per ad variant (ad-limit_459 caps ad_117 at $75); the allocation_steps show ad_117@scope_1035 got no room because scope room was exhausted, not because ad_118 consumed ad_117's cap.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The rationale says the earbuds ad's deck credit is overstated because 'only 62.5% of its credited orders are retained eligible Coastal Collection orders' — this is supported (62.5% share), but the phrasing attributes the 62.5% to ad_123's credited orders while the deck credit figure (176) actually belongs to ad_124's event counts; the comparison is loosely worded and could mislead.; The rationale states 'both markets' spend room is used up' and holds back $43 — supported by allocation_steps and cap_room_after_allocation_usd, but the plan does not explicitly note that ad_123@scope_1039 was skipped because scope_1039 room was exhausted by ad_124 (it does mention the earbuds ad gets nothing due to room, which covers this).)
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
- Judge: 4/5 (Rationale states the Mumbai cap is $60.00 'not the $106.00 scope cap' — the $106.00 is the scope cap for scope_303, which is consistent, but the phrasing could be clearer; not an error.; The comparison and creative recommendations are supported by computed creatives (ad_153 shares ad_33's media and adds the compatibility headline), and the $56.00 test cost ($20+$20+$16) with $9.00 spare is consistent with the $65.00 balance.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 3, 'get_video_segments': 3, 'get_ab_test': 1, 'calc': 2}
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

### case_605: WARN

- Decision: ad_68@scope_1053, ad_68@scope_1054; $38 of $145 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck's credit of 224 outcomes is not the settled count and that only 140 are fulfilled featured multipack orders. This is wrong: for ad_68@scope_1053 the settled fulfilled_featured_multipack_order count is 224 (outcome_count_status settled), and 140 belongs to ad_67@scope_1053. The $4.73 cost per outcome for ad_68@scope_1053 is based on 224 fulfilled orders, so the claim that the fulfilled-order cost is $7.57/140 is unsupported.; The rationale says the West Midlands booking is smaller because that market's cap is only $35. The scope cap for scope_1054 is $35, but the plan does not cite the ad-level cap; the stated reason is only partly supported (scope room is $35, which is accurate).)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The follow-up test's held-fixed list omits the CTA being the single change while also listing 'CTA' as fixed in the question's constraint — the plan does keep CTA as the varied element, but the question asked to keep CTA fixed 'wherever it is not the single proposed change'; this is handled, though the plan does not explicitly restate the seven-day transfer window as the qualifying rule beyond the rationale; Minor: the rationale says 'Houston gets nothing because it is not eligible and has no spend limit' — Houston is ineligible (eligible:0) but the 'no spend limit' phrasing is not directly evidenced in the provided facts; Minor: the third creative recommendation ties the CTA-only test to the price-shot segment (video-segment_538) as the reason, but the segment data shows CTA clicks per 100 starts, not that the price shot is where the CTA test should live; the causal link is weakly supported)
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
- Judge: 2/5 (The rationale misstates the deck's credited counts: it says the Battle Royale ad (ad_63) has 120 credited outcomes, but the data shows ad_63 has 72 eligible first app opens and 120 planning-deck credited outcomes; the 60.0% share (72/120) belongs to ad_63, not ad_64, and the text attributes it to the wrong variant and reverses the ratio.; The rationale claims the remaining $35 stays unallocated because 'both markets are at their spend caps and no other ad has an in-force limit' — but ad_63@scope_1068 has an in-force limit (ad-limit_473, cap 70) and is fundable; the correct reason is that scope_1068 room is exhausted by ad_64, not that no other ad has a limit.)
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
- Judge: 4/5 (The follow-up A/B test is not framed as a single isolated change: the plan proposes moving the Highlights frame earlier AND separately trimming the opening segment, which together alter more than one element and muddy attribution.; The comparison's 'varied' list attributes the arm difference to the played footage, but the two ads also differ in the played window timing; the claim that copy/CTA are identical is supported, yet the finding that the difference is solely the Highlights shot is an inference rather than a controlled single-element change.)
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
- Judge: 4/5 (Explicit statement of what evidence would change the decision (e.g., a new report showing more than 2 misroutes, or the pending secondary report arriving before cutoff); The rationale says the option 'can absorb 2 additional misroutes' — this matches computed max_additional_events=2, but the plan does not clearly frame it as the tolerance under the 2% limit; wording is acceptable but slightly ambiguous; The rationale does not explicitly address the 'what evidence would change your decision' part of the question)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: D4 ('ad_191', 'scope_1462'): pending secondary funded on the client's stated bound (recomputed)
- Step: allocation: ad_191@scope_1462: +$140 (stopped by budget); $0 left; ad_107@scope_1462: no room (budget exhausted)

### case_643: WARN

- Decision: ad_107@scope_1464; $0 of $140 unallocated; 2 options evaluated.
- Judge: 2/5 (The plan funds ad_107, which is the English-language ad in scope_1464, but the question asks to commit today's budget for the Spanish variant of the US Eastern Payment Link rollout; the Spanish delivery is ad_191@scope_1464, and the plan does not commit to it (it is excluded as pending).; The plan states the Spanish variant's best-case rate is 1.0% and worst-case is 3.0%; the computed data does not provide these Spanish best/worst-case rates (ad_191 secondary is null/pending), so these figures are unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_107@scope_1464: +$140 (stopped by budget); $0 left
- Step: excluded: ad_191@scope_1464 (live_mode_misrouting_rate pending at the cutoff)

