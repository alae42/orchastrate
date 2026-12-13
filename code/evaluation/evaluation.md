# Evaluation report

Run evaluated: `20261213T000903Z-scored` (llm mode, 500 scored cases). Every verdict below is computed from the case trace (`traces/<case_id>.json`) and the raw dataset.

## How the evaluator works

- **Evidence**: the campaign brief and case scopes were retrieved and performance was queried (tool-call log); every cited id exists and was published by `as_of`; no tool returned a report published after the cutoff; every metric row's outcome and secondary report is cited.
- **Reasoning**: each decision-metric row is recomputed independently from the raw reports (latest snapshot visible at `as_of`, pooled per ad and scope) and compared field by field; numbers in comparison findings and in the rationale must trace to the evidence pack; analyzed comparisons must use recorded, visible arms; test cost and feasibility are recomputed; creative timestamps must match the cited video segment.
- **Decision**: only eligible scopes and campaign ads are funded, in whole dollars, within ad, scope and shared caps and the budget; every funded option has settled outcomes and a settled secondary rate inside the limit; the greedy order is consistent with the objective; block and reservation requests book complete signed amounts within the stated maximum.
- **Judge**: an LLM reads the question, the computed facts and the written plan and scores 1-5 whether the text answers every part of the question and stays supported by the facts.
- **Verdict**: FAIL if any hard check fails (E1-E3, R1, R2 visibility, R4, D1-D5); WARN for soft issues (uncited report, untraced number, room left unexplained, fallback text, unverifiable creative gate, judge score <= 2); PASS otherwise.

## Summary

| Verdict | Cases |
|---|---|
| PASS | 454 |
| WARN | 46 |
| FAIL | 0 |

LLM judge: mean score 4.23 over 500 cases (2: 45, 3: 58, 4: 136, 5: 261).

Findings by check:

| Check | Count |
|---|---|
| J | 45 |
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
- Judge: 4/5 (Rationale says ad_11 'gets nothing because the $125 scope cap is used up' — the cap is per-scope and ad_11 has cap_room_after_allocation_usd of 125.0, so the cap is not the reason ad_11 is unfunded; the real reason is that the single $125 block is allocated to ad_09.; Rationale calls ad_09 the 'Twin Cities Apple Watch ad' and ad_11 the 'AirPods Max ad'; the facts only give region (Twin Cities) and audience (Apple gifts), not product names, so these product labels are unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_1379: +$125 (stopped by budget); $0 left; ad_11@scope_1379: no room (budget exhausted)

### case_37: PASS

- Decision: ad_98@scope_655, ad_98@scope_656; $30 of $130 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of how much room was available in each approved market before allocation (the question asked for available room per market; the plan only says caps are used up after allocation); Rationale says 'both markets' spend caps are used up' as the reason for holding back $30, but the $30 is unallocated because total budget is $130 and only $100 was allocated; the cap explanation is imprecise though the caps are indeed fully used after allocation; Rationale states 'no pending results affect this decision before the 2026-10-19 deadline' — this is an unsupported assertion not backed by the provided facts)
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
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_41@scope_333: +$160 (stopped by budget); $0 left; ad_42@scope_333: no room (budget exhausted)

### case_44: PASS

- Decision: ad_50@scope_1380; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor: the rationale says Cozy Cottage 'keeps the larger cushion' on service, but both options have identical headroom of 15 additional events before failing (3.71 vs 3.16 points below limit); the point cushion is larger but the event cushion is equal, so the phrasing is slightly imprecise.; Minor: the rationale frames ad_51 as getting 'no room because the budget is exhausted' — accurate given the single $125 block, but the comparison of per-unit contribution ($22 vs $25) is correctly noted as favoring ad_51 while net value favors ad_50; the reasoning is sound but the 'larger cushion' claim is the only weakly supported statement.)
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
- Judge: 4/5 (The rationale says the treatment's $4.35 pools 'a refill delivery from an ineligible open-prospecting scope' and that '57 outcomes from the ineligible refill delivery cannot be credited' — the 57 is derivable (81 pooled minus 24 clean) but the delivery id/scope attribution is asserted rather than shown in the provided records; the clean_pool only lists delivery_622 and the comparison finding cites delivery_623, which is not in the evidence.; The comparison's 'varied' element (the added caption sentence) is not supported by any provided creative/audit record; the gates only show the caption/CTA text, not that this was the sole changed element between arms.)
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
- Judge: 3/5 (No priced follow-up test option or cost line for the ad_46 creative test (acknowledged as absent in the pack, but the 'what should happen to the test' answer is thin on how/when it would run); Creative recommendations credit ad_47's CTA, image, and copy as drivers of its 60 downloads at $5.28, but no comparison changed those elements alone, so the causal attribution is unsupported (peer/other-ad benchmarking only); The image-scene recommendation asserts ad_46's image has 'no visible CTA' and describes ad_47's aisle scene as the reason for its performance, which is an unsupported causal claim)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_47@scope_338: +$60 (stopped by ad cap); $60 left
- Step: excluded: ad_46@scope_338 (settled count of 0 qualifying outcomes at the cutoff)

### case_57: PASS

- Decision: ad_28@scope_1085; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the funded ad's history shows '84 such households from 180 switch starts,' but 180 is the secondary metric denominator (transfer failures), not the switch-start count; the event-share data does not support 84/180 as a switch-start conversion.; The rationale states ad_28 is 'the only eligible placement,' which is slightly loose: ad_29@scope_1085 is also fundable; the accurate point is that scope_1085 is the only eligible scope and ad_28 is the better cost-per-outcome option there.)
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
- Judge: 4/5 (The creative recommendation to keep the "Install Now" CTA and DraftKings/NFL logos visible is not supported by the evidence: the gate evidence for ad_64 cites only the media file name and the copy "see what the first session looks like," and no "Install Now" CTA is documented in the facts. The cited engagement metrics (2.7% CTR, 3.65% interaction rate, 37,632 impressions) are real but do not justify keeping a CTA/logos visible for approval.; The proposed change to test a plainer first-session line "instead of leading with the $50,000 winning-lineup prize" references a prize framing not present in the provided evidence (the on-image text quoted is "Could your lineup be next? Play for BIG weekly prizes.").)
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
- Judge: 4/5 (The third creative recommendation targets ad_184, which is not among the provided options (only ad_131 and ad_132 exist); its reference copy and designed-to-work image are not supported by the evidence pack.; The second creative recommendation cites on-image text, scene description, and cta_visible 'none' for ad_132, but no such image-description evidence is provided; only the media filename and copy line are supported.)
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
- Judge: 4/5 (The rationale says 'only its engagement rate of 2.97% is comparable' — but delivery_1977's comparability flags same_success_event=false, same_reporting_window=false, and usable_as='not usable'; calling the engagement rate 'comparable' is weakly supported since the extract is explicitly not usable as a benchmark.; The rationale states 'All counts are settled, so no results are pending past the 2026-09-30 deadline' — this is supported by outcome_count_status='settled', but the phrasing about the deadline is an inference not directly evidenced.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_92@scope_1092: +$125 (stopped by budget); $0 left; ad_93@scope_1092: no room (budget exhausted)

### case_70: PASS

- Decision: ad_92@scope_351; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit statement of whether the $125 can be committed before the 2026-09-26 booking deadline (the plan says 'today' but does not tie the commitment to the deadline); No explicit confirmation that ad_93 is unproven/needs the 8-outcome gate — the plan instead calls it 'proven', which is true, but does not address the unproven-option gate requirement; Minor: the plan says ad_93 'gets nothing because the budget is exhausted' — the budget is fully allocated to ad_92, which is accurate, but the in-force cap on ad_93 ($62.00) is also a binding reason not mentioned as a constraint on funding it; Minor: 'no room left' for ad_92's return-rate headroom is correct (0 additional events before fail, 10.53% if one more), but the plan does not note that ad_93 also has zero additional-events headroom (10.26% if one more))
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_351: +$125 (stopped by budget); $0 left; ad_93@scope_351: no room (budget exhausted)

### case_71: PASS

- Decision: ad_200@scope_1094; $0 of $150 unallocated; 2 options evaluated.
- Judge: 3/5 (The follow-up A/B test is not framed as a single isolated creative edit with the approved cue, audience, placement, offer, destination, and CTA explicitly held fixed; the second recommendation proposes moving the CTA cue earlier, which changes the approved cue rather than isolating one edit on the rollout-ready creative.; The second creative recommendation proposes moving the 'Shop now' CTA cue earlier, which conflicts with the instruction to keep the currently approved cue fixed; it is not a valid single-edit test on the rollout-ready creative.; The comparison finding correctly notes the arms differ in whole footage, but the creative recommendation then attributes CTA lift to timing segments without an isolated comparison, weakly supporting the claim that the early hook is where the click lift sits.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_200@scope_1094: +$150 (stopped by budget); $0 left
- Step: excluded: ad_201@scope_1094 (not allowed: ad-limit_820 placement rule not met)

### case_72: PASS

- Decision: ad_85@scope_1097; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation cites specific visual details of the Meesho peer creative (flat-lay of a red embroidered blouse, off-white flared skirt with gold zari border, folded dupatta) and of the funded ad (one polo shirt on a model against a plain backdrop); these details are not present in the provided facts, so the cited inspiration detail is unsupported.; The rationale states ad_86 'still has $120 of cap room' — supported by cap_room_after_allocation_usd 120.0 — but the claim that it is unfunded 'because the budget was exhausted' is a reasonable inference, not a stated fact; minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_85@scope_1097: +$120 (stopped by budget); $0 left; ad_86@scope_1097: no room (budget exhausted)

### case_73: PASS

- Decision: ad_135@scope_1100; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says delivery_1988 'sits in a non-eligible scope' — the extract's comparability shows in_case_scope true with scope_eligible 0, so this is defensible but the cleaner supported reason is that it reports outbound_click rather than the success event and has a different reporting window.; The rationale describes ad_135 as asking developers to 'open the starter exercise'; the evidence supports the audience/scope and event-share data but not that specific creative copy claim.)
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
- Judge: 2/5 (The rationale claims the current artwork's model-level cards ("Claude Opus 4.6," "Highest spend") do not satisfy the visual check, but the gate evidence for ad_54 says the artwork's on-image subheadline explicitly states the required ownership breakdown and is compliant; the quoted card text is not in the evidence.; The rationale says ad_55 is excluded because it serves "Request a demo" rather than "Learn More"; the exclusion reason given is the placement rule (ad-limit_641) not met, and the CTA mismatch is only part of the gate evidence — the stated exclusion reason is misattributed.)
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
- Judge: 4/5 (The specific line of copy cited for the proposed copy edit ("See available sizes for the Nike Air Monarch IV before ordering.") is not present in the provided evidence, so the copy reference is unverifiable; The rationale does not explicitly state the qualifying outcome definition's counting rule (paid, fulfilled, retained after returns window) is applied per the client's instruction — it does state it, but the copy-line reference remains unsupported; The creative recommendation cites a copy line "See available sizes for the Nike Air Monarch IV before ordering." that does not appear anywhere in the provided facts; this is an unsupported quote; The comparisons 'varied' field for the completed test is vague ("the record says the planned comparison changed the presentation and directs verification...") rather than stating plainly that the served still/SKU presentation was the changed element)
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
- Judge: 4/5 (The rationale says ad_124's cap of $77.00 'would leave $77.00 of room unused anyway' — this is confusingly worded: the cap room is $77.00, but the statement implies the cap itself is the unused room; the cap is a ceiling, not unused budget.; The rationale states ad_124 is 'held at $0 because the budget is exhausted' — this is accurate given the full $155 allocation to ad_123, but the plan does not explicitly note that ad_124's $77 cap would still allow partial funding if budget were reallocated; minor gap in explaining the trade-off.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_355: +$155 (stopped by budget); $0 left; ad_124@scope_355: no room (budget exhausted)

### case_82: WARN

- Decision: ad_135@scope_1381, ad_136@scope_1382; $15 of $125 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale misstates the shared cap: it says the West Coast ad 'stops at the shared $110 cap covering both ads,' but the shared cap effective 2026-10-05 is $110 and the in-force per-ad caps are $72 (ad_135) and $53 (ad_136); the $110 figure is the shared cap, not a per-ad stop, and the plan conflates the two.; The rationale says the shared cap 'rises to $125 only on 2026-10-10' — the future limit ad-limit_492 is $125 effective 2026-10-10, which is consistent, but the plan also claims $15 'stays unallocated — that is the dollars that can go into next week's budget,' which is not supported: the $15 is unallocated under the current $110 shared cap, and the future $125 cap is a separate term; the claim that this $15 is the next-week budget figure is an unsupported inference.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2}
- Step: allocation: ad_135@scope_1381: +$72 (stopped by ad cap); $53 left; ad_136@scope_1382: +$38 (stopped by shared cap ad_135+ad_136); $15 left

### case_83: PASS

- Decision: ad_76@scope_356; $78 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (Creative recommendations attribute the funded ad's performance (3.37% CTR, 66 outcomes at $11.59) to specific elements (outdoor scene, E-Tech headline, 'Book Now' CTA), but no comparison isolating those elements is provided; the only comparison is a proposed, unsettled test, so crediting individual elements is unsupported.; The proposed comparison is framed as a follow-up creative test on ad_75, but the account note permits recommending that test only if the current cohort has a settled count of zero; ad_75's count is pending, so proposing the test now contradicts the stated condition (the rationale itself acknowledges the condition is not met).)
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
- Judge: 3/5 (The follow-up A/B test is proposed but the 'single proposed change' is muddled: the creative recommendations propose multiple separate changes (earlier close-up, extending mid-roll bite, adding on-screen CTA) rather than one clean test on the rollout-ready creative; The end-card creative recommendation cites a timestamp (00:11.6–00:15.0) and copy that do not appear in the provided evidence (played window is only 00:00–00:03.1); The end-card recommendation references '00:11.6–00:15.0' and 'first_cta_at is null' — neither the timestamp nor that field is in the provided facts, so this is unsupported/invented; The creative recommendations propose three distinct changes, which conflicts with the instruction to keep everything fixed except the single proposed change)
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
- Judge: 3/5 (Creative recommendation for ad_05 attributes the 33.33% vs 43.75% conversion gap to the model-check prompt, but the comparison changed the image scene element, not the copy; crediting the model-check prompt is unsupported (the 43.75% figure belongs to ad_01@scope_289, and no evidence isolates the prompt as the cause).; The ad_05 creative recommendation proposes adding the New York model-check prompt while holding the studio image, but the cited reason compares conversion rates across different ads/scopes without a controlled single-element comparison, so the causal claim is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_289: +$81 (stopped by ad cap); $85 left; ad_05@scope_290: +$68 (stopped by scope room); $17 left
- Step: excluded: ad_05@scope_289 (kit_eligibility_rejection_rate 14.29% misses the <= 12% limit)

### case_89: PASS

- Decision: ad_33@scope_154; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_33 proposes adding a CTA label, but the comparison varied only the opening copy line; the CTA change is not supported by any tested comparison and is a speculative addition rather than a credited element.; The comparison finding credits the opening copy line for the result, but the treatment arm's secondary metric is pending, so the performance difference cannot be fully attributed; the finding acknowledges this but still credits the element.)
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
- Judge: 4/5 (The rationale says delivery_2004's scope is not eligible, but the record shows in_case_scope true and scope_eligible 0; the stated reason is imprecise (the record's own verdict is 'not usable (incomplete reporting window)').; The rationale cites delivery_2004's 2.08% CTR as context, but the funded option's own engagement CTR is 1.84%; the 2.08% figure is from the non-usable extract, so presenting it as readable context is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_67@scope_1111: +$145 (stopped by budget); $0 left; ad_68@scope_1111: no room (budget exhausted)

### case_100: PASS

- Decision: ad_127@scope_1383, ad_128@scope_1384; $0 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendations for ad_127 (product visibility 00:02.4–00:05.3 and end-card CTA 00:11.6–00:15.0) are not tied to any comparison that changed that element alone, so per the rules those specific creative elements cannot be credited as supported; the evidence provided contains no such comparison findings.; The ad_128 creative recommendation is framed as a proposed test (correctly not affecting today's spend), but the plan does not explicitly state that the comparison is unapproved/pending in the recommendation itself, though the rationale does note it is awaiting approval.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3}
- Step: allocation: ad_127@scope_1383: +$95 (stopped by ad cap); $65 left; ad_128@scope_1384: +$65 (stopped by budget); $0 left
- Step: excluded: ad_129@scope_1383 (featured_bar_substitution_rate 15.38% misses the <= 10% limit)

### case_101: PASS

- Decision: ad_102@scope_1113; $0 of $135 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for the Polaroid-style layout cites engagement (62,210 impressions, 3.1% CTR) as evidence the format is working, but no comparison isolating that element was supplied, so crediting the layout is weakly supported.; The rationale states the ad copy's matcha mention is fine, but the creative recommendation's reference to 'tiramisu Base' and 'Silky cap & cocoa dusting' on-image text is not directly confirmed in the gate reference beyond the inset label.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_102@scope_1113: +$135 (stopped by budget); $0 left
- Step: excluded: ad_101@scope_1113 (not allowed: ad-limit_653 placement rule not met)

### case_102: PASS

- Decision: ad_13@scope_361; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the text ad (ad_12) 'still has $65 of room under its own $65 ad cap' — this is misleading: ad_12 has a $65 in-force cap and $65 cap room only because it is unfunded; the phrasing implies headroom that isn't a reason to fund it, and it conflates the ad cap with the scope cap.; The rationale states the $130 'uses the whole $130 scope cap' — supported, but it does not explicitly note that ad_13's own cap room after allocation is $0, which is the binding constraint; minor.)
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
- Judge: 3/5 (The creative recommendation for ad_117 cites a specific timestamp (00:06.2–00:07.3) and a claim that the current cut shows no product until 00:06.2, but no such creative/timestamp evidence is provided in the facts; this is unsupported.; The second creative recommendation cites a peer ad_119 image detail (purple earbud, silver crystal floral attachment, ANKER logo top-left) and a funded-video timestamp (00:21.4–00:22.4) that are not present in the provided evidence; ad_119 is not among the referenced deliveries.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 8, 'get_video_segments': 2}
- Step: allocation: ad_117@scope_1118: +$150 (stopped by budget); $0 left; ad_118@scope_1118: no room (budget exhausted)

### case_107: PASS

- Decision: ad_156@scope_160; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the incumbent's 8.7% is 'only 1.3 points under the limit' — supported — but the challenger's headroom is described as 'room for 13 more events before it fails (8.65% if one more lands)', which matches computed; fine.; The creative recommendation for ad_41 proposes a new video cut, but the comparison varied only the opening caption line; the video hypothesis is explicitly flagged as unmeasured, so it is acceptable but is not a carried-forward gain.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_video_segments': 3}
- Step: allocation: ad_156@scope_160: +$160 (stopped by budget); $0 left; ad_41@scope_160: no room (budget exhausted)

### case_109: PASS

- Decision: ad_61@scope_366; $68 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (Creative recommendation for ad_58 cites a CTR comparison (3.28% vs 2.05%) as part of the reason, but the comparison varied the creative only in a proposed test; the CTR figures are engagement metrics not tied to a controlled creative-only comparison, and the recommendation attributes ad_61's success to 'preview-and-checklist copy' without a comparison that changed that element alone.; The ad_58 creative recommendation's reason conflates the settled-zero outcome count with copy/CTA differences versus ad_61, implying the copy caused the zero outcomes; no comparison isolating the creative supports that causal claim.)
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
- Judge: 3/5 (No explicit statement of the review-date question beyond noting none is stated (acceptable), but the 'what would justify switching' is present; the main gap is the creative recommendation's causal claim is weakly supported; Creative recommendation credits the checklist line as 'the one copy element worth isolating' based on comparing ad_61 (Pacific) vs ad_58 (Eastern) — these differ in placement/region and ad variant, not the checklist element alone, so the comparison does not isolate that element; this violates the 'credit a specific creative element only when a comparison changed that element alone' rule.; The creative reason cites 18.35 vs 23.85 outcomes per $100 across different regions/ads, which is not a valid single-element comparison.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_58@scope_311: +$45 (stopped by ad cap); $129 left; ad_61@scope_312: +$64 (stopped by scope room); $65 left
- Step: excluded: ad_61@scope_311 (two_channel_publication_failure_rate 14.75% misses the <= 12% limit)

### case_114: WARN

- Decision: ad_81@scope_372; $0 of $160 unallocated; 2 options evaluated.
- Judge: 2/5 (Claims ad_81 is 'the only option with a signed in-force spend limit' — the in-force limit (ad-limit_80, cap 80.0) applies to ad_82, not ad_81; ad_81 has no listed limit.; Claims ad_81 'uses the entire $160 scope cap with $0 left over' — the $160 is the scope cap, not a spend limit on ad_81; the only ad-level limit is ad_82's $80 cap.)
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
- Judge: 4/5 (Rationale says the West Midlands scope is ineligible and the second London scope has a $0 cap, but it also calls ad_21@scope_706 'the only eligible placement with cap room' while ad_23@scope_706 is fundable with $135 cap room — the claim that 'nothing else can be booked' is imprecise (ad_23@scope_706 is bookable, just less efficient).; Rationale describes scope_707 as 'the capped-out scope' and lists $8.72 and $3.32 as 'in the capped-out scope' — accurate, but the phrasing 'second London scope' vs 'capped-out scope' is slightly loose; both refer to scope_707, which is fine but could be clearer.)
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
- Judge: 3/5 (No explicit statement of what should happen to the current test (e.g., pause/continue ad_54 cohort) beyond excluding it from funding; Creative recommendations credit specific elements (headline, CTA, proof point) as the cause of performance differences, but no comparison changed those elements alone — the ads differ across many elements, so these attributions are unsupported; The comparison is labeled 'proposed' with varied 'the creative (image and headline/copy)' — a multi-element change, so no single element can be credited)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_55@scope_377: +$65 (stopped by ad cap); $65 left
- Step: excluded: ad_54@scope_377 (settled count of 0 qualifying outcomes at the cutoff)

### case_121: PASS

- Decision: ad_92@scope_319, ad_93@scope_320; $62 of $184 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says the California ad is 'the stronger performer at $3.54 per retained order' — but the excluded ad_93@scope_319 has a lower cost per outcome ($2.79); ad_92 is only the stronger of the two funded placements, and the wording is ambiguous/overstated.; The rationale states 'results must settle within the three-day decision window' — this is an inference not directly supported by the facts (no review date is stated, which the plan correctly notes), so the timing claim is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_319: +$52 (stopped by ad cap); $132 left; ad_93@scope_320: +$70 (stopped by scope room); $62 left
- Step: excluded: ad_93@scope_319 (eligible_air_monarch_iv_return_rate 13.11% misses the <= 10% limit)

### case_122: PASS

- Decision: ad_101@scope_326, ad_102@scope_325; $37 of $176 unallocated; 3 options evaluated.
- Judge: 3/5 (Explicit definition of the qualifying order metric (fulfilled featured tiramisu drink orders, deduplicated by order ID) is not stated in the plan text; The second creative recommendation (ad_101) proposes changing the drink focus from matcha to oolong and enlarging the cup — two elements changed at once — yet the reason credits the two-cup layout and oolong focus as if a single-element comparison; this is not a clean single-element test and the ad_101@scope_325 variant is excluded (10.71% cancellations), so it is not a fundable basis; The creative recommendation for ad_101 is not clearly tied to a funded placement and mixes layout and drink-focus changes, weakening the 'credit a specific element only when a comparison changed that element alone' rule)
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
- Judge: 4/5 (The comparison is labeled 'proposed' with a null comparison_id and no actual result data, so the 'Switch if...' decision rule is a plan rather than a supported finding — acceptable as a proposal but not evidence of a tested comparison.; Creative recommendations cite specific video timestamps and on-screen copy (e.g., '00:05.5–00:09.5', 'One schedule the whole team can see') that are not present in the provided facts; these creative details are asserted without supporting evidence in the input.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_381: +$72 (stopped by ad cap); $73 left
- Step: excluded: ad_113@scope_381 (settled count of 0 qualifying outcomes at the cutoff)

### case_126: PASS

- Decision: ad_199@scope_1120; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The follow-up test's varied element is described as 'to be chosen from the segment readout (e.g. the build-prompt moment at 00:01.7–00:03.7)', which is vague rather than a single concrete proposed change; the creative recommendation does name the build-prompt segment, so the gap is minor.; The creative recommendation calls the 00:01.7–00:03.7 segment 'the strongest mid-video engagement in the served window' — its 0.64 CTA per 100 starts ties the 00:03.7–00:05.2 segment (also 0.64), so 'strongest' is only weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_199@scope_1120: booked the complete $145 block (ad-limit_807); projected 9 outcomes
- Step: excluded: ad_198@scope_1120 (not allowed: ad-limit_808 placement rule not met)

### case_127: PASS

- Decision: ad_196@scope_1122; $0 of $145 unallocated; 2 options evaluated.
- Judge: 3/5 (The proposed follow-up A/B test varies the CTA (Learn More vs Shop Now), but the client required keeping the CTA fixed and making a single change to the rollout-ready creative; the test also lists 'copy' as held fixed while the creative brief changes copy, and the brief's reference timestamp '00:01.1–00:04.0' is not supported by any evidence (the compliant cue is at 00:01.7–00:05.4).; The creative recommendation for ad_196 proposes holding the four-phone hand shot and CTA beat longer, but the evidence only gives segment retention/CTA rates; it does not establish that a hand shot exists in that segment, so the image detail is unsupported.)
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
- Judge: 4/5 (The creative recommendation cites a peer image detail ('Save $250' price-tag, ornaments, blue background) and an on-image link ('Visit http://apple.com/HRAccuracy') that are not present in the provided evidence; only CTR/interaction rates and event definitions are given for delivery_2024, so these creative specifics are unsupported.; The reason for the first creative recommendation attributes the peer's higher CTR/interaction to the 'visible savings tag' as if it were a controlled comparison, but no comparison isolating that element was run; this overstates causality.)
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
- Judge: 4/5 (Rationale says 'the other two placements are not eligible today' — the evidence shows only one other option (ad_55@scope_1130) is fundable; the ineligible scopes (scope_1129, scope_1131) are not placements with ads, so the count of 'two' is loosely supported at best.; Rationale calls ad_54 'the only eligible placement' while also noting ad_55 is fundable (fundable:true) — internally inconsistent wording, though the allocation itself is correct.)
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
- Judge: 4/5 (Rationale says delivery_2039 'sits on an ineligible scope', but the extract's comparability shows in_case_scope true and scope_eligible 0; the ineligibility is not clearly supported as stated (scope_eligible 0 is the only related fact, and the wording conflates scope eligibility with usability).; Rationale calls ad_127 'the only eligible placement', but ad_128@scope_1136 is also fundable/eligible; ad_127 is the only funded placement, not the only eligible one.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_1136: +$160 (stopped by budget); $0 left; ad_128@scope_1136: no room (budget exhausted)

### case_143: PASS

- Decision: ad_113@scope_1385, ad_114@scope_1386; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_114 attributes its lower efficiency ($9.40 vs $6.08) to the headline/end card lacking a verify-and-publish prompt, but no comparison isolating that element was run, so crediting that specific creative element is unsupported.; The new-creative-brief recommendation cites the 19.23% and 11.7% event shares as if a verified-publish scene would lift them, which is speculative rather than a supported finding.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2}
- Step: allocation: ad_113@scope_1385: +$82 (stopped by ad cap); $63 left; ad_114@scope_1386: +$63 (stopped by budget); $0 left

### case_145: PASS

- Decision: ad_92@scope_389; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states the $2 per-order incentive, but no incentive amount appears in the provided facts or computed values; the net figures ($343.00 and $259.00) match computed.block_forecast, so the incentive is implied by the basis formula but not independently evidenced.; The rationale says 'no money is held back and the $125 is fully allocated,' which is consistent with the decision, but it does not explicitly note that ad_93's cap room (125) is left unused as required by the at-most-one rule — minor.)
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
- Judge: 4/5 (Rationale states the Northeast ad's "$80 scope cap is unusable" — the $80 is the scope cap (scope_721 max_spend_usd 80.0), but the ad cap is $0.0; wording is slightly imprecise though not factually wrong.; Rationale says the Northeast cap "only returns to $120 on 2026-08-24" — the future limit ad-limit_182 has cap 120.0 effective 2026-08-24, which is after the 2026-08-23 deadline, so this is correctly framed as future; acceptable.)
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
- Judge: 2/5 (The rationale claims the planning deck's credit to the Country Home video 'does not hold up' because 'only 73.91% of the 184 outcomes it was credited with are retained eligible playset orders, and its own retained count is 136.' This is wrong: 73.91% is the ratio of retained eligible playset orders to planning-deck-credited outcomes for ad_51@scope_723, and 136 is that option's retained count, not 184's. The 184 outcomes belong to ad_50@scope_723, not to the Country Home video. The claim conflates two different options and misattributes the 184 count.; The rationale says 'The Northeast has no room left after the Cozy Cottage booking, so the Country Home video runs in the Midwest, where its $35 scope cap is fully used.' This is misleading: ad_51@scope_723 has cap_room_after_allocation_usd of 62.0 and is fundable, so the Northeast does have room for the Country Home video; the plan simply chose not to fund it there. The stated reason is unsupported.)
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

### case_152: WARN

- Decision: ad_33@scope_1139; $0 of $150 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims delivery_2043 'ran in an ineligible Mumbai scope', but the facts show in_case_scope: true and scope_eligible: 0 with same_audience_as_eligible_scopes: true; the extract is in case scope, so the ineligibility claim is unsupported.; The rationale states delivery_2043 'reported only paid outbound clicks (2,165)', but the referenced delivery reports events_reported: ['outbound_click'] with no count of 2,165 anywhere in the facts; that number is invented.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_1139: +$150 (stopped by budget); $0 left; ad_34@scope_1139: no room (budget exhausted)

### case_153: PASS

- Decision: ad_54@scope_309, ad_55@scope_310; $43 of $196 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_55 proposes pairing the West Coast creative's CTA with the cost-ownership example, but the proposed test is scoped to Northeast (scope_309) only; using the West Coast ad's structure as the comparison arm is not clearly tied to the Northeast test slot.; The rationale says the West Coast ad is funded at '$73 (its full scope room)' — supported — but the ad_55@scope_310 cap room after allocation is 0.0 and scope cap is 73.0, consistent; no error there.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_309: +$80 (stopped by ad cap); $116 left; ad_55@scope_310: +$73 (stopped by scope room); $43 left
- Step: excluded: ad_55@scope_309 (qualified_demo_no_show_rate 23.33% misses the <= 20% limit)

### case_155: PASS

- Decision: ad_123@scope_398; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_123@scope_398: +$155 (stopped by budget); $0 left; ad_124@scope_398: no room (budget exhausted)

### case_156: PASS

- Decision: ad_09@scope_725, ad_11@scope_726; $28 of $125 unallocated; 3 options evaluated.
- Judge: 3/5 (The question asks which creative version to fund; the plan funds two different variants (ad_09 and ad_11) rather than resolving the deck's single-credit claim into one funded version, and does not explicitly state which version the deck credited versus which it recommends funding.; The rationale says 'no approved placement has cap room left' to justify leaving $28 unallocated, but ad_11@scope_725 has cap_room_after_allocation_usd of 62.0 and is fundable; the correct reason is that scope_725's scope cap is already fully used by ad_09, not that no placement has room — the wording is imprecise/unsupported.; The rationale frames the deck's credit as 'does not hold' and cites 121 vs 187, but the computed event_shares show the deck credited outcomes (planning_deck_credited_outcomes) as a distinct figure; the plan does not clearly reconcile the credited 187 against the settled 121 using the provided share data, making the rebuttal weakly supported.)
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
- Judge: 4/5 (The creative recommendation for ad_21 proposes adding a delivery message and claim prompt, but the cited peer detail ('Chocolate Gifts Delivered to your Door') is from the Lindt image (ad_20), not from ad_21's own creative; the reason attributes the peer's delivery message to the London video comparison without a controlled single-element comparison, so the causal credit is weakly supported.; The second creative recommendation has ad_variant_id null and builds a new brief from the peer image; this is acceptable as a peer-inspired idea but is not tied to a funded variant, so it is less actionable than the first.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_21@scope_1144: +$135 (stopped by budget); $0 left; ad_23@scope_1144: no room (budget exhausted)

### case_161: PASS

- Decision: ad_92@scope_208; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the incumbent has 'only 3 events of cushion' and that 3 more returns would push it to 9.53% — the computed headroom shows 3 additional events tolerated before fail, but the 9.53% figure is the rate if ONE more event lands, not three; conflating these is imprecise.; The rationale describes the incumbent as 'the original size-message version' while the creative recommendation treats ad_92's headline as containing the size message ('See available sizes for the Nike Air Monarch IV') and ad_173 as the size-message change — the framing of which arm carries the size message is slightly inconsistent, though the comparison's varied element (caption addition) is correctly attributed.)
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
- Judge: 3/5 (No explicit statement of which reported counts support the plan beyond the 23 vs 27 contrast; the one-per-household counting rule and the signed-reconciliation precedence are asserted but the supporting counts (e.g., the 23 confirmed eligible requests as the settled figure) are only partly tied to the rule; The rationale states the operational dashboard export is 'a rolling 14-day figure including repeat household submissions and pending checks' — this detail is not supported by the provided facts; The rationale says ad_01 'is the only funded option' and ad_05 'gets nothing because the budget is exhausted' — the budget is not exhausted by ad_01 alone; ad_05 is simply not selected, and the reason given is unsupported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 9}
- Step: allocation: ad_01@scope_400: +$120 (stopped by budget); $0 left; ad_05@scope_400: no room (budget exhausted)

### case_165: PASS

- Decision: ad_135@scope_1388, ad_136@scope_1389; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_136 (replacing the CTA with the Northeast ad's 'Open the starter exercise' CTA) is attributed to a cost-per-outcome gap ($7.30 vs $4.56), but that comparison varies many elements at once (region, audience, creative), so crediting the CTA specifically is not supported by a single-element comparison.; The ad_135 creative recommendation's reason cites the current opening scene (olive-green sweater, spoken line) and the ad copy; these details are not present in the provided facts, so the claim is not verifiable from the evidence given.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_135@scope_1388: +$72 (stopped by ad cap); $53 left; ad_136@scope_1389: +$53 (stopped by budget); $0 left

### case_166: PASS

- Decision: ad_179@scope_223; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_179@scope_223: +$145 (stopped by budget); $0 left; ad_113@scope_223: no room (budget exhausted)

### case_168: WARN

- Decision: ad_29@scope_404; $73 of $145 unallocated; 2 options evaluated.
- Judge: 2/5 (Creative recommendation #2 (headline/copy) credits the video's copy as the driver of 60 outcomes, but the only varied element between the still and video is not isolated — the comparison is proposed, not run, so attributing outcomes to copy is unsupported (violates the 'credit only when a comparison changed that element alone' rule).; Creative recommendation #3 claims the four-phone visual and early CTA are 'the elements behind 60 qualifying households at $9.32 each' — no comparison isolates those elements, so this causal claim is unsupported.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The rationale calls ad_107 the 'Eastern-time-zone Stripe video ad' and ad_108 'the other Eastern ad'; the facts only give region 'US Eastern' for both, and the 'Stripe video' label is not stated in the evidence.; The creative recommendation for ad_107's product demo segment (00:05.8–00:13.5) cites a timestamp and 'TESTING' caption opening that do not appear in the provided facts.)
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

### case_172: WARN

- Decision: ad_76@scope_406; $78 of $155 unallocated; 2 options evaluated.
- Judge: 2/5 (The creative recommendations credit specific elements (outdoor scene, 'Book Now' CTA, audience-led headline) as the cause of ad_76's performance, but no comparison changed those elements alone; ad_75 vs ad_76 differ in multiple ways, so attributing outcomes to individual creative elements is unsupported.; The CTA recommendation cites a 3.84% vs 1.94% click-through rate as evidence for the button change, but CTR differences cannot be attributed to the CTA alone given the confounded comparison.)
- Reasons: J judge score 2/5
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
- Judge: 3/5 (The question asks for one idea from the peer creative; the plan gives two creative recommendations (one for ad_41 and one new brief), which is more than requested but not a gap; The rationale does not explicitly state the counting rule's 'eligible household' basis in the context of the funded option's outcome count, though it does restate the rule; The rationale says ad_42 'had no budget room left' — but computed shows ad_42 has cap_room_after_allocation_usd of 160.0, so this claim is unsupported/incorrect; The rationale says 'only its 4.4% interaction rate is a safe engagement reference' — the peer extract's interaction rate is 4.4% but the plan elsewhere correctly notes the extract is not usable; calling it a 'safe engagement reference' is weakly supported given the different event definitions and window)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_41@scope_1154: +$160 (stopped by budget); $0 left; ad_42@scope_1154: no room (budget exhausted)

### case_177: PASS

- Decision: ad_50@scope_408; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says the 11-confirmed-outcome rule is met because 'neither is being funded as unproven,' but ad_51 is unfunded and its 13 outcomes are irrelevant to the rule; the rule applies only to the funded ad_50 (22 settled outcomes), so the ad_51 reference is unnecessary and slightly muddled.; The rationale states the scope cap of $125.00 is 'fully used, so no further room exists there' — supported by cap_room_after_allocation_usd 0.0, but it conflates the scope cap with the ad cap; the ad_51 $62.00 ad-cap room is correctly noted as moot.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_408: +$125 (stopped by budget); $0 left; ad_51@scope_408: no room (budget exhausted)

### case_178: PASS

- Decision: ad_46@scope_744; $0 of $120 unallocated; 4 options evaluated.
- Judge: 3/5 (Rationale says the West Coast scope is ineligible, but the excluded options are ad_46@scope_745 and ad_47@scope_745, both Northeast with zero scope spend cap; scope_746 is the West Coast scope and is not among the excluded options listed.; Rationale claims 'the higher-CTR placements convert far fewer submissions into confirmed downloads' — ad_47@scope_745 has higher CTR (4.65%) and a higher confirmed/submitted share (19.58%) than ad_46@scope_744 (2.51%, 26.98%), so the blanket claim is not supported; only ad_46@scope_745 (5.69% CTR, 5.63% share) fits it.)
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
- Judge: 4/5 (Creative recommendation for ad_54's image quotes specific on-image text ('$884K spent this week', 'Claude Opus 4.6 / $598,400', '984M / Total tokens consumed') that is not present in the provided evidence; the image content is asserted rather than supported by the facts.; The comparison's held-fixed 'Media (same AI cost-ownership image)' and the claim that the image 'already visualizes per-team and per-project cost ownership' are not supported by the evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_54@scope_307: +$60 (stopped by ad cap); $136 left; ad_55@scope_308: +$73 (stopped by scope room); $63 left
- Step: excluded: ad_55@scope_307 (qualified_demo_no_show_rate 23.33% misses the <= 20% limit)

### case_183: PASS

- Decision: ad_50@scope_749; $0 of $125 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says the Midwest scope is ineligible, which is supported (scope_751 eligible=0), but it does not mention that ad_51@scope_750 has the best raw efficiency ($3.89 cost per outcome, 25.72 per $100, $5.69 net per dollar) yet is excluded solely by the $0.00 scope cap; the plan's comparison only cites the other Northeast ad, so the 'most efficient' framing is slightly incomplete.; The rationale states the other Northeast ad 'was not funded because the budget was exhausted' — the budget was fully allocated to ad_50, which is accurate, but the plan does not note that ad_51@scope_749 was fundable and had $125.00 cap room, so the reason is budget allocation rather than ineligibility; wording is acceptable but could be clearer.)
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
- Judge: 3/5 (The rationale claims Gong cha Vietnam's creative is in Vietnamese while the eligible placement is en-US, but no evidence in the facts states the peer creative's language; this is unsupported.; The rationale says the matcha ad keeps $135 of cap room unused 'only because the budget is exhausted' — the facts show ad_101 has cap_room_after_allocation_usd 135.0 and was simply not funded; the causal claim is unsupported.)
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
- Judge: 4/5 (The second creative recommendation (CTA timing / end card, source video-segment_563) is not a single proposed change and is not the follow-up test the question asked for; it also risks touching the CTA/end card the client said to keep fixed, and it is not framed as the one edit to test.; The proposed A/B test's 'varied' element (moving the side-profile shot to the opening) is a reasonable single edit, but the plan also lists a second creative recommendation, so the 'single creative edit' requirement is muddied.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_201@scope_1161: +$150 (stopped by budget); $0 left
- Step: excluded: ad_200@scope_1161 (not allowed: ad-limit_825 placement rule not met)

### case_193: PASS

- Decision: ad_102@scope_1164; $0 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (The creative recommendation's reason cites the funded ad's $3.92 cost per fulfilled order and 4.35% cancellation rate as justification for a product-lineup change, but no comparison isolating the product lineup was run, so crediting that element is weakly supported.; The second creative recommendation (adding a CTA) is not drawn from the peer creative and its reason notes the peer is also a no-CTA image, so it does not fulfill the 'one idea from the peer creative' request and adds an unsupported extra recommendation.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_102@scope_1164: +$135 (stopped by budget); $0 left; ad_101@scope_1164: no room (budget exhausted)

### case_195: PASS

- Decision: ad_127@scope_1390, ad_128@scope_1391; $10 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_128 claims the Midwest ad 'already leads with one flavor' and describes a reference shot (hand with black-and-nude nails holding a Hershey's Salted Caramel Creme bar in front of a blurred moving train, then the Affogato bar) that is not present in the provided facts; the creative detail and the 'leads with one flavor' premise are unsupported.; Creative recommendation for ad_127 describes specific timestamps and end-card framing (00:11.6–00:15.0, two hands holding both bars) not supported by the evidence provided.)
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
- Judge: 4/5 (The rationale says the deck's credit to one creative is unsupported and cites the California Quick Share video's own retained orders as 128 vs 224 credited; the evidence supports the 128 figure and the 57.14% share, but the plan does not explicitly state which version the deck credited, so the refutation is somewhat vague.; The rationale states 'both approved markets are at their spend caps' as the reason for leaving $45 unallocated; this is consistent with cap_room_after_allocation_usd of 0.0 for both funded placements, but the phrasing conflates market caps with placement caps (the caps are per ad/scope, not per market).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_41@scope_760: +$80 (stopped by scope room); $80 left; ad_42@scope_760: no room (scope room exhausted); ad_42@scope_761: +$35 (stopped by scope room); $45 left

### case_202: PASS

- Decision: ad_09@scope_421; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states the ad 'uses the full $125 cap for that placement' — the scope cap is $125 and cap_room_after_allocation is $0, so this is supported, but the phrasing conflates the client budget with the placement cap; minor.; The rationale says '520 featured units were ordered but 105 net fulfilled, a 20.19% share' — the 20.19% figure is the net_fulfilled/featured_units_ordered share, but the 520 denominator is the secondary cohort denominator, not stated as featured units ordered; the linkage of 520 to 'featured units ordered' is not directly supported by the evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_09@scope_421: +$125 (stopped by budget); $0 left; ad_11@scope_421: no room (budget exhausted)

### case_205: PASS

- Decision: ad_63@scope_1392, ad_64@scope_1393; $0 of $140 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendations go beyond what the evidence supports: the plan asserts the area A copy 'only invites people to explore the format' and that the area B image 'carries a prize claim instead' of first-session language, but no comparison isolating those elements was run, so crediting copy/image as the driver of performance is not supported.; The new-creative-brief recommendation claims the funded area A creative 'has no visible CTA on the image,' which is not established by the provided facts.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 5, 'get_delivery': 3, 'get_video_segments': 2}
- Step: allocation: ad_63@scope_1392: +$85 (stopped by ad cap); $55 left; ad_64@scope_1393: +$55 (stopped by budget); $0 left
- Step: excluded: ad_164@scope_1392 (install_eligibility_rejection_rate 9.57% misses the <= 5% limit)

### case_207: WARN

- Decision: ad_131@scope_1394, ad_132@scope_1395; $15 of $120 unallocated; 2 options evaluated.
- Judge: 2/5 (Rationale misstates the shared cap: it says the $105 is 'the full shared cap' and that the New York ad 'stops at the shared cap,' but the question states the shared cap covers ad_131 and ad_132 together and was $105 effective 2026-08-24; the $105 is the combined cap, not a per-ad cap, and the plan's framing is inconsistent with the stated shared-cap structure.; Rationale says 'the New York placement is the one with cap room left ($15)' — computed cap_room_after_allocation_usd for ad_132 is 15.0, but this is presented as shared-cap room; the $15 unallocated is the budget remainder, and the claim conflates the two.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_131@scope_1394: +$70 (stopped by ad cap); $50 left; ad_132@scope_1395: +$35 (stopped by shared cap ad_131+ad_132); $15 left

### case_208: PASS

- Decision: ad_28@scope_766; $0 of $145 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale calls ad_28@scope_766 'the most efficient qualified option,' but ad_29@scope_767 has a lower cost per outcome ($4.73 vs $5.58) and higher outcomes per $100 (21.16 vs 17.91); it is excluded only by its zero spend cap, so the efficiency claim should be qualified as 'among fundable options.'; The rationale says 'Houston is ineligible' — supported by scope_768 eligible=0, but the plan does not explicitly note that the two scope_767 placements are excluded by a $0.00 cap (it does mention the second placement's cap, which is fine).)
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
- Judge: 2/5 (Creative recommendations are given for ad_135 and ad_136, but the account note only permits a follow-up creative test for ad_135 when its cohort has a settled count of zero; the analyst correctly says that condition is not met, yet still proposes a creative revision for ad_135, contradicting the stated rule.; The ad_135 creative recommendation cites specific timestamps (00:00.0–00:03.2, product at 00:24.9) and ad_136 end-card details (00:23.4–00:26.4, CURSOR wordmark, no CTA) that are not present in the provided facts, so these creative claims are unsupported.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The rationale states 'each reversed order would remove $42.00' — this figure is not present in the provided facts or computed values, so it is unsupported.; The rationale says the Massachusetts video 'takes the full $35 scope cap' and that 'both approved markets are at their spend caps' — the $35 is the scope cap for scope_773, which is consistent, but the framing that both markets are at caps is only true for the funded options; ad_124@scope_772 still has $77 of New York room unfunded, so the claim that remaining $43 stays unallocated 'because both approved markets are at their spend caps' is imprecise (New York room exists but was deliberately not used).)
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
- Judge: 4/5 (The rationale states the funded ad 'converts 11.86% of starts' and calls this the funnel step that matters, but the evidence labels this as the event share 'first_paid_delivered_eligible_app_order / first_app_order_started' — the analyst frames it as a conversion rate without that label being explicitly given; the number itself (11.86%) is supported.; The rationale says the funded ad 'could absorb 44 more failures before breaching it (7.78% if one more lands)' — both figures match computed headroom, so supported, but the phrasing 'absorb 44 more failures' slightly conflates additional events tolerated with failures; minor wording imprecision.)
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
- Judge: 3/5 (The rationale claims 'The usable lift is the whole observed gap between the two arms' — this is unsupported: the arms differ in which footage played (whole edits), so the gap cannot be attributed to a single element and cannot be fully credited as usable lift; the plan itself later concedes the arms differ in footage, contradicting the 'whole observed gap' claim.; The creative recommendation to change the Quick Share demo shot cites video-segment_520 (00:09.1–00:10.8) as the 'strongest CTA pull,' but the highest cta_per_100_starts in that delivery is 0.79 at 00:10.8–00:12 (video-segment_521), not 0.77 at 00:09.1–00:10.8; the 'strongest' framing is inaccurate.)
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
- Judge: 2/5 (The plan says the West Coast ad (ad_140) 'stops at the shared $115 cap that covers both ads together,' but the shared cap is $115 total across ad_139 and ad_140, and the $75 + $40 = $115 allocation already equals it; the $15 held back is unallocated, not blocked by ad_140's own cap. The stated reason for the $15 holdback is misattributed.; The plan claims the funded pair's failure rate is '9.09% (95 of 1,045)' — computed gives 95 of 1045 and 9.09%, so this is supported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2}
- Step: allocation: ad_139@scope_1396: +$75 (stopped by ad cap); $55 left; ad_140@scope_1397: +$40 (stopped by shared cap ad_139+ad_140); $15 left

### case_222: PASS

- Decision: ad_50@scope_171; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale states the Northeast placement has "$125 of cap room left after this booking," but computed cap_room_after_allocation_usd for the funded option is 0.0 (the $125 cap is fully consumed); the $125 figure belongs to the unfunded ad_159 option.; Rationale says the added-opening-line version "looks stronger on paper" and the comparison finding attributes the difference to the added opening line, but the pending secondary rate means the comparison is not fully settled; the causal attribution to the creative element is only weakly supported since the secondary outcome is unresolved.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_50@scope_171: +$125 (stopped by budget); $0 left
- Step: excluded: ad_159@scope_171 (late_gift_delivery_rate pending at the cutoff)

### case_224: PASS

- Decision: ad_97@scope_1398, ad_98@scope_1399; $10 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_98 (Texas) proposes keeping the image and pairing it with an earlier first-order cue, but the cue-timing test is scoped to ad_97 (Colorado); applying the cue change to ad_98 is not supported by the evidence and would not isolate cue position on the tested creative.; The new-creative-brief recommendation (ad_variant_id null) introduces a purpose-built variant that changes imagery and copy together, which would not isolate cue position alone, weakening the stated reason that it 'isolates cue position from the existing retro-room and studio imagery.')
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
- Judge: 3/5 (Creative recommendation for ad_198 cites on-screen text 'One schedule the whole team can see' over a 'Damson & Rye' schedule with named crew (Maya Chen, Leo Ramos, Sam Whitfield, Priya Nair) — none of these details appear in the provided evidence; the gate only confirms a populated schedule dashboard with crew members and shift/attendance details.; The proposed follow-up A/B test varies 'whether the played window includes the populated weekly shift schedule or stops at the typed prompt' — but the prompt-only edit (ad_199) is not fundable (ad-limit_813 not met), so proposing it as a test arm conflicts with the placement rule; the question asked for a follow-up test on the rollout-ready (eligible) creative, not the ineligible one.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_video_segments': 4, 'get_delivery': 2}
- Step: allocation: ad_198@scope_1174: booked the complete $145 block (ad-limit_814); projected 7 outcomes
- Step: excluded: ad_199@scope_1174 (not allowed: ad-limit_813 placement rule not met)

### case_229: PASS

- Decision: ad_21@scope_1177; $0 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (The creative recommendation for ad_21 cites a Lindt on-image text quote ("Chocolate Gifts, Delivered to your Door") and claims the peer shows wrapped gifts and delivery to the door; the delivery_2096 record contains no such on-image text or creative detail, so this is unsupported/invented.; The second creative recommendation cites ad_21 video timing details (CTA visible 00:01–00:04.5, closing shutter, postal-worker sign moment) that are not present in the provided facts, so those claims are unsupported.)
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
- Judge: 3/5 (No explicit answer to whether the next creative should be revised beyond the image-vs-copy framing; the 'what should happen to the test' is only partly addressed (ad_102 follow-up deferred, but no clear disposition of the current test/cohort); Creative recommendation for ad_101 proposes adding a CTA and claims the missing CTA is 'the clearest untested gap', but no comparison changed that element alone, so crediting the CTA as a gap is weakly supported; The ad_102 image recommendation attributes ad_101's confirmed $10.01 cost per outcome to the two-cup image, but the two ads differ in more than the image (different drinks/offers), so crediting the image alone is unsupported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 3, 'get_delivery': 2, 'get_video_segments': 2, 'calc': 1}
- Step: allocation: ad_101@scope_440: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_102@scope_440 (primary result pending at the cutoff)

### case_233: PASS

- Decision: ad_28@scope_301, ad_29@scope_302; $44 of $215 unallocated; 3 options evaluated.
- Judge: 4/5 (The plan does not explicitly restate the success definition (four distinct lines active and ports complete within seven days of the ad click) as the qualification criterion for the proposed earlier-qualification test.; The rationale says the Dallas–Fort Worth ad is 'the stronger performer at $3.58 per qualifying household' while Houston is $4.43; this is supported, but the plan does not note that the excluded ad_29@scope_301 had a lower cost per outcome ($2.82) yet was correctly excluded on the secondary limit — it does mention this, so no error.; Minor: the comparison's held-fixed list includes 'Spend per arm ($32 of media)' as fixed, but the test is not affordable at $32 per arm ($22 affordable), so listing it as held-fixed is slightly inconsistent with the budget finding.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_301: +$96 (stopped by ad cap); $119 left; ad_29@scope_302: +$75 (stopped by scope room); $44 left
- Step: excluded: ad_29@scope_301 (number_transfer_failure_rate 13.11% misses the <= 10% limit)

### case_234: PASS

- Decision: ad_114@scope_788; $0 of $145 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says the same ad in the zero-cap Northeast scope (ad_114@scope_787) is unfundable, which is correct, but it also says 'the other ad in the funded scope' is unfundable — ad_113@scope_788 is actually fundable (fundable: true, cap room $145); it is simply not selected. This is a minor mischaracterization.; The rationale attributes efficiency to 'the ad creative, not the placement' by comparing ad_114 vs ad_113 within scope_788; this is a valid same-scope comparison, but the claim that creative drives efficiency is somewhat strong given the comparison also differs in audience/creative mix — still, the element changed is the ad variant within the same scope, so it is acceptable.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_114@scope_788: +$145 (stopped by budget); $0 left; ad_113@scope_788: no room (budget exhausted)
- Step: excluded: ad_113@scope_787 (zero scope spend cap); ad_114@scope_787 (zero scope spend cap)

### case_235: PASS

- Decision: ad_55@scope_442; $65 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what should happen to the test beyond holding ad_54 (e.g., whether to continue/expand the funded ad_55 line or keep the test running), though the ad_54 follow-up condition is correctly addressed; Creative recommendation for ad_54's headline/dashboard scene credits the funded ad's change-and-cause framing for a 3.09% vs 2.19% CTR difference, but CTR is not the success event and the two ads differ in multiple elements (headline, dashboard scene, CTA), so attributing the CTR gap to framing alone is not a clean single-element comparison; The new creative brief recommendation is built on combining elements from the funded ad; it is a reasonable proposal but its 'proven' framing claim rests on the same non-isolated CTR comparison)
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
- Judge: 4/5 (The rationale says ad_98 'has no room once the budget is used' — but the $130 goes entirely to ad_97, so ad_98's $65 cap room is untouched; the stated reason for excluding ad_98 is muddled, though the exclusion itself is defensible (higher cost per outcome, $10.92 vs $6.01).; The rationale does not explicitly restate the 9-outcome gate's implication for ad_98 (11 confirmed outcomes would clear the gate), leaving the gate discussion only about ad_97.)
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
- Judge: 4/5 (The rationale states the two arms differ in 'advertised PDF edition and destination,' but the evidence only documents the edition/cover difference (general vs Financial Services); no destination difference is shown in the facts, so that part of the 'what changed' claim is weakly supported.; The creative recommendation cites headline/subheadline copy ('A faster way to tame API sprawl.' / 'Platform engineering tips for a growing API footprint.') and CTA text ('Read the guide' / 'Download') that do not appear in the provided evidence, so those quoted lines are unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_211@scope_1186: +$140 (stopped by budget); $0 left
- Step: excluded: ad_210@scope_1186 (not allowed: ad-limit_880 placement rule not met)

### case_242: PASS

- Decision: ad_97@scope_1188; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The visual creative recommendation states the media file is the early-access version and should be kept visible, but the rationale itself concedes the visual cannot be verified from the supplied ad records; the gate evidence only cites the filename, so the visual claim is weakly supported.; The rationale says ad_97 is 'the only existing ad that passes the placement review' — supported by gates, but ad_98 is excluded for the placement rule, not for performance, which is correctly noted; minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_97@scope_1188: +$130 (stopped by budget); $0 left
- Step: excluded: ad_98@scope_1188 (not allowed: question placement rule not met)

### case_243: PASS

- Decision: ad_123@scope_447; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale states ad_123 is 'the only fundable placement' and that 'no further spend can go to either ad in this scope,' but ad_124@scope_447 is fundable with $155 of cap room; only ad_123's cap is filled, so the 'either ad' claim is inaccurate.; Rationale says 'the Massachusetts scope is not eligible' — supported by eligible=0, but the phrasing 'nothing is booked there' is fine; minor.)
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
- Judge: 3/5 (The proposed follow-up A/B test varies the CTA ("Open the starter exercise" vs "Sign Up"), but the question requires keeping the currently approved CTA fixed except for the single proposed change; the plan's own creative recommendation also proposes a CTA change, so the 'held_fixed' list including CTA is internally inconsistent with the varied element.; The creative recommendation to 'extend the CTA overlay into the closing segment' is a second creative change beyond the single proposed change and is not supported as a testable change; the retention/CTA figures cited (88.7%, 0.61) are supported but the recommendation to alter the close is not tied to a controlled comparison.)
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
- Judge: 3/5 (No follow-up A/B test on the rollout-ready creative was proposed (the creative_recommendations only say 'keep' existing elements; none proposes a single change with the approved cue, audience, placement, offer, destination, and CTA held fixed); The creative recommendations cite image details not present in the evidence (e.g., 'smiling woman in a green knit sweater in a car', 'Pickup time', '3–6 mins', '11:10-11:15', 'Coffee break?' overlay) — these are not in the provided JSON and are unsupported; The pickup-time selector recommendation cites ad-limit_767, which is superseded, and the referenced shot window 00:04.0–00:07.0 lies outside the played window 00:00–00:03.9, so it cannot be part of the live cut)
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
- Judge: 4/5 (The creative recommendation about the video end card (00:11.6–00:15.0, on-screen CTA cue, both flavors named) is not supported by any evidence in the provided facts; the media asset was held fixed, so no creative detail about the end card or CTA visibility is verifiable.; The claim that the test was 'reported on 2026-05-01' is not present in the provided facts; only the delivery date 2026-04-22 and as_of 2026-05-08 are given.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_video_segments': 2}
- Step: allocation: ad_183@scope_235: +$160 (stopped by budget); $0 left; ad_127@scope_235: no room (budget exhausted)

### case_253: PASS

- Decision: ad_67@scope_453; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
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
- Judge: 4/5 (Minor imprecision: the rationale says the other two scopes are 'ineligible' and that ad_58 'keeps $135 of cap room,' but the evidence shows ad_58 is fundable with cap_room_after_allocation_usd 135.0; the ineligibility applies to scopes 797 and 799, not to ad_58, so the wording conflates scope eligibility with the ad option's fundability.; The rationale states the funded ad 'could absorb 6 more failure events before failing (10.19% if one more lands)' — this matches computed secondary_headroom, but the same 6-event headroom also applies to ad_58, so it is not a differentiator; presenting it as a win is slightly misleading though not factually wrong.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_61@scope_798: +$135 (stopped by budget); $0 left; ad_58@scope_798: no room (budget exhausted)

### case_256: WARN

- Decision: ad_86@scope_800, ad_86@scope_801; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale mislabels the creative: ad_86 is described as the 'home-goods version' and ad_85 as the 'clothing version', but the scope audience is 'New app shoppers who saved an eligible clothing item' and no evidence distinguishes the variants by product category.; The rationale claims 'Pune's scope cap is $35' and that 'both markets are at their spend caps' as the reason for leaving $25 unallocated; the limits list only shows caps for ad_86@scope_800 and ad_85@scope_800 (both $60), and the $35 figure is the allocation, not a stated cap. The unallocated $25 is not supported by a cap constraint.)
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
- Judge: 3/5 (The client asked which creative version to fund and comparisons were requested (computed.wants.comparisons = true), but the comparisons list is empty — no explicit comparison of ad_108 vs ad_107 is presented as a comparison finding.; Rationale states '$35 left unallocated because every approved market is at its spend cap' — this is consistent with cap_room_after_allocation_usd = 0.0 for both funded options, so supported.; Rationale says 'each market can absorb 6 more events before failing' — supported for ad_108 (additional_events_before_fail = 6), but the ad_107 cohort tolerates 7; the statement is scoped to funded markets so acceptable.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_108@scope_802: +$70 (stopped by scope room); $70 left; ad_107@scope_802: no room (scope room exhausted); ad_108@scope_803: +$35 (stopped by scope room); $35 left

### case_260: PASS

- Decision: ad_47@scope_457; $60 of $120 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what should happen to the test (e.g., whether to continue, pause, or hold the ad_46 test pending the 2026-08-23 report) beyond the follow-up-test condition; Creative recommendation for ad_46 proposes changing the CTA to "Download" and cites ad_47's confirmed $5.29 as justification, but this is a cross-ad comparison where multiple elements differ (creative, cohort, CTA), so crediting the CTA specifically is not supported by a single-element comparison; The proposed comparison lists 'spend per arm' as held fixed but no per-arm spend is specified or supported)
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
- Judge: 2/5 (No explicit dollar figure for how much can go into next week's budget (the answer is $0, since the shared $140 cap is fully allocated); Claims the US ad's scope cap is $115 — computed shows scope_cap 115.0, but the plan states it as a fact without noting it is not the binding constraint; minor, but the $115 figure is supported. The real error: the rationale says 'The US ad has 3.4 points of room and can absorb 8 more failed deliveries' — supported. However it states 'Canada has 2.32 points and 6 more events' — supported.; The rationale asserts the US ad is 'stopped by its own $80 cap (ad-limit_526), not by the shared cap' — this is a reasonable inference but the shared cap is also fully used, so the framing is muddled; not clearly wrong.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_24@scope_1400: +$80 (stopped by ad cap); $60 left; ad_25@scope_1401: +$60 (stopped by budget); $0 left

### case_265: PASS

- Decision: ad_33@scope_808, ad_34@scope_809; $40 of $150 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says 'both approved markets are at their caps' as the reason for leaving $40 unallocated, but the Delhi NCR scope cap is $35 and only $35 is allocated there (cap_room_after_allocation_usd 0.0), while Mumbai's $75 scope cap is fully used by ad_33; the statement is broadly consistent with the caps but conflates scope caps with ad-level approval, and ad_34@scope_808 has $75 cap room yet is unfunded — the rationale attributes this to the Mumbai scope cap being used by ad_33, which is accurate, but the 'both markets at caps' phrasing is imprecise since Delhi's cap is $35 not a market-wide cap.; The rationale states the deck's credit to one creative 'cannot be verified because no comparison rows are in the pack' — this is acceptable, but the client asked which version to fund; the plan does answer (ad_33 in Mumbai, ad_34 in Delhi NCR) without over-claiming creative credit, which is correct given wants.comparisons is false.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_808: +$75 (stopped by scope room); $75 left; ad_34@scope_808: no room (scope room exhausted); ad_34@scope_809: +$35 (stopped by scope room); $40 left

### case_266: WARN

- Decision: ad_54@scope_810, ad_55@scope_811; $30 of $130 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale misattributes the deck's credit: it says the 52 outcomes belong to the ad_55 record, but 52 qualifying outcomes are ad_54@scope_810's count; ad_55@scope_810 has 28 outcomes and the deck-credit share for ad_55 is 53.85% of planning_deck_credited_outcomes, not 52.; It claims ad_55 has 'no room left in the Northeast after ad_54 fills the $65 scope cap,' but the limit ad-limit_241 gives ad_55 its own $65 cap on scope_810, and computed shows ad_55@scope_810 cap_room_after_allocation_usd of 65.0 — so the stated reason for not funding it there is unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_810: +$65 (stopped by scope room); $65 left; ad_55@scope_810: no room (scope room exhausted); ad_55@scope_811: +$35 (stopped by scope room); $30 left

### case_267: PASS

- Decision: ad_47@scope_1194; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The fourth creative recommendation (image scene and framing) proposes a full new creative brief with a headline, copy, and CTA, and draws on ad_46's peer scene; this goes beyond the client's question about keeping the approved message visible and showing the audience more explicitly, and the peer ad is correctly labeled inspiration only but the scope is broader than requested.; The third and fourth creative recommendations have ad_variant_id null while citing source_id ad_47/ad_46; the audience-explicitness recommendation is reasonable but the empty-aisle image detail is not present in the provided facts (no image description is given in the evidence), so the claim that the funded ad's image is an empty data center aisle is unsupported by the JSON.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_47@scope_1194: +$120 (stopped by budget); $0 left
- Step: excluded: ad_46@scope_1194 (not allowed: question placement rule not met)

### case_268: PASS

- Decision: ad_202@scope_1196; $0 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (A single proposed follow-up A/B test on the rollout-ready creative is not clearly specified as one test with a defined single change and fixed elements; Creative recommendation cites '44 clicks' for segment 00:03.8–00:05.2; the data only gives 0.84 CTA per 100 starts and 78.48% retention, so the click count is unsupported; The new-creative-brief recommendation cites ad-limit_827 (a superseded limit) as its source and describes the superseded spec as requiring the Highlights draft; the in-force handoff (ad-limit_831) requires the setup dialog, so the 'both specs' framing is weakly supported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 2, 'get_delivery': 2, 'get_video_segments': 4}
- Step: allocation: ad_202@scope_1196: +$130 (stopped by budget); $0 left
- Step: excluded: ad_203@scope_1196 (not allowed: ad-limit_832 placement rule not met)

### case_270: PASS

- Decision: ad_102@scope_812; $0 of $135 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says the $7.04 option 'sits in the zero-cap placement and cannot be funded' — correct — but it also implies the funded ad is the most efficient overall; the $7.04 option (ad_101@scope_813) is actually cheaper per outcome but is unfundable, which the plan does acknowledge, so this is a minor clarity point rather than an error.; The rationale describes ad_102 as 'the Los Angeles Facebook feed ad for the Da Hong Pao tiramisu tea' — the 'Da Hong Pao' product name is not present in the provided facts; only the featured tiramisu drink is referenced.)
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
- Judge: 4/5 (Minor imprecision: the rationale says delivery_2128 'sits in a scope that is not eligible,' but the extract's comparability shows in_case_scope true and scope_eligible 0; the not-usable conclusion is still correct on the incomplete-window and different-success-event grounds.; The rationale states the funded ad has '288 qualifying outcomes from 720 placed orders (40.0%)'; 40.0% is the retained/placed share and 720 is the secondary denominator, not the placed-order count, so the phrasing conflates two cohorts though the underlying figures are supported.)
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
- Judge: 4/5 (Rationale says 'full $130 of available Greater London budget' but total budget is $155 with $25 unallocated; the $130 is the scope cap, not the full available budget — wording is slightly misleading though the cap explanation follows.; Creative recommendation for ad_76 'Setting and scene' proposes adding a working owner to the current London ad's scene, but the reason attributes the ad's performance to the scene; the comparison changed more than one element (adding a person), so crediting the outdoor setting as proven is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 8}
- Step: allocation: ad_76@scope_257: +$130 (stopped by scope room); $25 left
- Step: excluded: ad_75@scope_257 (dealer_no_show_rate 33.33% misses the <= 18% limit)

### case_276: PASS

- Decision: ad_46@scope_1204; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4}
- Step: allocation: ad_46@scope_1204: +$120 (stopped by budget); $0 left
- Step: excluded: ad_47@scope_1204 (not allowed: question placement rule not met)

### case_277: PASS

- Decision: ad_139@scope_1207; $0 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (Rationale calls ad_139 'the only eligible placement', but the facts show ad_140@scope_1207 is also fundable/eligible; ad_139 is the only funded placement, not the only eligible one.; Rationale describes ad_139 as the 'Northeast Facebook ad' and ad_140 as 'the second Northeast ad' — supported by scope region, but the 'only eligible placement' framing is the inaccurate part.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_139@scope_1207: +$130 (stopped by budget); $0 left; ad_140@scope_1207: no room (budget exhausted)

### case_281: PASS

- Decision: ad_136@scope_469; $63 of $125 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of what should happen to the test beyond the ad_135 follow-up (e.g., whether to continue, pause, or hold the current ad_136 line); Creative recommendation #1 claims ad_136 'leads with the starter repository and the test check' — the evidence only shows ad_136's CTA copy, not its opening scene, so the opening-scene comparison is not supported; Creative recommendation #2 attributes ad_135's zero qualifying reviews to its CTA wording, but the only varied element between the cited ads is not isolated; the 12.79% figure is a share of starter review opens, not a CTA effect)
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
- Judge: 4/5 (The client asked for one idea from the peer creative; the plan gives two creative recommendations (opening hook and CTA), exceeding the request.; The second creative recommendation cites source_id ad_41 (the client's own ad) rather than the peer creative ad_44, and its 'reason' relies on an observation about the client video (no visible CTA) that is not in the provided evidence.)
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
- Judge: 4/5 (Minor imprecision: the rationale says the other Northeast placement is 'capped at $0' and the West Coast placement is 'ineligible', but the $0 cap applies to scope_821 (which hosts both ad_135 and ad_136), and the funded ad_136@scope_822 sits in the same Northeast scope_822 as ad_135@scope_822; the phrasing conflates scope-level caps with ad-level eligibility, though the underlying facts (scope_821 max_spend 0, scope_823 eligible 0) are correct.; The rationale's comparison of $3.11 vs $6.78 is framed as 'the other ad in the same placement' — both are in scope_822, so this is accurate, but the earlier sentence calling scope_821 'the other Northeast placement' is loose since scope_821 and scope_822 share the same region/audience/platform description.)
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
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_128@scope_475: booked the complete $160 block (ad-limit_763); projected 36 outcomes

### case_293: WARN

- Decision: ad_12@scope_292, ad_13@scope_291; $0 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The plan books Seattle video + Boston text ($120, 20 outcomes) but the two-market bundle yields 17 outcomes for $100 and the standalone Seattle video alone projects 12 outcomes; the plan's own numbers show the chosen pair at 20 outcomes, which is the max, but the rationale's rejection of Seattle video alone as '15.00% misses the limit' is correct yet the plan never states the bundle is dominated — acceptable. However the plan claims the funded pair's combined projected rate is 4/40 = 10.00% 'just meets' the limit; the question specifies the account-wide 10% rate and combined projected uninstall/install counts: 4/40 = 10.00% meets <=10%, so that is supported.; The plan states 'Seattle video alone was rejected because its projected 3/20 = 15.00% misses the limit' — supported by block_forecast (3/20, 15.0%).)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The claim that the other New York ad 'had no room because the budget was exhausted' is misleading: ad_05@scope_828 has cap_room_after_allocation_usd of 120.0 and is fundable; it was simply not chosen because of its higher cost per outcome.; The Chicago scope is correctly noted as ineligible, but scope_829 (also New York, ineligible) is not mentioned; minor omission, not an error.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_828: +$120 (stopped by budget); $0 left; ad_05@scope_828: no room (budget exhausted)

### case_296: PASS

- Decision: ad_124@scope_1402; $0 of $155 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_124@scope_1402: +$155 (stopped by budget); $0 left; ad_123@scope_1402: no room (budget exhausted)

### case_297: WARN

- Decision: ad_127@scope_831; $0 of $160 unallocated; 4 options evaluated.
- Judge: 2/5 (The rationale says the Midwest scope is ineligible, but the only ineligible scope in the facts is scope_833 (Midwest, eligible=0); the excluded options are scope_832 (Northeast, zero spend cap), so calling the Midwest scope ineligible is not the reason the other options were excluded and mislabels the geography of the excluded scope.; The rationale says ad_128@scope_831 is held back because 'the budget is exhausted,' but the facts show it is fundable with $160 cap room; the actual reason ad_127@scope_831 is chosen is its lower cost per outcome, not budget exhaustion.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The second creative recommendation cites source_id delivery_2156, which is not among the referenced deliveries; only delivery_2159 (ad_110) is provided, so the '00:05.8–00:13.5' segment and buy.stripe.com detail are unsupported by the evidence.; The peer idea is attributed to Square's 'Easy to set up. Ready to sell.' framing (ad_110), but delivery_2159's reported events are engagement_interaction and verified_first_merchant_payment; the specific creative copy is not evidenced in the provided extract.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_107@scope_1223: +$140 (stopped by budget); $0 left; ad_108@scope_1223: no room (budget exhausted)

### case_302: PASS

- Decision: ad_117@scope_229; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (The comparison finding states the edited arm's return-rate denominator is 721, but no such figure appears in the provided facts (the pending secondary has null numerator/denominator); this is an unsupported number.; The comparison finding says the pending result 'could change this if it lands at or under 10%' — a reasonable conditional, but the denominator 721 is invented and should be removed.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_229: +$150 (stopped by budget); $0 left
- Step: excluded: ad_181@scope_229 (eligible_soundgear_clips_return_rate pending at the cutoff)

### case_303: PASS

- Decision: ad_33@scope_1225; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative recommendation for the position-8 color-choice card cites a reference ('Three smartphones in dark navy blue, burgundy/dark red, and matte black leatherette cases on a round coral-red pedestal table') that does not appear in the gate evidence; the gate only references Image 01 and Image 03, so this card detail is unsupported.; The rationale states 'Delhi NCR is ineligible, so no money goes there' — supported by scopes (eligible:0), acceptable, but not tied to a stated client rule; minor.)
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
- Judge: 4/5 (Minor: the rationale calls ad_63 the 'Battle Royale creative' and specifies 'Facebook feed placement' — the platform/channel (Facebook, facebook_feed) is supported by the scope, but the 'Battle Royale creative' label is not present in the provided facts.; Minor: the rationale says delivery_2172 'sits in an ineligible scope' — the extract shows scope_eligible 0 and usable_as 'not usable', which supports non-usability, but the phrasing conflates scope eligibility with the benchmark verdict; the core conclusion (not usable as a benchmark) is correct.)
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
- Judge: 5/5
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
- Judge: 4/5 (The third creative recommendation (new creative brief) asserts that 'both funded videos already use this app-and-bag shot' and describes a specific mint-green phone/green banner/brown bag visual; the evidence only supports the app-and-bag shot for ad_82 (00:02.7–00:04.8), not for ad_81, so the 'both funded videos' claim is unsupported.; The ad_82 creative recommendation's reference '00:02:7–00:04:8' is a malformed rendering of the timestamp; minor.)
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
- Judge: 4/5 (Minor imprecision: the rationale says ad_117 'has a $150 cap,' but the $150 figure is the scope cap (scope_487 max_spend_usd 150.0); the ad-level limit in force (cap 75.0) applies to ad_118, not ad_117. The allocation itself is still within limits.; The rationale states ad_118's '$75 ad limit leaves it unfunded because the budget is exhausted' — the $75 cap is real, but the stated reason (budget exhausted) is a framing choice; the plan is otherwise consistent with the facts.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 1, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_487: +$150 (stopped by budget); $0 left; ad_118@scope_487: no room (budget exhausted)

### case_316: PASS

- Decision: ad_25@scope_843; $0 of $140 unallocated; 3 options evaluated.
- Judge: 3/5 (The credit rule is stated but not tied to the 'eligible person' definition from the scopes (e.g., eligible=1 for scope_843); the 48-hour window and 'first qualifying download per person' are asserted without support in the provided facts; The 48-hour delivery window and 'first qualifying download per person across the campaign' are not supported by any provided fact; The claim that the US ad_24 placement's '$140 cap was already used up by the Canada booking' is inaccurate: ad_24@scope_841 has its own $140 cap with $140 room; the correct reason it wasn't funded is that ad_25@scope_843 has the lower cost per outcome ($2.57 vs $3.59))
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
- Judge: 3/5 (The creative recommendation for ad_38 attributes the 7.45% vs 29.69% completion-rate gap to the CTA ('Shop Now' vs 'Check trade-in value'), but no comparison isolating the CTA alone is provided; the two ads differ in many ways, so crediting the CTA is unsupported.; The ad_37 creative recommendation cites ad_154's 13.4% invalid-estimate rate as evidence about a model-qualification line, but the evidence does not establish that ad_154 contains that line or that the line is the only difference; the causal claim is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_37@scope_1405: +$92 (stopped by ad cap); $63 left; ad_38@scope_1406: +$63 (stopped by budget); $0 left
- Step: excluded: ad_154@scope_1405 (invalid_estimate_rate 13.4% misses the <= 8% limit)

### case_320: PASS

- Decision: ad_117@scope_1407, ad_118@scope_1408; $10 of $150 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_118 ("tighten to a side-profile ear shot so the clip is legible in the first second") is not supported by the evidence: the reason states the video already opens with the product visible at 00:00.0, which contradicts the premise that the clip needs to be made legible in the first second; the reference range 00:33.0–00:34.7 and the 'runner-in-motion opening' detail are not backed by any provided fact.; The new-creative-brief recommendation asserts 'Both funded videos show the ear fit only mid-video,' but the ad_118 reason simultaneously claims the product is visible at 00:00.0 — internally inconsistent and not supported by the facts.)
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
- Judge: 4/5 (The creative recommendations for ad_117 and ad_118 cite specific timestamps (00:06.2, 00:09.6–00:10.7, 00:00.0–00:03.6, 00:31.5–00:32.3) and visual details (purple clip, airport/5K/festival use case, runner-in-motion opening) that are not present in the provided facts; these are unsupported creative claims.; The comparison's held_fixed list (audience, placement, offer, CTA 'Shop now', ad copy, use case, spend per arm) and the 'Ear-fit first shot'/'Current opening shot' arm descriptions are not evidenced in the provided data.)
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
- Judge: 3/5 (The rationale says the deck's credit for ad_23 is overstated at 'only 80 confirmed claims, not the 140 credited,' but the evidence shows 140 confirmed claims belong to ad_21@scope_848; ad_23@scope_848 has 80 confirmed claims and the deck-credit comparison is 57.14% of credited outcomes, so the framing conflates the two variants and is misleading.; The rationale states 'both approved markets are at their caps' as the reason for leaving $33 unallocated, but the caps are per ad/scope (ad_21 and ad_23 each capped at $67 in scope_848, ad_23 capped at $35 in scope_849); the unallocated $33 is not explained by market caps being exhausted, and ad_23@scope_848 still has $67 of cap room.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_21@scope_848: +$67 (stopped by scope room); $68 left; ad_23@scope_848: no room (scope room exhausted); ad_23@scope_849: +$35 (stopped by scope room); $33 left

### case_331: WARN

- Decision: ad_85@scope_1243; $0 of $120 unallocated; 2 options evaluated.
- Judge: 2/5 (Rationale states the delivery-failure rate is '6.25% (14 of 224), 3.75 points under your 10% limit, with room for 8 more failures before it fails (7.14% if one more lands).' The computed headroom gives rate_if_one_more_event_pct = 6.7, not 7.14 (7.14 belongs to ad_86).; Rationale says the home-goods ad 'still has USD 120 of cap room' — computed cap_room_after_allocation_usd for ad_86 is 120.0, so this is supported; however the claim that 'the budget was exhausted by the first pick' is fine. No issue here.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 4}
- Step: allocation: ad_85@scope_1243: +$120 (stopped by budget); $0 left; ad_86@scope_1243: no room (budget exhausted)

### case_332: WARN

- Decision: ad_46@scope_1411, ad_47@scope_1412; $15 of $120 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims the shared cap covering ad_46 and ad_47 together is $105, but the limits list contains no shared cap record; the $105 figure is not supported by the provided limits (ad_46 in-force cap is $70, ad_47 in-force cap is $50).; The rationale states the West Coast ad 'still has $15 of room under its own $50 clearance, but the shared cap blocks it today' — the shared-cap blocker is unsupported, and the $15 room is only consistent with the $35 allocation, not with the claimed $105 shared cap.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_46@scope_1411: +$70 (stopped by ad cap); $50 left; ad_47@scope_1412: +$35 (stopped by shared cap ad_46+ad_47); $15 left

### case_333: PASS

- Decision: ad_71@scope_1414, ad_72@scope_1413; $15 of $150 unallocated; 2 options evaluated.
- Judge: 3/5 (No explicit statement of how many dollars can go into next week's budget (the $150 ad_72 limit effective 2026-05-22 is future and not usable today, so the answer is $0 additional today; the plan only says the $15 stays unallocated without directly answering the 'next week' budget question); The rationale says the shared cap for the two ads together is $135 effective 2026-05-18, but the facts show the $135 figure is the shared cap published/effective 2026-05-18 while the in-force per-ad limits are $85 (ad_72) and $65 (ad_71); the plan conflates the shared cap with per-ad limits and does not reconcile the $135 shared cap against the $85+$65=$150 of in-force ad caps; The creative recommendation for ad_71 asserts the Nashik creative puts a long street address in the 'bottom 24%' — this detail is not supported by any provided evidence)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1413: +$85 (stopped by ad cap); $65 left; ad_71@scope_1414: +$50 (stopped by shared cap ad_71+ad_72); $15 left

### case_334: WARN

- Decision: ad_23@scope_850, ad_23@scope_851; $33 of $135 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the deck credited 182 claims to ad_21 and that only 104 are confirmed. The facts show 182 confirmed outcomes for ad_23@scope_850 and 104 for ad_21@scope_850; the deck-credit attribution to ad_21 is unsupported and contradicts the data.; The rationale says ad_21 'gets nothing because London's $67 placement room is already used up.' The ad_21 limit (ad-limit_280) is a separate $67 cap for ad_21@scope_850, so ad_23's allocation does not consume ad_21's room; the stated reason is unsupported.)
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
- Judge: 4/5 (The credit rule adds a 'within 48 hours of the click' condition that is not supported by the evidence; the question only specifies one download per eligible person when confirmed delivery of the advertised guide is confirmed.; The claim that the added opening line 'drove' the improvement is stated as causal; the comparison varied only that element, so crediting it is defensible, but the rationale's phrasing is slightly stronger than the single A/B test supports.)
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
- Judge: 2/5 (The rationale says the funded ad is 'the only placement with both a spend cap and the best qualified efficiency' — but ad_102@scope_860 also has a spend cap (scope_cap 135, fundable true); the funded ad is best on efficiency, not the only capped placement.; The rationale calls the funded ad 'the matcha tiramisu creative' — no creative/tiramisu flavor detail is supported by the evidence; the success event is a featured tiramisu drink order, not a 'matcha' creative.)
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
- Judge: 4/5 (The comparison's held_fixed list includes 'Placement (Facebook feed)', 'Offer (AT&T unlimited, four lines)', 'CTA', and 'Copy' — these specifics are not present in the provided facts (scopes only give platform/channel/audience/language), so they are weakly supported.; The comparison's varied element is described as 'Qualification threshold: households with fewer than four eligible phones allowed to qualify earlier', which is a reasonable framing of the requested test but the 'Current four-line qualification' arm label is an inference not explicitly stated in the facts.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_299: +$69 (stopped by ad cap); $146 left; ad_29@scope_300: +$75 (stopped by scope room); $71 left
- Step: excluded: ad_29@scope_299 (number_transfer_failure_rate 13.11% misses the <= 10% limit)

### case_353: WARN

- Decision: ad_107@scope_867, ad_108@scope_868; $35 of $140 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims 'no in-force ad limit exists for ad_108 in the East' as the reason the remaining $35 stays unallocated, but the limits list shows ad-limit_291 for ad_108 at scope_867 with cap 70 in force; the computed cap_room_after_allocation_usd for ad_108@scope_867 is 70.0, so the stated justification for leaving $35 unallocated is contradicted by the facts.; The rationale says 'both approved markets are at their spend caps ($70 East, $35 Pacific)' — the Pacific scope cap is 35 and is filled, but the Eastern scope cap is 70 and is filled only by ad_107; the claim that no room exists is misleading given ad_108@scope_867 has 70 of cap room and is fundable.)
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

### case_359: WARN

- Decision: ad_117@scope_1255; $0 of $150 unallocated; 2 options evaluated.
- Judge: 2/5 (Creative recommendation for ad_117 cites a specific timestamp '00:06.2' for when the product appears and a peer 'close-up of the earbud held at the ear' detail; neither is supported by the provided facts (delivery_2203 only gives ctr_pct 1.96 and interaction_rate_pct 3.92, no creative timing or imagery).; Second creative recommendation references 'peer ad_119' and its image detail ('single earbud held close to the ear... brand logo top-left'); ad_119 is not in the provided evidence, so this is invented.)
- Reasons: J judge score 2/5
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
- Judge: 3/5 (Creative recommendation #1 cites an opening shot 'from 00:00.0 to 00:01.1' carrying only the AT&T globe; no such timestamp or shot description appears in the provided facts.; Creative recommendation #2 cites the CTA first appearing at '00:07.0 of a 12-second ad' and on-screen text covering price/disclaimers; these creative details are not in the evidence.)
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
- Judge: 3/5 (The client asked for one idea from the peer creative; the plan gives two creative recommendations, and the second (ad_75 image setting) is not tied to a peer creative element that was actually cited as a comparison finding, so the 'one idea' request is over-delivered rather than cleanly answered; The creative recommendation for ad_76 cites source_id ad_77 and a 'Book Now' CTR of 2.19% vs 1.39%, but the only peer creative in the evidence is ad_78 (delivery_2211); ad_77 and its 'DO MORE. BOOK A 72HR TEST DRIVE.' headline are not in the provided facts, so that reference is unsupported; The ad_76 recommendation attributes a CTR difference to a headline/CTA change, but no comparison isolating that element alone is provided, so crediting the element is unsupported)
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
- Judge: 4/5 (The creative recommendation for ad_33 (keep the multi-colour product image) is not tied to a comparison that changed that element alone, so crediting the image with the strong result is weakly supported; the result reflects the whole ad, not the image alone.; The rationale calls the Mumbai ad 'the stronger buy' at $5.00 per order, but the excluded ad_34@scope_305 had a lower cost per outcome ($3.70); the claim is only true among funded placements and should be qualified as such.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3}
- Step: allocation: ad_33@scope_305: +$88 (stopped by ad cap); $119 left; ad_34@scope_306: +$82 (stopped by scope room); $37 left
- Step: excluded: ad_34@scope_305 (eligible_case_return_rate 12.73% misses the <= 10% limit)

### case_375: PASS

- Decision: ad_113@scope_1415, ad_114@scope_1416; $15 of $145 unallocated; 2 options evaluated.
- Judge: 3/5 (The rationale states the shared cap covering ad_113 and ad_114 together is $130 effective 2026-02-03, but the facts only show separate ad-level limits (ad_113 cap $82, ad_114 cap $63); no shared-cap record of $130 or $153 exists in the limits, so the shared-cap claim is unsupported.; The rationale says the $15 leftover stays unallocated because the shared $130 cap is reached, but the supported reason is that ad_113 is at its $82 ad cap and ad_114 has $15 of ad-cap room yet the total allocation already equals the $145 budget; the stated blocking mechanism is not supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2}
- Step: allocation: ad_113@scope_1415: +$82 (stopped by ad cap); $63 left; ad_114@scope_1416: +$48 (stopped by shared cap ad_113+ad_114); $15 left

### case_376: PASS

- Decision: ad_205@scope_1263; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative recommendation cites CTA engagement '0.50–0.52 clicks per 100 starts across 00:22.5–00:25.8' as evidence the payment-method screen 'carries the strongest CTA engagement'; the segments show 0.50 (00:22.5–00:24.4) and 0.52 (00:24.4–00:25.8), but attributing that engagement to the payment-method screen is a weak inference since no single-element comparison isolates it.; The proposed follow-up test lists 'copy' among held-fixed items while varying 'call-to-action only'; the CTA line is itself copy, so the fixed/varied boundary is slightly ambiguous.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_205@scope_1263: +$140 (stopped by budget); $0 left
- Step: excluded: ad_204@scope_1263 (not allowed: ad-limit_844 placement rule not met)

### case_377: PASS

- Decision: ad_13@scope_1266; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for the pickup-time scheduling shot cites ad_13 (the client's own ad) as its source, not the peer creative; the client asked for one idea from the peer creative, so this second recommendation is off-brief though not factually wrong.; The rationale's claim that the text ad 'still has $130 of cap room' is supported by computed cap_room_after_allocation_usd 130.0, but framing it as available 'if you want to add spend later' is slightly loose given the full budget is already allocated.)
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
- Judge: 3/5 (The follow-up A/B test's single proposed change is not cleanly isolated: the proposed comparison varies 'the opening shot only' but describes adding an on-screen prompt over the existing shot, while the creative recommendation separately proposes a CTA wording test — the 'one change' is muddled and the CTA test is not framed as the single follow-up test.; Creative recommendation cites reference '00:00–00:03.7 laptop shot' and '00:00–00:03.7' — no such timestamp exists in the evidence; the played window is 00:00–00:03 and the laptop shot is 00:00–00:03.; Claims the demo video's 'narration about quickly picking the best result' — no narration content is provided in the facts; unsupported.)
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
- Judge: 4/5 (The third creative recommendation (new creative brief, source_id ad_86) proposes changing both image and copy together, which conflicts with the rule that a creative element is credited only when a comparison changed that element alone; it also cites an on-image text detail ("NIKE") not present in the provided facts.; The creative recommendations for ad_85 and ad_86 propose copy changes that are not tied to a completed comparison isolating that element; the PIN-code test is only proposed, so crediting the copy change as the lever is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_85@scope_1417: +$70 (stopped by ad cap); $50 left; ad_86@scope_1418: +$50 (stopped by budget); $0 left

### case_384: WARN

- Decision: ad_92@scope_1271; $0 of $125 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale says New Balance delivery_2225 reports 'verified in-store footwear sale, 40' — no count of 40 appears in the evidence; the extract only lists events reported (outbound_click, verified_in_store_footwear_sale) with no outcome count.; The rationale says the peer ad has 'a different offer' — the extract does not state the peer's offer, so this is unsupported.)
- Reasons: J judge score 2/5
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
- Judge: 3/5 (No explicit dollar figure stated for how much can go into next week's budget (the answer is $0, since the $140 cap is fully allocated and the $140 cap effective 2026-10-25 is future); The rationale says 'there is no room for next week's budget from this cap' but never states the requested number ($0) plainly; The comparison is proposed but the plan does not explicitly state whether it addresses the draft creative question (it does, by varying the point where test mode is shown relative to the first payment interaction))
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2, 'get_delivery': 2, 'get_ab_test': 2, 'calc': 1}
- Step: allocation: ad_107@scope_1419: +$80 (stopped by ad cap); $60 left; ad_108@scope_1420: +$60 (stopped by budget); $0 left

### case_387: PASS

- Decision: ad_81@scope_892; $0 of $160 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_81@scope_892: +$160 (stopped by budget); $0 left; ad_82@scope_892: no room (budget exhausted)

### case_388: PASS

- Decision: ad_216@scope_1273; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (No explicit timestamp cited for what can go live today (the question asked for a specific timestamp, image detail, or line of copy; the plan cites the English body copy line and the handoff, but no timestamp); The creative recommendation's image reference describes a 'young Black male model in a black two-button Nike polo' — this image detail is not present in the provided evidence (gates reference only copy/CTA; no image description is given), so the specific image detail is unsupported; The rationale says the completed test 'changed presentation only — captions in different languages' and also that it 'does not isolate a single creative element'; this is consistent, but calling the arms 'English-caption' vs 'Telugu-caption' while the gate evidence describes body copy language (not captions) is a slight mischaracterization of what changed)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_216@scope_1273: +$120 (stopped by budget); $0 left
- Step: excluded: ad_217@scope_1273 (not allowed: ad-limit_916 placement rule not met)

### case_389: PASS

- Decision: ad_54@scope_527; $0 of $130 unallocated; 2 options evaluated.
- Judge: 4/5 (The question asks which ad has the lowest cost per attended qualifying demo; the plan states ad_55 is cheaper ($3.29 vs $4.17) but does not explicitly name ad_55 as the lowest-cost candidate, only that the audit gate decides the allocation — the lowest-cost answer is implied but not stated directly.; The rationale says ad_54 'wins' on the primary metric framing while acknowledging ad_55 is cheaper; wording is slightly vague about which ad actually has the lowest cost per outcome.)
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
- Judge: 3/5 (No explicit statement of which served playback windows were actually delivered (both deliveries share 00:04.9–00:10.5, but the plan never names the windows served per delivery); The follow-up A/B test is not framed as a clean single-variable test on the rollout-ready creative — the third recommendation proposes a brand-new 15-second spot (ad_variant_id null) rather than an A/B on ad_221; The creative recommendation cites the 'opening app shot (mint-green phone with Amazon Grocery banner)' and the headline copy 'Check delivery for your ZIP code before building your first Amazon Grocery basket.' and end card 'Spend less. Smile more.' — none of these image/copy details appear in the provided evidence (gates only describe the dining-room table shot and the woman/man alone scenes); The third recommendation proposes building a new 15-second spot, which conflicts with the requirement to keep the approved package/delivered asset and to propose a single-variable A/B on the rollout-ready creative)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_221@scope_1275: booked the complete $160 block (ad-limit_939); projected 19 outcomes
- Step: excluded: ad_220@scope_1275 (not allowed: ad-limit_940 placement rule not met)

### case_392: PASS

- Decision: ad_24@scope_1421, ad_25@scope_1422; $15 of $140 unallocated; 2 options evaluated.
- Judge: 3/5 (The rationale says the shared cap is $125 effective 2026-02-17, but the facts show the $125 shared cap is effective 2026-02-17 and the $148 one effective 2026-02-11; the plan's parenthetical that the older $148 version is superseded is consistent, but the plan does not clearly state the $125 figure is the shared cap rather than an ad-level cap — minor ambiguity; The rationale claims the Canada ad is 'stopped by the shared cap' and that the $15 cannot be placed without breaking a limit; this is supported by the shared cap of $125 covering both ads, but the plan does not explicitly reconcile that the $15 unallocated is due to the shared cap rather than ad_25's own $60 cap (which has $15 room) — the reasoning is present but slightly muddled)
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
- Judge: 4/5 (The creative recommendation cites the 00:03.2–00:07.1 segment's 0.94 CTA-per-100-starts vs 0.44 in the opening segment as a reason to move the selector earlier, but this compares two different segments of the same video, not a controlled change of the selector element alone; the causal inference is weakly supported.; The proposed follow-up test's held_fixed list omits the 'approved cue' explicitly named in the question (it lists audience, placement, offer, destination, CTA, copy, spend but not the approved cue), a minor gap in honoring the fixed-elements instruction.)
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
- Judge: 4/5 (The rationale says the Northeast download-CTA ad (ad_47) was not funded because the market's $60 of room was already used by the cheaper ad, but the data shows ad_47@scope_898 still has $60 of cap room after allocation (cap_room_after_allocation_usd 60.0); the real constraint is the $120 budget, not exhausted room, so the stated reason is imprecise.; The rationale says the West Coast has no room left after its $35 cap, but the scope cap is 35.0 and the allocation is 35, so this is accurate; however it frames the $25 remainder as having nowhere eligible to go, when ad_47@scope_898 still has $60 of open room — the remainder is unspent by choice, not ineligibility.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_898: +$60 (stopped by scope room); $60 left; ad_47@scope_898: no room (scope room exhausted); ad_47@scope_899: +$35 (stopped by scope room); $25 left

### case_397: PASS

- Decision: ad_209@scope_1277; $0 of $160 unallocated; 2 options evaluated.
- Judge: 3/5 (The follow-up test's single proposed change is muddled: the creative recommendation says to add subway-rider framing 'since the 15-second ad's opening second drew more CTA clicks,' but the cited numbers (0.31 vs 0.39) show the opposite; the proposal does not cleanly isolate one change on the rollout-ready creative.; Creative recommendation #2 rationale is internally contradictory: it claims the 15-second opening drew more CTA clicks per 100 starts, yet the cited figures (0.31 for the 15-second vs 0.39 for the 6-second) show the 6-second is stronger; the stated reason contradicts its own evidence.; The 'Mid-video dance section' recommendation (video-segment_614) attributes a 'dance section' and 'tightening' advice not supported by any provided segment description; only retention/CTA figures are given, not content.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_209@scope_1277: +$160 (stopped by budget); $0 left
- Step: excluded: ad_208@scope_1277 (not allowed: ad-limit_873 placement rule not met)

### case_398: PASS

- Decision: ad_135@scope_900; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_900: +$125 (stopped by budget); $0 left; ad_136@scope_901: no room (budget exhausted)

### case_399: PASS

- Decision: ad_123@scope_233; $0 of $155 unallocated; 2 options evaluated.
- Judge: 4/5 (The comparison finding attributes the order gain to the added opening line, but the treatment arm's return rate is pending, so the net-contribution comparison is not yet settled; the causal claim is premature.; The rationale calls ad_123 the 'Bose control ad' and ad_182 the 'proposed opening-line edit' — the control/treatment framing is consistent with the comparison, but the creative detail (opening line) is only weakly tied to the evidence since the treatment's secondary metric is unresolved.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 2, 'inspect_creative': 2, 'get_delivery': 1}
- Step: allocation: ad_123@scope_233: +$155 (stopped by budget); $0 left
- Step: excluded: ad_182@scope_233 (coastal_collection_return_rate pending at the cutoff)

### case_400: PASS

- Decision: ad_46@scope_902; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor wording ambiguity: 'the West Coast ad still has $60.00 of its own $60.00 limit unused (its scope row allows $95.00)' is supported by computed cap_room_after_allocation_usd 60.0, ad_cap 60.0, scope_cap 95.0, but the phrasing is slightly confusing rather than wrong.; The rationale does not explicitly state the projected additional outcomes from the $120 spend (outcomes_per_100_usd 17.09), which would sharpen the answer to 'which additional spend can we actually use' but is not strictly required.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_46@scope_902: +$120 (stopped by budget); $0 left; ad_47@scope_903: no room (budget exhausted)

### case_401: PASS

- Decision: ad_46@scope_1423, ad_47@scope_1424; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_46 proposes keeping the image as a control visual, but the comparison's held_fixed list already fixes the creative image; this is redundant rather than a distinct creative change, and the 'reason' cites cost/secondary figures that do not by themselves justify holding the image fixed.; The comparison's held_fixed list includes 'Spend per arm' but no spend amount is specified, leaving the test design vague.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_46@scope_1423: +$70 (stopped by ad cap); $50 left; ad_47@scope_1424: +$50 (stopped by budget); $0 left

### case_402: PASS

- Decision: ad_67@scope_1425, ad_68@scope_1426; $10 of $145 unallocated; 3 options evaluated.
- Judge: 3/5 (Creative recommendation for ad_68 claims 'Both funded ads currently open on the dancing cartoon scene with no on-screen text and no CTA visible in any shot' — the evidence provides no creative/opening-scene details for either ad, so this is unsupported.; The same recommendation attributes the West Midlands ad's lower cancellation rate (4.88%) to its copy leading with availability, but no comparison isolating that element was run; this is an unsupported causal attribution (and the ad_67 copy recommendation repeats the same confounded reasoning).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_video_segments': 3, 'get_delivery': 3, 'get_ab_test': 2}
- Step: allocation: ad_67@scope_1425: +$52 (stopped by ad cap); $93 left; ad_68@scope_1426: +$83 (stopped by ad cap); $10 left
- Step: excluded: ad_70@scope_1425 (stock_related_cancellation_rate 13.04% misses the <= 8% limit)

### case_404: PASS

- Decision: ad_67@scope_1427, ad_68@scope_1428; $0 of $145 unallocated; 3 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_68 proposes moving the availability message earlier, but the evidence does not establish that ad_68 currently places the availability message after the festive montage; the claim that it 'already carries the availability message' and that moving it earlier is 'the single change the draft question asks about' is not directly supported by the provided facts.; The ad_67 creative recommendation to keep it as control is reasonable but the rationale that it 'should stay as the control rather than be changed mid-booking' is a judgment not grounded in a specific comparison finding in the data.)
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
- Judge: 4/5 (The rationale says the comparison's changed element is 'only recorded generically,' but the plan's own comparisons entry attributes arm_01 to ad_213 (upright dresser) and arm_02 to ad_212 (tipping dresser) and the proposed test varies 'the delivered image only' — the analyst both claims the varied element is unidentifiable and then identifies it, which is internally inconsistent.; The proposed follow-up test lists 'Upright-dresser image (ad_213 visual)' as an arm, but ad_213 fails the in-force placement rule (ad-limit_897) and is excluded; testing it inside the existing clearance is not clearly permitted, so the proposal is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_212@scope_1281: +$120 (stopped by budget); $0 left
- Step: excluded: ad_213@scope_1281 (not allowed: ad-limit_897 placement rule not met)

### case_411: PASS

- Decision: ad_171@scope_202; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (No creative recommendation for where to repeat the edit beyond Hyderabad (Pune is ineligible, so no repeat location is identified); Rationale says the control ad_85 'has no room left because the budget is exhausted, though it still has $120 of cap room' — this is internally contradictory and confusing; the $120 cap room is correct but the 'budget exhausted' framing is muddled; Rationale states the comparison was 'reported on 2026-07-26' — no such date appears in the provided facts, so this is unsupported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: allocation: ad_171@scope_202: +$120 (stopped by budget); $0 left; ad_85@scope_202: no room (budget exhausted)

### case_412: PASS

- Decision: ad_146@scope_135; $0 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (The rationale claims the two delivery blocks show '48 orders on $528.08 and 144 orders on $352.08' — these per-block spend/outcome splits are not in the evidence; the deliveries only report CTR/interaction rates, not spend or outcome counts. The combined 192 orders on $880.16 is supported, but the split is invented.; The rationale asserts the new opening 'can be credited because the only change was the added first sentence, with offer, CTA, media, body copy, market and dates held fixed' — the comparison's varied element is the caption sentence, but the evidence does not establish that this single element alone drove the lift; crediting a specific creative element requires a comparison that changed that element alone, which is not demonstrated here.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_146@scope_135: +$130 (stopped by budget); $0 left; ad_13@scope_135: no room (budget exhausted)

### case_413: PASS

- Decision: ad_127@scope_1284; $0 of $160 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale says delivery_2244 'ran in an ineligible scope', but the record shows in_case_scope: true and scope_eligible: 0; the stated reason for non-usability (different success event, partial final day, different reporting window) is supported, but the 'ineligible scope' characterization is not clearly supported by the evidence.; Rationale describes ad_127 as 'the only eligible placement' and says the other Northeast scope and Midwest are not eligible; this matches the scopes data (scope_1283 and scope_1285 eligible: 0), so this is supported, but the phrase 'the other Northeast scope' is slightly vague given two Northeast scopes exist.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_127@scope_1284: +$160 (stopped by budget); $0 left; ad_128@scope_1284: no room (budget exhausted)

### case_414: PASS

- Decision: ad_92@scope_321, ad_93@scope_322; $41 of $184 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendation for ad_92 (headline copy) claims the funded California ad already says "See available sizes" but only after the product line, and that existing size-cue ads put it first; the provided facts do not include ad_92's actual copy or ad_173's copy, so this specific creative detail is unsupported.; Creative recommendation for ad_92 (call to action) claims the funded California ad uses "Shop Now" while size-cue ads use a size-specific CTA; the facts do not include ad_92's or ad_218's CTA text, so this is unsupported.)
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
- Judge: 3/5 (No explicit statement of how many dollars of the remaining $140 can go into next week's budget (the $140 future ad cap effective 2026-10-25 is mentioned but the allocation answer for next week is not clearly given); Rationale says the $125 allocation 'is the full amount the shared cap allows' and that the Pacific ad 'cannot use' its $15 room because the shared cap is reached — but the shared cap is $125 and the funded total is $125, so the framing conflates the shared cap with the sum of ad caps; the $15 unallocated is due to the shared cap, which is stated, but calling $125 'the full amount the shared cap allows' while also saying $15 is left unallocated for next week is internally muddled; Creative recommendation for ad_107 claims the ad 'opens on a talking head with no product visible until 00:05.8' and cites 27.65 outcomes per $100 — the outcomes-per-$100 figure is supported, but the specific timestamp/visual claim (00:00.0–00:05.8, no product visible) is not present in the provided facts)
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
- Judge: 2/5 (The rationale mislabels the comparison: it says '$3.56 in New York versus $4.98 for the same ad in New York' — $4.98 is ad_05@scope_906, a different ad variant, not 'the same ad'.; The rationale claims 'New York has $60 of approved room and Chicago $35, and both are now fully used; the remaining $25 stays unallocated because no approved market has any spend room left.' This is wrong: ad_05@scope_906 (New York) has cap_room_after_allocation_usd of 60.0 and is fundable, so approved room remains in New York. The $25 unallocated is not justified by 'no room left'.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_01@scope_906: +$60 (stopped by scope room); $60 left; ad_05@scope_906: no room (scope room exhausted); ad_05@scope_907: +$35 (stopped by scope room); $25 left

### case_421: PASS

- Decision: ad_24@scope_546; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale says the secondary rate has room for 2 more failed deliveries, but the computed headroom for ad_24 is 2 additional events before fail (9 tolerated in cohort); the '2 more' figure is supported, though the phrasing '6.67% if one lands' matches computed rate_if_one_more_event_pct 6.67 and '6.8% for the FinServ cohort' matches ad_25's 6.8 — these are supported.; Minor: rationale describes ad_25 as 'proven' with 11 confirmed downloads and a $70 ceiling leaving $70 room unused; cap_room_after_allocation_usd is 70.0 and ad_cap 70.0, so supported, but calling it 'proven' while the client's bar is about unproven options is slightly loose wording rather than an error.)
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
- Judge: 4/5 (Rationale says the funded ad's scope allows $140.00 but the ad cap binds; the computed scope_cap for scope_909 is 140.0 and ad_cap is 70.0, so this is supported, but the plan does not explicitly state the per-ad/per-scope available spend for ad_63 (cap $0.00) beyond the exclusion note — it is covered, though briefly.; The rationale's claim that the $70 leftover is held because the funded ad is at its $70.00 cap is supported (cap_room_after_allocation_usd 0.0), but the plan does not mention the future $140.00 limit effective 2026-09-19 for ad_64 — not required, so minor.)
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

### case_427: WARN

- Decision: ad_185@scope_244; $0 of $125 unallocated; 2 options evaluated.
- Judge: 2/5 (The plan claims the improvement 'cannot be quantified because no outcome counts were supplied,' but outcome counts are supplied (36 vs 78) and the computed cost-per-outcome ($5.90 vs $2.72) and outcomes per $100 (16.94 vs 36.71) quantify the gain. This is a self-contradictory and incorrect claim.; The comparison finding repeats the same unsupported statement that the amount of improvement cannot be quantified from the provided JSON, contradicting the numbers it itself cites.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The rationale says the deck's credit to one creative is unsupported because the London version shows 224 planning-deck credited outcomes against 140 fulfilled orders, but the evidence attributes 224 fulfilled featured multipack orders to ad_67@scope_913; the planning-deck-credited figure (40.73% share, 62.5% ratio) belongs to ad_68@scope_913, so the comparison conflates two different options.; The rationale states there is no ad-level limit row for the West Midlands ad, but the limits list only covers ad_67 and ad_68 at scope_913; the absence of a scope_914 row is not explicitly evidenced as an approval, so this claim is weakly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 5}
- Step: allocation: ad_67@scope_913: +$72 (stopped by scope room); $73 left; ad_68@scope_913: no room (scope room exhausted); ad_68@scope_914: +$35 (stopped by scope room); $38 left

### case_431: PASS

- Decision: ad_24@scope_550; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale adds a counting rule not stated in the question: 'the first qualifying download per person counts once' — the question only says the PDF is delivered once to an eligible person; this is a mild overreach but not contradicted by the data.; Rationale describes ad_24 as 'the general-edition Postman guide ad (the platform engineering guide)' — the evidence does not label the guide edition or topic, so this creative detail is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_24@scope_550: +$140 (stopped by budget); $0 left
- Step: excluded: ad_25@scope_550 (intended_audience_share_of_delivered_guides 78.69% misses the >= 84% limit)

### case_432: PASS

- Decision: ad_23@scope_552; $68 of $135 unallocated; 2 options evaluated.
- Judge: 3/5 (Rationale states ad_23's secondary headroom is '1.94 points of room' and 'would still pass at 6.26% if one more event landed' — both match computed, but the rationale also says the launch ad's secondary rate is 'fine at 5.97% (40 of 670)' which is supported; however the rationale claims the West Midlands scope is 'ineligible' — supported by computed scopes (eligible:0).; Creative recommendation for ad_21 opening shot claims 'the funded ad shows the CTA from 00:00.0' — no evidence in the provided facts supports this timing claim about ad_23's CTA.)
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
- Judge: 3/5 (A clean follow-up A/B test on the rollout-ready creative that changes exactly one element while holding cue, audience, placement, offer, destination, and CTA fixed — the plan only recommends keeping elements, not a new single-variable test; The creative recommendation cites an end card with 'the grocery bag' and the tagline 'Spend less. Smile more.' — neither the grocery bag image nor that tagline appears anywhere in the provided facts, so these are unsupported creative details; The headline copy quote 'Check delivery for your ZIP code before building your first Amazon Grocery basket.' is not present in the provided evidence; the limit text is truncated and does not contain this line, so the quoted copy is unsupported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_ab_test': 2, 'get_video_segments': 4}
- Step: allocation: ad_220@scope_1289: +$160 (stopped by budget); $0 left
- Step: excluded: ad_221@scope_1289 (not allowed: ad-limit_945 placement rule not met)

### case_436: PASS

- Decision: ad_68@scope_920; $73 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale states the Greater London ad's "$15.0 scope cap is also local and non-transferable" — the $15.0 figure is the scope cap in computed.scopes, but the non-transferability reason in the evidence is tied to the ad's in-force max_spend_usd of 0.0, not to the scope cap; this conflates two limits and is weakly supported.; Rationale says "the remaining $73 stays unallocated because that ad's cap is reached" — supported (cap_room_after_allocation_usd 0.0, ad_cap 72.0), but the phrasing implies the $73 could otherwise have gone to ad_68, which the cap prevents; minor imprecision rather than error.)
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
- Judge: 2/5 (The rationale claims the deck's credit for ad_46 'does not hold up' and that it 'counts 57 planning-deck outcomes against 39 confirmed guide downloads.' This is unsupported and misattributed: the 57 outcomes belong to ad_47@scope_921, not ad_46 (which has 39 confirmed outcomes). The event_shares_pct for ad_46 shows 39.39% unique confirmed downloads vs 57.58% planning-deck credited outcomes, but the plan's framing conflates ad_47's 57 with ad_46's planning-deck credit, which is not supported by the evidence.; The rationale says ad_46 'gets nothing because the Northeast room is used up by the better-performing ad' — this is a reasonable allocation choice, but the stated reason (deck credit not holding up) is the unsupported part; the room explanation is fine.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_47@scope_921: +$60 (stopped by scope room); $60 left; ad_46@scope_921: no room (scope room exhausted); ad_47@scope_922: +$35 (stopped by scope room); $25 left

### case_442: WARN

- Decision: ad_12@scope_294, ad_13@scope_293; $20 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (The rationale claims the Seattle video alone was rejected because its combined secondary rate is 3 of 20 (15.00%), but the evidence shows ad_13@scope_293 has a confirmed secondary of 4 of 50 (8.00%), which meets the 10% limit and is fundable. The 3-of-20 figure is unsupported.; The rationale claims Seattle video plus Boston text was rejected because Seattle's own rate is 3 of 20 (15.00%) missing the 12% per-market cap; the supported Seattle rate is 4 of 50 (8.00%), so this rejection reason is unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_video_segments': 1, 'inspect_creative': 2}
- Step: allocation: Two-market bundle: feasible ($100, 17 outcomes, secondary 2/30 (6.67%)); Boston text: feasible ($60, 8 outcomes, secondary 1/20 (5.00%)); Seattle video: rejected (combined secondary 3/20 (15.00%) misses <= 10%); Seattle video + Boston text: rejected (scope scope_293 secondary 3/20 (15.00%) misses per-scope <= 12%); chosen: Two-market bundle ($100, 17 outcomes, secondary 2/30 (6.67%))
- Step: excluded: ad_12@scope_293 (seven_day_uninstall_rate 12.07% misses the <= 10% limit)

### case_443: PASS

- Decision: ad_63@scope_923; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (Rationale says the area-B ad 'still has $70 of cap room' — computed cap_room_after_allocation_usd for ad_64 is 70.0, so this is supported, but the plan does not explicitly state the usable additional spend is $140 (the full budget) before the 2026-09-18 cutoff; it implies it rather than stating it directly.; Minor: the rationale frames ad_64 receiving nothing as 'budget is exhausted,' which is a reasonable but slightly vague justification; the client asked which additional spend can be used, and the answer ($140 at ad_63) is present but not crisply stated as the headline.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_63@scope_923: +$140 (stopped by budget); $0 left; ad_64@scope_924: no room (budget exhausted)

### case_444: WARN

- Decision: ad_85@scope_925, ad_86@scope_926; $25 of $120 unallocated; 3 options evaluated.
- Judge: 2/5 (Rationale mislabels the creatives: ad_85 is called the 'Hyderabad polo-shirt ad' and ad_86 the 'Pune home-goods ad', but the facts only give audience 'New app shoppers who saved an eligible clothing item' for both scopes; no product/category distinction is supported.; Rationale says ad_85 'wins on cost per first app order at $3.83 versus $5.36 for the same ad in Hyderabad' — the $5.36 is ad_86@scope_925, a different variant, not 'the same ad'.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_925: +$60 (stopped by scope room); $60 left; ad_86@scope_925: no room (scope room exhausted); ad_86@scope_926: +$35 (stopped by scope room); $25 left

### case_446: PASS

- Decision: ad_101@scope_324, ad_102@scope_323; $54 of $176 unallocated; 3 options evaluated.
- Judge: 3/5 (The question asks whether a larger product crop helps people place AND collect an oolong tiramisu drink order; the plan's decision rule and rationale focus on cost per fulfilled order and cancellation but do not explicitly tie the test to the 'place and collect' framing (placement vs. collection) beyond the cancellation limit.; The plan does not explicitly state that the test's comparison is against the current single-cup image as the control arm with the larger crop as the treatment in a two-arm split of the $54, though it is implied.; The creative recommendation for ad_101 (Orange County) proposes enlarging cups in the two-cup polaroid layout, but the test slot is only in Los Angeles (scope_323); recommending a creative change for the Orange County ad is not part of the requested test and is not supported as a test action.; The rationale says the funded pair 'cost $5.89 per fulfilled order across 36 outcomes' — this matches computed.funded_totals (cost_per_outcome_usd 5.89, 36 outcomes), so supported; however the plan does not mention the combined secondary rate (5 of 93, 5.38%) which is available and relevant to the 8% limit.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_102@scope_323: +$51 (stopped by ad cap); $125 left; ad_101@scope_324: +$71 (stopped by scope room); $54 left
- Step: excluded: ad_101@scope_323 (paid_pickup_cancellation_rate 10.71% misses the <= 8% limit)

### case_447: PASS

- Decision: ad_05@scope_930; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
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
- Judge: 4/5 (The creative recommendation for the opening product shot cites CTR 2.84% and interaction rate 3.88% on 49,197 impressions as the reason to keep the first frame, but no comparison changed the opening shot alone, so crediting that element to those metrics is unsupported.; The rationale states '88 of 416 placed orders (21.15%)' as the outcome count; the 21.15% is the retained-order share of placed orders, which is supported, but the phrasing conflates the 88 qualifying outcomes with the 416 secondary-cohort denominator, which are different cohorts.)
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
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 3, 'get_ab_test': 1}
- Step: allocation: ad_217@scope_1301: +$120 (stopped by budget); $0 left
- Step: excluded: ad_216@scope_1301 (request rule: In-force Hyderabad handoff requires the offer explanation in Telugu body copy; ad_216's delivered body copy is English, so it cannot go live today.)

### case_456: PASS

- Decision: ad_194@scope_1303; $0 of $160 unallocated; 2 options evaluated.
- Judge: 3/5 (Creative recommendation #1 cites reference 00:10.8–00:12 for the Quick Share screen, but the gate evidence places the labeled Quick Share screen at 00:08.8–00:10.8; 00:10.8–00:12 is only the closing segment (video-segment_527) with 88.7% retention, not the labeled-screen timestamp.; Creative recommendation #2 attributes 0.77 CTA clicks per 100 starts to the segment carrying the Quick Share screen, but 0.77 belongs to video-segment_526 (00:09.1–00:10.8); the labeled screen spans 00:08.8–00:10.8, which overlaps segments 525 and 526, so tying 0.77 to that element is not cleanly supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 2, 'get_delivery': 2, 'get_video_segments': 4}
- Step: allocation: ad_194@scope_1303: +$160 (stopped by budget); $0 left
- Step: excluded: ad_195@scope_1303 (not allowed: ad-limit_789 placement rule not met)

### case_457: PASS

- Decision: ad_167@scope_189; $0 of $150 unallocated; 2 options evaluated.
- Judge: 3/5 (Reconciliation of the assignment audit, paid receipts, and rejected codes is not actually performed — the plan says these counts are not in the pack, but the pack does provide the rejected-code counts (27 of 321, 30 of 327) and outcome counts (81, 48); the audit/paid-receipt reconciliation is left unaddressed rather than reconciled; No explicit statement of what must be displayed if the incumbent (ad_71) caption is funded — clearance is described generically but not tied to each supplied caption; Claims 'both historical arms used the full uncropped image' — this is not supported by any provided evidence; Claims the only change was the added Panchvati caption and that the comparison is clean — the evidence does not establish that the caption was the sole varied element; crediting the gain to the opening line is therefore weakly supported)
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
- Judge: 4/5 (Explicit statement of which enrollment roster is latest/eligible and which approved slot quotes apply (the superseded ad-limit_700 vs in-force ad-limit_701 distinction is not called out); Explicit statement of how qualifying outcomes are counted (one successfully delivered intended guide per eligible downloader); Rationale says ad_25 'has no room' and the scope cap is exhausted, but computed shows ad_25 cap_room_after_allocation_usd of 110 and fundable true; the $30 is unallocated because it was reserved for the test, not because ad_25 lacks room; Creative recommendation for ad_24 describes a 'Read the guide' button as the CTA while the gate evidence states the in-image 'Read the guide' text is artwork, not the ad CTA (CTA is Download); wording risks conflating the two)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 5}
- Step: allocation: ad_24@scope_1306: +$110 (stopped by scope room); $30 left; ad_25@scope_1306: no room (scope room exhausted)

### case_460: PASS

- Decision: ad_123@scope_935; $0 of $155 unallocated; 4 options evaluated.
- Judge: 3/5 (No explicit statement that ad_124@scope_936, though it has the best efficiency ($3.71 per outcome, $10.32 net per dollar), is excluded because its scope has a zero spend cap — the rationale only mentions the second New York scope's zero cap without noting the most efficient option is unfundable; The rationale says 'the second New York scope has a zero spend cap' but both scope_936 options are excluded for zero cap; the phrasing is vague and could imply only one option is affected; The rationale does not acknowledge that ad_124@scope_936 has the highest efficiency metrics but is ineligible, which is material to the 'most efficient' framing)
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
- Judge: 2/5 (The rationale claims the black ad's 200 credited outcomes are 'only 70.0% of its 140 settled retained orders' — this is inverted and nonsensical: 200 is 142.9% of 140, not 70.0%. The 70.0% figure is retained_eligible_air_monarch_iv_order / planning_deck_credited_outcomes (140/200), i.e., settled retained orders are 70.0% of the deck's credited outcomes, not the reverse. The stated comparison is unsupported and misstates the relationship.; The rationale says '$28 stays unallocated because both approved markets are at their spend caps.' This is wrong: scope_941 (New York) has max_spend_usd 35.0 and the allocation is 35, so it is at its cap, but the reason both markets are capped is not the cause of the $28; the $28 is simply the budget remainder after $97 allocated. The claim that both markets are at spend caps is only true for the allocated amounts, and the framing that caps force the unallocated amount is misleading/unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_940: +$62 (stopped by scope room); $63 left; ad_93@scope_940: no room (scope room exhausted); ad_93@scope_941: +$35 (stopped by scope room); $28 left

### case_464: PASS

- Decision: ad_11@scope_943; $0 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_943: +$125 (stopped by budget); $0 left; ad_09@scope_943: no room (budget exhausted)

### case_465: WARN

- Decision: ad_37@scope_1431, ad_38@scope_1432; $10 of $155 unallocated; 3 options evaluated.
- Judge: 2/5 (The creative recommendation for ad_38 claims the New York ad's CTA is 'the one element that differs from the California ad's CTA wording' and cites a 9.32% vs 29.69% conversion gap as if it isolates the CTA — but the two ads differ in market, audience, offer (iPhone 18 Pro vs Android), and image, so the CTA is not a single-variable comparison; crediting the CTA is unsupported.; The ad_38 recommendation proposes testing a 'Check trade-in value' CTA against 'Shop Now', but no evidence shows ad_38's CTA is 'Shop Now' or that ad_37's CTA is 'Check trade-in value'; these creative details are not in the facts.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (The definition of a first fulfilled order adds specifics not present in the evidence: 'placed within 48 hours of an ad-attributed install' and 'excluding canceled, refunded and duplicate orders' are not supported by the provided facts.; The rationale does not explicitly state the usable additional spend figure ($130) as the direct answer to 'how much additional spend can we actually use,' though it is implied by the allocation.)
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
- Judge: 3/5 (The rationale says delivery_2278 'ran in an ineligible California scope', but the extract shows in_case_scope: true and scope_eligible: 0; the stated reason (ineligible scope) is not supported by the facts as worded.; The rationale says ad_38 'has no cap room left after the budget is used', but computed shows ad_38 cap_room_after_allocation_usd: 155.0 (only ad_37 has 0.0). This is an incorrect claim.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_1309: +$155 (stopped by budget); $0 left; ad_38@scope_1309: no room (budget exhausted)

### case_470: WARN

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Judge: 2/5 (Projected whole qualifying outcomes for each reservation (reservation price × historical outcomes per ad dollar, rounded down) — analyst claims inputs are missing, but they are computable; Explicit per-reservation net value calculation using the projected outcomes (contribution per order minus incentive, times projected outcomes, minus reservation price); Claims projection inputs are 'not computable from the visible pack' and 'missing' — false; reservation price ($135) and historical outcomes per ad dollar are available, so projections can be made; Net value figures (-$232.47, -$286.47) are presented as the post-incentive/post-reservation-price result, but these are the observed historical net values, not the requested projection-based calculation; conflating them is misleading)
- Reasons: J judge score 2/5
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
- Judge: 3/5 (The client asked which creative the deck credits for net contribution from retained eligible playset orders; the plan asserts the deck credits the Cozy Cottage video (ad_50) but never states the deck's credited figure or reconciles it against the retained-order counts (e.g., the 73.91% retained/credited share for ad_50@scope_949).; No explicit comparison of the funded options against the credited creative on the requested metric beyond net-per-dollar; the deck-credit claim is left as an unsupported assertion.; The claim that the deck's credit to the Cozy Cottage video is 'a planning attribution, not a settled count' is not directly evidenced; the only supporting data is the event-share field, which is not cited.; The rationale says both markets are 'already at their spend caps' as the reason for holding back $28, but the caps are per-variant/per-scope limits ($62 and $35) that the allocations exactly fill; the unallocated $28 is not explained by cap exhaustion in a way the evidence supports.)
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
- Judge: 4/5 (The creative recommendation for ad_117 proposes a video-opening change (showing the purple case/clip-on fit earlier) that was not tested in ab-test_479; the only varied element was the opening line of ad copy, so this recommendation is not supported by the comparison evidence.; The ad_117 creative recommendation lacks a 'reason' field, and its proposed change is not tied to any measured result.)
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
- Judge: 2/5 (The rationale says 'no in-force limit exists for the second Los Angeles ad' — the limits list only shows ad-limit_113 for ad_101, so this is consistent, but the plan then claims ad_102's cap room is $135; the computed cap_room_after_allocation_usd for ad_102 is 135.0, so that part is fine. The real problem: the plan recommends a follow-up creative test for ad_102 and states the condition is met, but the account note says to recommend a follow-up test for ad_102 only if the current cohort has a settled count of zero — the excluded reason and outcome_count_status confirm settled_zero, so the condition IS met; however the plan also says 'rather than funding the current ad,' which is fine. The bigger issue is the creative recommendation attributing the two-cup image as the cause of 48 orders: the comparison changed only the creative image in a proposed (not run) test, so crediting the two-cup image as 'the clearest visible difference' producing 48 orders is an unsupported causal claim — no comparison isolating that element has been run.; The CTA recommendation claims the click-through gap (2.13% vs 1.5%) is 'not converting into fulfilled orders' and that a visible CTA is the untested lever — this is speculative and not supported by any comparison; also the CTR difference is confounded with the creative image, not isolated to CTA.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_101@scope_574: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_102@scope_574 (settled count of 0 qualifying outcomes at the cutoff)

### case_483: PASS

- Decision: ad_67@scope_1312; $0 of $145 unallocated; 2 options evaluated.
- Judge: 5/5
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
- Judge: 4/5 (The rationale states London's 88 qualifying outcomes come from 352 bookings (25.0%), but 352 is the secondary-metric denominator (dealer no-show cohort), not the test-drive booking count; the 25.0% is the attended/test_drive_booked event share, so tying 88 outcomes to 352 bookings conflates two different denominators.; The rationale says the West Midlands scope 'allows $130' — this is supported by scope_cap 130, but the phrasing 'even though its scope allows $130' is slightly vague about why ad_76 is unfunded (budget exhaustion vs. cap); minor.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_961: +$155 (stopped by budget); $0 left; ad_76@scope_962: no room (budget exhausted)

### case_490: PASS

- Decision: ad_75@scope_317, ad_76@scope_318; $41 of $204 unallocated; 3 options evaluated.
- Judge: 3/5 (No explicit statement of whether the 2026-04-26 decision deadline / review date supports the test beyond the budget shortfall (the deadline is mentioned only as a timing constraint, not assessed as a review date); Creative recommendation for ad_75 credits the 'Book Now' CTA and E-Tech naming as driving conversion by comparing London (46.0%) vs West Midlands (51.72%), but these differ in multiple elements (copy, CTA, region/audience), so the single-element attribution is not supported; The ad_75 creative change bundles headline cue + CTA change while claiming the studio van image is kept, but the comparison to ad_76 also changes imagery/region, so the causal claim is weakly supported)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_75@scope_317: +$85 (stopped by ad cap); $119 left; ad_76@scope_318: +$78 (stopped by scope room); $41 left
- Step: excluded: ad_76@scope_317 (dealer_no_show_rate 20.69% misses the <= 18% limit)

### case_491: PASS

- Decision: ad_132@scope_964; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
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
- Judge: 4/5 (Creative recommendation cites specific peer visual details (yellow price-tag shape, 'Save $250', ornaments, blue patterned background) and a client '5% Target Circle Card saving' that are not present in the provided evidence; only the peer's event names, rates, and window are given, so these creative specifics are unsupported.; Rationale states the peer reports 'engagement_interaction, 3.4% interaction rate' — the 3.4% interaction rate is supported, but the peer's reported events are 'engagement_interaction' and 'fulfilled_garmin_unit'; the framing is acceptable but the creative-detail claims are not.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 3}
- Step: allocation: ad_09@scope_1318: +$125 (stopped by budget); $0 left; ad_11@scope_1318: no room (budget exhausted)

### case_495: PASS

- Decision: ad_131@scope_1433, ad_132@scope_1434; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The creative recommendation for ad_131 credits its 'draft-to-publish lead' as the reason for its lower cost per outcome, but no comparison changed that element alone, so the causal attribution to the opening line is unsupported (the cost figure itself is supported).; The ad_132 creative recommendation cites a benefit-style hook quote ('3M+ views and no conversions?') that does not appear in the provided facts, so that reference is unsupported.)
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
- Judge: 4/5 (The comparison and creative recommendations reference ad_187 as the second variant, but ad_187 does not appear anywhere in the provided options, limits, or computed data; its existence and its copy carrying a verification cue are unsupported by the evidence.; The creative recommendation for ad_139 asserts the video 'ends on the generated release-notes draft without showing a verification step' and that the ad copy 'already asks viewers to check the result' — these creative details are not present in the provided facts.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 3, 'get_video_segments': 2}
- Step: allocation: ad_139@scope_1435: +$75 (stopped by ad cap); $55 left; ad_140@scope_1436: +$55 (stopped by budget); $0 left

### case_501: PASS

- Decision: ad_164@scope_181; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the treatment ad is 'the one with the added opening line' and that the same edit 'can be repeated in designated area A, which still has $140 of cap room' — but the plan allocates the full $140 to ad_164@scope_181, so cap_room_after_allocation_usd is 0.0, not $140; the $140 figure is the scope cap, not remaining room.; The rationale's claim that the ad set 'also holds a Learn More variant with identical new copy' is not supported by any provided record; the comparisons_data and referenced_deliveries contain no such variant, so the attribution caveat rests on an invented detail (though the caveat itself is directionally reasonable).)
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
- Judge: 2/5 (The rationale claims 'the California ad_118 record shows 162 planning-deck-credited outcomes but only 108 retained orders' — this is wrong. 162 is ad_117's retained outcome count, not ad_118's planning-deck-credited outcomes. The data shows ad_118@scope_975 has 108 retained orders and a planning_deck_credited_outcomes/soundgear_order_placed share of 63.53% (vs 42.35% retained), but no absolute count of 162 credited outcomes is given for ad_118. The '162' figure is misattributed.; The rationale says 'California is capped at $75 and Florida at $35, both now fully used' — Florida's cap is $35 (scope cap) and is fully used, but California's cap is $75 and is fully used by ad_117; however the phrasing conflates ad-level and scope-level caps and the claim that room (not budget) is the sole constraint is only partly supported: ad_118@scope_975 has $75 cap room available and is fundable, so $40 unallocated is not purely a room constraint — there is fundable room in California for ad_118 that was not used.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_117@scope_975: +$75 (stopped by scope room); $75 left; ad_118@scope_975: no room (scope room exhausted); ad_118@scope_976: +$35 (stopped by scope room); $40 left

### case_507: PASS

- Decision: ad_37@scope_586; $0 of $155 unallocated; 2 options evaluated.
- Judge: 3/5 (Rationale says ad_37 is 'the only option that can absorb the full $155 because the other ad's cap room is $155 but the budget is exhausted after the first booking' — this is muddled/incorrect: ad_38 has cap room of $155 and is fundable, so it could also absorb the $155; the real reason ad_37 is chosen is its lower cost per outcome ($5.47 vs $7.42), not an inability of ad_38 to absorb the budget.; Rationale states '0.0 points below the limit' and 'no cushion' — supported by computed (points_below_limit 0.0, additional_events_before_fail 0), but the phrasing '0.0 points below' is awkward; the rate equals the 8% cap exactly, which is correctly noted.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_37@scope_586: +$155 (stopped by budget); $0 left; ad_38@scope_586: no room (budget exhausted)

### case_510: PASS

- Decision: ad_132@scope_590; $0 of $120 unallocated; 2 options evaluated.
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_132@scope_590: +$120 (stopped by budget); $0 left
- Step: excluded: ad_131@scope_590 (first_sandbox_publish_failure_rate 11.0% misses the <= 10% limit)

### case_512: PASS

- Decision: ad_11@scope_980, ad_11@scope_981; $28 of $125 unallocated; 3 options evaluated.
- Judge: 4/5 (Minor: the rationale says the $125 request exceeds the $97 of visible room, but the visible room is the sum of the two scope caps ($62 + $35 = $97) and the $28 unallocated is consistent with the given unallocated_usd; this is supported but the phrasing 'visible room' is slightly vague.; Minor: 'no in-force ad limit exists for Chicago, so only the $35 scope cap applies there' is consistent with the limits list (only scope_980 limits given) and the scope_981 max_spend_usd of 35, so supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_11@scope_980: +$62 (stopped by scope room); $63 left; ad_09@scope_980: no room (scope room exhausted); ad_11@scope_981: +$35 (stopped by scope room); $28 left

### case_513: WARN

- Decision: nothing funded; $135 of $135 unallocated; 2 options evaluated.
- Judge: 2/5 (Which inventory-approved CHAGEE product-card image matches the LA placement (the analyst never identifies the matching image; both ads are excluded by the single-serve oolong rule, so the matching image is not established); The latest closed cancellation cohort result against the 8% limit (analyst says no cohort rows were supplied, but confirmed secondary rates 8.91% and 5.88% exist in the data); Claims 'No closed cancellation cohort rows were supplied, so the latest closed cohort rate cannot be computed' — contradicted by confirmed secondary cohorts (31/348 and 18/306) in the options; Attributes the 8.91% cancellation rate to 'the matcha two-cup card (ad_101)' and 5.88% to 'the oolong single-cup card (ad_102)', but both ads are excluded for single-serve oolong artwork; the creative-to-ad mapping is unsupported)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: none
- Step: excluded: ad_101@scope_1323 (request rule: Single-serve oolong artwork is excluded from this placement.); ad_102@scope_1323 (request rule: Single-serve oolong artwork is excluded from this placement.)

### case_514: PASS

- Decision: ad_93@scope_983; $63 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor wording slip: the rationale says 'kept through the exercise return window' instead of 'return window' — a typo, not a factual error.; The rationale states the New York count is 'settled, so the $6.15 figure is final, not a placeholder' — supported by outcome_count_status 'settled', but 'final' is slightly stronger than the evidence strictly states; acceptable but borderline.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_93@scope_983: +$62 (stopped by ad cap); $63 left
- Step: excluded: ad_92@scope_982 (request rule: In-force operations approval leaves $0.0 available for ad_92 in scope_982: approved colorway and sizes available to ship; availability is local and cannot be transferred.)

### case_515: PASS

- Decision: ad_71@scope_1438, ad_72@scope_1437; $0 of $150 unallocated; 2 options evaluated.
- Judge: 4/5 (Creative recommendations are given for both ad_72 and ad_71, but the draft creative question concerns showing the correct parlour name first; the ad_71 recommendation is framed as the most valuable change to test there, which is a judgment not directly tied to the stated question and is somewhat speculative.; The rationale states 'No money is held back because both placements are capped out by their signed clearances' — supported by cap_room_after_allocation_usd of 0.0 for both, so this is fine.)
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

### case_523: WARN

- Decision: ad_85@scope_1439, ad_86@scope_1440; $15 of $120 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale says the shared cap is $105 and that funding $70 + $35 = $105 reaches it, but the question states the shared cap effective 2026-11-16 is $105 while the client has $120 left; the analyst never states how many of the $120 can go into next week's budget as a dollar figure tied to the shared cap — it asserts $15 cannot go in because the shared cap is reached, which conflates the shared cap with the ad_85 future limit and is not supported by the limits (the $105 shared cap is not in the limits list; the in-force ad caps are $70 for ad_85 and $50 for ad_86).; The rationale claims the $120 ad limit for ad_85 'only takes effect 2026-11-21' — the limit record shows cap 120.0 effective 2026-11-21, but the question's $120 is the client's remaining budget, not an ad limit; this conflates two different $120s.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_85@scope_1439: +$70 (stopped by ad cap); $50 left; ad_86@scope_1440: +$35 (stopped by shared cap ad_85+ad_86); $15 left

### case_525: WARN

- Decision: ad_108@scope_601; $70 of $140 unallocated; 2 options evaluated.
- Judge: 2/5 (Rationale states '7 more events absorbable before it would fail' for ad_108, but computed shows additional_events_before_fail = 7 for ad_108 — this is actually supported; however the rationale attributes the 2.0 points of room and 7-event headroom to the funded ad_108 correctly, so no error there.; Rationale says 'the US Pacific audience is not eligible to buy' — computed shows scope_602 eligible=0, so this is supported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_108@scope_601: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_107@scope_601 (primary result pending at the cutoff)

### case_526: PASS

- Decision: ad_97@scope_990, ad_98@scope_991; $30 of $130 unallocated; 3 options evaluated.
- Judge: 3/5 (The rationale claims the deck's credit of 154 outcomes to the other Colorado ad is 'not a settled count for that event (it shows 88)'. This is wrong: computed shows ad_97@scope_990 has 154 qualifying outcomes with outcome_count_status 'settled', and ad_98@scope_990 has 88. The 154 is a settled count for the success event, not a deck artifact.; The rationale says '$30 stays unallocated because both approved markets are at their caps.' This is unsupported: ad_98@scope_990 has cap_room_after_allocation_usd 65.0 and is fundable, so Colorado room is not exhausted; the $30 is unallocated by choice, not because both markets are capped.)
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
- Judge: 2/5 (Rationale says the deck's 200 credited outcomes are for the white ad (ad_92), but the facts show 200 qualifying outcomes belong to ad_93@scope_994; ad_92 has 140. The claim 'the deck's 200 credited outcomes for the white ad are not all qualifying, since only 140 of 450 placed orders were retained' misattributes the 200 figure and is unsupported.; Rationale states 'both market caps are used up' as the reason for $28 unallocated, but scope_994 cap is 62 (fully used) and scope_995 cap is 35 (fully used) — this is consistent, but the framing that caps alone explain the unallocated $28 is fine; however the misattribution of the 200 outcomes is the main error.)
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
- Judge: 4/5 (The question asks to 'compare the video viewers received' — the plan reports cost per outcome and secondary rates but does not explicitly compare the video segment viewer/retention data (delivery_2310 vs delivery_2309 segments) between the two arms; the viewer-received comparison is only implicit.; The creative recommendation citing video-segment_586 (0.61 CTA per 100 starts, 78.49% retention) as 'the best CTA rate' is supported by the segment data, but the claim that it is 'the strongest CTA response' is a mild interpretive leap rather than a stated fact; still consistent with the numbers.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_204@scope_1333: +$140 (stopped by budget); $0 left
- Step: excluded: ad_205@scope_1333 (not allowed: ad-limit_849 placement rule not met)

### case_537: PASS

- Decision: ad_55@scope_996, ad_55@scope_997; $30 of $130 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says the $30 is held back 'because both markets are at their spend caps,' but the West Coast scope cap is 35.0 and the allocation already fills it; the Northeast cap is 65.0 and is also filled — the phrasing is acceptable but slightly imprecise since the caps are scope caps, not market-wide caps.; The rationale states the deck's credit is 'not supported by the data' and contrasts 65 planning-deck-credited outcomes against 35 attended qualified demos; the evidence shows ad_55@scope_996 has 65 qualifying outcomes and ad_54@scope_996 has 35, so the framing conflates the two variants — the comparison is directionally supported by event_shares but the specific attribution is loosely worded.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_55@scope_996: +$65 (stopped by scope room); $65 left; ad_54@scope_996: no room (scope room exhausted); ad_55@scope_997: +$35 (stopped by scope room); $30 left

### case_538: PASS

- Decision: ad_23@scope_999; $0 of $135 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says the funded ad has the best secondary rate at 3.51%, but ad_23@scope_998 has a lower rate of 3.45% (though that scope is excluded by a $0 cap); the claim is imprecise rather than false for fundable options.; The rationale says the other Greater London ad is not funded because its scope has a $0 spend cap, but ad_21@scope_999 is also a Greater London ad with a $135 cap and is fundable; the statement is ambiguous about which ad it means.)
- Reasons: all evidence, reasoning and decision checks passed.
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
- Judge: 4/5 (The clean-pool comparison attributes the treatment's $3.55 pooled figure to 'delivery_713' from scope_252, but the evidence only lists delivery_712 in the clean pool and does not name delivery_713 or tie the pooled $3.55 to a specific delivery id; the scope_252 ineligibility is supported, but the delivery_713 label is not.; The claim that the treatment arm 'carries an unlinked retry roster that cannot be joined to first-install subjects' is not supported by any provided field; no retry roster or join failure appears in the data.)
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
- Judge: 5/5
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
- Judge: 4/5 (Minor: the rationale says both markets' spend caps are used up, but the $38 unallocated is because the two approved scopes' caps ($72 and $35) are fully allocated, not a general cap exhaustion — wording is slightly loose but consistent with cap_room_after_allocation_usd of 0.0 for both funded options.; Minor: the rationale's closing sentence about the deck's 88 outcomes not being the campaign's qualifying count is somewhat confusingly worded (it says '88 of 188 switch starts'), though the 46.81% share and 188 denominator are supported by computed event_shares_pct.)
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
- Judge: 2/5 (The rationale claims the deck's credit to one creative 'does not hold' by comparing the football-season ad's 210 credited opens to its 126 eligible first app opens (60.0%). This is wrong: 210 is ad_63's eligible first app open count, not ad_64's credited opens. The computed event share shows eligible_attributed_first_app_open / planning_deck_credited_outcomes = 60.0% for ad_64@scope_1013, meaning 126 eligible opens are 60.0% of the deck's credited figure, not that 210 credited opens are 60.0% of 126. The stated numbers are misattributed and the conclusion is unsupported.; The rationale says 'no in-force limit rows exist for area B or for the other ads,' but the limits list contains only ad-limit_424 and ad-limit_425, both for scope_1013; this statement is consistent with the data, but the plan also asserts area B is 'capped at $35' — the $35 figure comes from the scope max_spend_usd (scope_1014), not from an in-force limit row, so the wording conflates scope cap with limit rows.)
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
- Judge: 2/5 (The rationale claims the deck credited the video with 88 households and that only 64 of those 88 are confirmed completions. The facts show ad_28@scope_1015 has 88 qualifying outcomes and ad_29@scope_1015 has 64; the deck-credit ratio (72.73%) applies to ad_29, not ad_28. The claim that the still ad's 88 is inflated is unsupported and misattributes the deck credit.; The rationale says the still ad 'can absorb 4 more failures before breaching' — supported (additional_events_before_fail=4) — but also frames it as having 'the most room under the 10% limit.' In points-below-limit terms the Houston video has more room (4.12 vs 1.94), so 'most room' is inaccurate.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_28@scope_1015: +$72 (stopped by scope room); $73 left; ad_29@scope_1015: no room (scope room exhausted); ad_29@scope_1016: +$35 (stopped by scope room); $38 left

### case_557: PASS

- Decision: ad_51@scope_1018; $63 of $125 unallocated; 2 options evaluated.
- Judge: 5/5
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
- Judge: 4/5 (Rationale says ad_54 is "the only eligible placement," but ad_55@scope_623 is also fundable/eligible; the correct point is that ad_54 is the only funded placement and the West Coast scope (scope_624) is ineligible.; Rationale states the alternative ad's no-show rate as "19.0%" in the headroom sentence; the confirmed rate is 18.0% (19.0% is only the rate if one more event lands).)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_54@scope_623: +$130 (stopped by budget); $0 left; ad_55@scope_623: no room (budget exhausted)

### case_565: PASS

- Decision: ad_184@scope_239; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the only stated change is the added opening sentence and that the readout supports the newer ad, but the comparison's varied element is described as a caption adding a sentence before the original first sentence; the evidence does not establish that this is the sole difference between arms, so crediting the creative element is weakly supported.; The rationale states 'no results are pending' and 'all confirmed as of 2026-08-28,' which is consistent with the data, but it also asserts the readout 'supports the newer ad' as a clean single-element comparison when the varied-element attribution is not fully established.)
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
- Judge: 4/5 (Rationale calls ad_09 'the only eligible placement' and says its $125 'scope cap' is used, but ad_11@scope_627 is also fundable (12 confirmed outcomes, $62 ad cap room); the correct reason ad_11 gets nothing is the $125 budget being fully allocated, not ineligibility.; Rationale says ad_11's '$62 ad cap room cannot be used' — the cap room exists (cap_room_after_allocation_usd 62.0); it is simply not funded because the budget is exhausted, so the phrasing is misleading.)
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
- Judge: 4/5 (The creative recommendation for ad_13 (stripping the video and reusing it caption-only) is a media/asset change, not a wording change, and it recommends action on an excluded, unfunded variant; it is tangential to the client's single requested wording change.; The ad_13 recommendation cites the video segment CTA rate (2.06 per 100 starts) as support, but that segment is from a video that fails the placement rule and is not funded, so it is weak justification for a creative change.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 1}
- Step: allocation: ad_12@scope_1335: +$130 (stopped by budget); $0 left
- Step: excluded: ad_13@scope_1335 (not allowed: ad-limit_635 placement rule not met)

### case_571: WARN

- Decision: ad_23@scope_628; $68 of $135 unallocated; 2 options evaluated.
- Judge: 2/5 (The creative recommendation for ad_21 claims the cohort produced '670 claim starts' and that ad_23 'converted 60 of 495 starts (12.12%)'; the evidence shows 670 is ad_21's secondary denominator (rejected-eligible-area claims), not claim starts, and 495 is ad_23's secondary denominator, not starts. The 12.12% figure is the confirmed_eligible_gift_claim/gift_claim_started event share, not 60 of 495.; The recommendation credits ad_23's visible CTA/headline as the cause of its conversion, but no comparison changed that element alone; the only comparison is proposed, so causal attribution to the CTA or headline is unsupported.)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_23@scope_628: +$67 (stopped by ad cap); $68 left
- Step: excluded: ad_21@scope_628 (settled count of 0 qualifying outcomes at the cutoff)

### case_572: WARN

- Decision: ad_131@scope_1337; $0 of $120 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale quotes a line as if it were the shipped copy: 'Create a draft in the sandbox, then publish your first test campaign.' This text does not appear in the gate evidence or reference; the only supported copy is 'New to LinkedIn Campaign Manager? Use the sandbox exercise to take your first campaign from draft to published.'; The claim that the draft-to-publish step appears before the high-level benefit is asserted using that unsupported quote; the supported reference line does not establish an ordering of a draft-to-publish step versus a high-level benefit, so the ordering claim is not evidenced.)
- Reasons: J judge score 2/5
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
- Judge: 4/5 (Rationale says ad_33 is 'the only placement with room under its in-force cap' and that ad_34 'gets nothing because the budget is exhausted after Mumbai' — but ad_34 has $75 of in-force cap room (ad-limit_449) and is fundable; the real reason it is unfunded is the $150 budget being fully allocated to ad_33, not lack of cap room. The 'only placement with room' claim is contradicted by the facts.; Rationale says 'no pending audit or test result is outstanding before the 2026-05-16 deadline' — this is not supported by any provided evidence; the limits show a future release effective 2026-05-17 (after the deadline), which is fine, but the blanket 'no pending' assertion is an unsupported claim.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_33@scope_1027: +$150 (stopped by budget); $0 left; ad_34@scope_1028: no room (budget exhausted)

### case_575: PASS

- Decision: ad_34@scope_1029, ad_34@scope_1030; $40 of $150 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says 'both market caps are used up' as the reason for holding back $40, but the caps are per-variant/per-scope limits (ad-limit_450 caps ad_34@scope_1029 at $75, ad-limit_451 caps ad_33@scope_1029 at $75); the $40 unallocated is not explained by a cap on scope_1030, whose scope cap is $35 and is fully allocated. The stated reason is imprecise.; The rationale describes ad_33 as 'the multi-colour product showcase' and ad_34 as 'the burgundy-case studio shot' — these creative descriptions are not present in the provided facts, so the creative detail is unsupported.)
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
- Judge: 3/5 (Rationale says ad_108 'could absorb 7 more events before failing (0.26% if one more lands)' — the 0.26% figure is the rate if one more event lands, not the headroom; wording conflates the two, though both numbers appear in computed.; Rationale states 'the only in-force spend limit on the account ($70, ad-limit_124)' — the limit is scoped to ad_108/scope_632, not the whole account; overstates scope.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 4, 'get_delivery': 2, 'get_video_segments': 2}
- Step: allocation: ad_108@scope_632: +$70 (stopped by ad cap); $70 left
- Step: excluded: ad_107@scope_632 (settled count of 0 qualifying outcomes at the cutoff)

### case_579: PASS

- Decision: ad_210@scope_1342; $0 of $140 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale says the financial-services ad's "Read the guide" button is visible, but no gate evidence or delivery record confirms that button text; the only cited image detail is the cover label "Platform Engineering for Financial Services:".; The rationale states both arms settled on 2026-02-20, but the evidence only shows outcome_count_status "settled" and the as_of date; no explicit settlement timestamp is provided.)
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
- Judge: 4/5 (Rationale says delivery_2331 'ran on an ineligible Parbhani scope' — the extract's comparability shows in_case_scope true and scope_eligible 0, so 'ineligible scope' is defensible, but the extract's ad_id is ad_72 which is the funded Parbhani ad; the wording is slightly loose but not contradicted.; Rationale states the Nashik ad 'still has its full $150 cap room' — computed cap_room_after_allocation_usd is 150.0, supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 4, 'query_performance': 1, 'get_delivery': 1, 'inspect_creative': 2}
- Step: allocation: ad_72@scope_1347: +$150 (stopped by budget); $0 left; ad_71@scope_1348: no room (budget exhausted)

### case_584: PASS

- Decision: ad_42@scope_1033, ad_42@scope_1034; $45 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (The rationale says 'Both markets are now at their spend caps ($80 and $35)' — the caps are per ad/scope ($80 for ad_42@scope_1033, $35 for scope_1034), and the allocations do exhaust them, so this is supported, but the phrasing conflates market caps with ad caps.; The rationale says 'All outcome counts are settled, so the cost-per-order figures are final' — outcome_count_status is 'settled' for all options, so this is supported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_42@scope_1033: +$80 (stopped by scope room); $80 left; ad_41@scope_1033: no room (scope room exhausted); ad_42@scope_1034: +$35 (stopped by scope room); $45 left

### case_585: WARN

- Decision: ad_118@scope_1035, ad_118@scope_1036; $40 of $150 unallocated; 3 options evaluated.
- Judge: 2/5 (The deck-credit claim is wrong: the rationale says the getaway version's 234 credited outcomes are 66.67% of its 156 retained orders, but 234 is ad_118@scope_1035's retained outcomes and 66.67% is the ratio of retained orders to deck-credited outcomes (156/234), not 234/156. The stated comparison is unsupported and misattributes numbers.; The rationale says the sister-getaway version gets nothing because California's $75 scope cap is already fully used by the funded video, but ad_117@scope_1035 has its own ad-level cap of $75 and cap_room_after_allocation_usd of 75.0; the scope cap is not the binding reason given the evidence.)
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
- Judge: 4/5 (No specific timestamp cited for the go-live decision (the question asked for a timestamp, image detail, or line of copy; image detail is given, but no timestamp is provided); The proposed creative edit adds a 'Shop Now' cue or 'Air Monarch IV' label, but the plan also lists CTA (Shop Now) as held fixed — adding a 'Shop Now' cue risks duplicating/changing the CTA rather than holding it fixed; the 'Air Monarch IV' label option is cleaner; The proposed A/B test varies 'one new approved cue' but the creative recommendation's 'Shop Now' option conflicts with the held-fixed CTA, making the single-change claim ambiguous)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_ab_test': 1, 'get_delivery': 2}
- Step: allocation: ad_218@scope_1353: +$125 (stopped by budget); $0 left
- Step: excluded: ad_219@scope_1353 (not allowed: ad-limit_933 placement rule not met)

### case_589: PASS

- Decision: ad_50@scope_1037; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (The rationale states the Midwest ad's $62 approval 'cannot be used today' because it is 'local capacity that cannot be transferred' and 'the budget is already spent.' The non-transferability is supported by the limit reason, but the plan does not clearly note that ad_51@scope_1038 is fundable with $62 of in-force cap room; the only stated blocker is budget exhaustion, which is a defensible but somewhat vague justification rather than a clean statement of the available-but-unused capacity.; The rationale does not explicitly state the net contribution figure ($7,505.12 net value, $4.56 net per dollar) that the question's net_value objective centers on, though it does give cost per outcome and the outcome count.)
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
- Judge: 4/5 (The rationale says the earbuds ad (ad_123) 'gets nothing because New York's $77 room is already fully used by the video' — this is consistent with the cap, but the more direct reason is that ad_124 has higher net per dollar ($4.77 vs $2.61); the stated reason is not wrong but slightly imprecise.; The rationale's claim that the deck's credit for the earbuds ad is 'overstated' is supported by the 62.5% retained share, but the analyst applies this reasoning only to ad_123 and not to ad_124, which is a minor inconsistency in framing (though ad_124's numbers are used correctly).)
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
- Judge: 4/5 (The plan states the Mumbai cap is $60.00 'not the $106.00 scope cap' — the $106.00 is the scope max_spend, and the superseded limit was $98.00; the wording conflates the superseded ad cap with the scope cap, which is imprecise though the in-force $60.00 cap is correctly applied.; The creative recommendation for ad_33's image set is framed as a 'proposed_change' to keep the image, which is not a change; it is a hold-fixed note rather than a creative recommendation, slightly mislabeled.)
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
- Judge: 4/5 (The creative recommendation for ad_63 (adding an on-image CTA) is not tied to the client's question about explaining the first session more plainly, and its reason compares against the area B image rather than a controlled single-element change; it is a weakly supported creative suggestion rather than a tested comparison.; The new-creative-brief recommendation (ad_variant_id null) asserts the current area B image leads with a '$50,000 winner claim' and 'Play for BIG weekly prizes'; the $50,000 figure is not present in the provided evidence, so that specific claim is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 4, 'query_performance': 1, 'inspect_creative': 6, 'get_delivery': 3, 'get_video_segments': 3, 'get_ab_test': 2}
- Step: allocation: ad_63@scope_1445: +$50 (stopped by ad cap); $90 left; ad_64@scope_1446: +$80 (stopped by ad cap); $10 left
- Step: excluded: ad_164@scope_1445 (install_eligibility_rejection_rate 9.57% misses the <= 5% limit)

### case_601: PASS

- Decision: ad_13@scope_1361; $0 of $130 unallocated; 2 options evaluated.
- Judge: 3/5 (The creative recommendation cites a Dunkin' peer image detail (a young man holding a croissant sandwich and iced coffee with '$6 Meal Deal' text) and a Starbucks video's first-two-seconds content ('Coffee break?', CTA at 00:02) that are not present in the provided evidence; only CTR 3.52% and interaction rate 4.82% are supported for delivery_2348.; The second creative recommendation references ad_13's own video shots (00:04–00:07 scheduling UI, CTA at 00:07 of a 10-second video) that are not in the evidence.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_delivery': 2, 'inspect_creative': 5, 'get_video_segments': 1}
- Step: allocation: ad_13@scope_1361: +$130 (stopped by budget); $0 left; ad_12@scope_1361: no room (budget exhausted)

### case_602: PASS

- Decision: ad_131@scope_1047; $0 of $120 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor imprecision: the rationale says ad_131 is 'the only placement with an eligible organization,' but the evidence shows scope_1047 has eligible=1 while scope_1048 and scope_1049 have eligible=0; the claim is broadly consistent but the phrasing conflates ad variant with scope.; The rationale states 'New York and the second Texas scope have no eligible organizations' — supported by eligible=0 for scope_1048 and scope_1049, so this is fine, but it is slightly beyond the core efficiency question.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_131@scope_1047: +$120 (stopped by budget); $0 left; ad_132@scope_1047: no room (budget exhausted)

### case_603: WARN

- Decision: ad_67@scope_1050; $0 of $145 unallocated; 2 options evaluated.
- Judge: 2/5 (The rationale claims the breakdown that matters is 'fulfilled featured multipack orders per retailer order started' (9.09% vs 12.0%), but ad_68's 12.0% is higher than ad_67's 9.09%, which contradicts the conclusion that ad_67 is the efficient choice; the decision metric is cost per fulfilled order ($5.06 vs $9.56), not this share.; The rationale calls ad_67 'the only eligible placement,' but scope_1050 is eligible and both ad_67 and ad_68 are fundable on it; the ineligible scopes are scope_1051 and scope_1052, not ad_68.)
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
- Judge: 2/5 (The rationale claims the deck's credit for 224 outcomes is not the settled count and that only 140 are fulfilled featured multipack orders. This is wrong: for ad_68@scope_1053 the qualifying_outcomes are 224 (settled), and 140 is the outcome count for the competing ad_67@scope_1053. The 224 figure is the correct fulfilled featured multipack order count, so the analyst's dismissal of it is unsupported and contradicts the facts.; The rationale says the West Midlands cap is only $35 and the London cap of $72 is fully used, and that $38 stays unallocated because both market caps are exhausted. The $35 is the scope cap for scope_1054 (max_spend_usd 35.0), not a stated ad cap; the ad-limit records only cover ad_67 and ad_68 at scope_1053 with cap 72.0. The claim that both caps are exhausted is not supported for scope_1054 (no limit record given), and the reason for leaving $38 unallocated is misattributed.)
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
- Judge: 5/5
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
- Judge: 5/5
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 6}
- Step: allocation: ad_123@scope_1369: +$155 (stopped by budget); $0 left
- Step: excluded: ad_124@scope_1369 (not allowed: question placement rule not met)

### case_611: PASS

- Decision: ad_135@scope_1058; $0 of $125 unallocated; 4 options evaluated.
- Judge: 4/5 (The rationale says the zero-cap Northeast scope and the ineligible West Coast scope cannot be funded, but it does not name the West Coast scope (scope_1060) or note that it is ineligible; this is a minor vagueness, not an error.; The rationale correctly identifies ad_135@scope_1058 as the most efficient fundable option, but it does not explicitly state that ad_136@scope_1059 has a lower cost per outcome ($3.10) yet is unfundable due to the zero scope cap; this omission could mislead a reader into thinking ad_135 is the absolute most efficient option rather than the most efficient fundable one.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_135@scope_1058: +$125 (stopped by budget); $0 left; ad_136@scope_1058: no room (budget exhausted)
- Step: excluded: ad_135@scope_1059 (zero scope spend cap); ad_136@scope_1059 (zero scope spend cap)

### case_612: PASS

- Decision: ad_197@scope_1371; $0 of $145 unallocated; 2 options evaluated.
- Judge: 4/5 (The qualifying-outcome rule (one household after four eligible lines active and transfers complete within seven days of click) is not explicitly restated or applied in the rationale, though the success event is referenced; The follow-up test's held_fixed list includes 'copy' and 'video and cue' but the question requires keeping the currently approved cue, audience, placement, offer, destination, and CTA fixed; the proposed test varies CTA button text, which is consistent, but the plan's held_fixed omits explicit mention of the approved cue being fixed while listing 'copy' — minor ambiguity; The third creative recommendation attributes the CTA-isolation rationale partly to the price shot being 'where viewers act,' which is a reasonable inference from segment CTA rates but the causal link to the CTA test is weakly supported)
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
- Judge: 4/5 (Creative recommendation for 00:03.3–00:04.8 attributes the compliant sign-off and peak CTA to that window, but the gate evidence cites the purple board visible from 00:01.0 to 00:04.5 and the physical sign at the top; the peak-CTA claim itself is supported (1.47 per 100 starts), but tying the sign-off compliance specifically to that segment is a slight overreach.; The 'trim the closing shutter' and 'tighten the opening beat' recommendations are reasonable but the opening-frame recommendation's causal claim ('should recover attention') is speculative rather than evidence-backed.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 4, 'get_video_segments': 2}
- Step: allocation: ad_21@scope_1373: +$116 (stopped by ad cap); $19 left
- Step: excluded: ad_23@scope_1373 (not allowed: ad-limit_683 placement rule not met)

### case_617: PASS

- Decision: ad_92@scope_1066; $0 of $125 unallocated; 2 options evaluated.
- Judge: 4/5 (Minor wording error: the rationale defines a retained eligible order as kept through the 'exercise return window' — 'exercise' is not supported by the facts; it should be the return window.; The rationale states the New York ad 'lost on the primary metric' — this is a reasonable inference from the higher cost per outcome ($5.95 vs $3.96), but the plan does not note that ad_93's scope cap is $80 while its ad cap is $62, which is not required but would strengthen the spend-availability answer.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'inspect_creative': 2}
- Step: allocation: ad_92@scope_1066: +$125 (stopped by budget); $0 left; ad_93@scope_1067: no room (budget exhausted)

### case_618: PASS

- Decision: ad_41@scope_1447, ad_42@scope_1448; $0 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (Creative recommendations cite specific timestamps (00:01.0–00:02.8, 00:06.8, 00:07.8–00:08.8) and ad-content details (therapy-session dialogue, RCS carry-over, Quick Share legal text) that are not present in the provided facts; these are unsupported creative specifics.; The Texas creative recommendation proposes a second, separate change (Quick Share timing) that is not the single workflow-timing variable the proposed test isolates, and it is not tied to any evidence in the data.)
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
- Judge: 2/5 (The rationale claims the Battle Royale ad (ad_63) 'gets nothing because area A's $70 cap is already used,' but the cap is per-ad (ad-limit_474 caps ad_64 at $70; ad-limit_473 caps ad_63 at $70). ad_63 has its own $70 cap room and is fundable, so the stated reason for excluding it is unsupported.; The rationale says 'no other ad has an in-force limit,' which is false: ad_63 has an in-force limit (ad-limit_473, cap 70, effective 2026-09-15).)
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
- Judge: 4/5 (The rationale says 'holding the remaining budget' but also states 'No money stays unallocated ($0)' — the two statements are internally inconsistent (though the $0 unallocated figure itself matches the facts).; The rationale says the $130 budget is 'exhausted by the Colorado booking' as the reason Texas is unfunded, but Texas has its own separate in-force cap ($65) and scope cap ($115); the real constraint is the total $130 budget, not exhaustion of a shared pool — wording is slightly misleading though not a numeric error.)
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
- Judge: 4/5 (The comparison's 'held_fixed' list includes 'delivery date 2026-10-27', which does not appear anywhere in the provided facts (no delivery date is given for either delivery).; The comparison's 'held_fixed' list asserts 'ad copy and Download CTA (identical in the catalog for both ads)'; the facts do not state the copy or CTA text or that they are identical, so this is unsupported.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'inspect_creative': 5, 'get_ab_test': 2, 'get_delivery': 4, 'get_video_segments': 4}
- Step: allocation: ad_203@scope_1377: +$130 (stopped by budget); $0 left
- Step: excluded: ad_202@scope_1377 (not allowed: ad-limit_837 placement rule not met)

### case_628: PASS

- Decision: ad_81@scope_1449, ad_82@scope_1450; $10 of $160 unallocated; 3 options evaluated.
- Judge: 4/5 (The ad_82 creative recommendation (headline copy / visible ZIP check) is not tied to the client's specific question about ordering the ZIP check versus the basket example, and its rationale ('weaker of the two funded placements') is a weak basis for that specific element change; it is a plausible but not clearly requested recommendation.; The ad_81 creative recommendation's 'reason' asserts the phone shot currently shows the banner and produce with no ZIP check and that copy already asks viewers to check delivery — this creative detail is not present in the provided facts, so it is unsupported.)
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
- Judge: 4/5 (The ad_98 creative recommendation cites a 3.87% click-through rate as a reason to prefer Texas's visual, but CTR is not the success metric (cost per fulfilled first app order is), and the recommendation to 'keep the image and pair it with a first-order cue' is not a clean single-element comparison; it also does not clearly address the client's cue-position question for Texas.; The new-creative-brief recommendation proposes a new variant rather than isolating the cue position against current ad_97 copy, which slightly conflicts with the stated goal of isolating cue position; the comparison entry itself is well-formed.)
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
- Judge: 5/5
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
- Judge: 4/5 (The rationale states the Spanish variant's worst-case rate 'sits exactly at your 2% limit' and 'passes with no room to spare' — this is supported (worst_rate_pct 2.0, meets_limit true), but the plan does not explicitly state what evidence would change the decision (e.g., the pending secondary report arriving 2026-10-26 showing a rate above 2%), which the question explicitly requested.; The rationale credits the Spanish variant as 'the better buy' based on cost per outcome ($4.03 vs $8.05), which is supported by the comparison data; however, the plan's comparisons list is empty even though the rationale makes a cross-arm comparison claim — the claim itself is supported, so this is a minor presentation gap rather than an unsupported claim.)
- Reasons: all evidence, reasoning and decision checks passed.
- Step: tools: {'get_brief': 1, 'get_case_scopes': 1, 'get_ad_limits': 2, 'query_performance': 1, 'get_ab_test': 1, 'inspect_creative': 2}
- Step: D4 ('ad_191', 'scope_1462'): pending secondary funded on the client's stated bound (recomputed)
- Step: allocation: ad_191@scope_1462: +$140 (stopped by budget); $0 left; ad_107@scope_1462: no room (budget exhausted)

### case_643: WARN

- Decision: ad_107@scope_1464; $0 of $140 unallocated; 2 options evaluated.
- Judge: 2/5 (Best-case and worst-case misrouting rates for the Spanish variant from the pending audit (the plan gives 1.0%/3.0% but the audit handoff records 1 misroute among 98 adjudicated, not 100); Most additional misroutes the Spanish option can tolerate while staying at or below 2% (plan says 1, but with 1 of 98 and 2 unresolved the worst case is 3 of 100 = 3.0%, so zero additional misroutes are tolerable); Plan states the Spanish audit is '1 misroute among 98 adjudicated' but then computes best/worst as 1.0%/3.0% on a denominator of 100, which is inconsistent with the stated 98 adjudicated + 2 unresolved cohort; Plan claims the Spanish option 'can tolerate at most 1 additional misroute' — with 1 of 98 adjudicated and 2 unresolved, worst case is already 3 of 100 = 3.0%, so it tolerates zero additional misroutes)
- Reasons: J judge score 2/5
- Step: tools: {'get_brief': 1, 'get_case_scopes': 2, 'get_ad_limits': 3, 'query_performance': 1, 'get_ab_test': 1, 'get_delivery': 2, 'inspect_creative': 2}
- Step: allocation: ad_107@scope_1464: +$140 (stopped by budget); $0 left
- Step: excluded: ad_191@scope_1464 (live_mode_misrouting_rate pending at the cutoff)

