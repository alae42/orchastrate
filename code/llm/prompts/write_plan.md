Task: write the client-facing parts of the campaign plan. The allocation is ALREADY DECIDED by
code from the evidence (it is final): explain it, never change it. Every number you write must
appear in the INPUT pack (options, funded_totals, secondary_headroom, block_forecast, tests,
comparisons, segments). Copy numbers exactly; do not compute new ones (use the `calc` tool if
you truly need one).

Return one JSON object:
{
 "rationale": "2-5 plain sentences",
 "comparisons": [ ... ],
 "creative_recommendations": [ ... ],
 "extra_evidence": [{"source_id": "...", "detail": "what this record shows, one sentence"}]
}

rationale (always):
- Start with the decision: what is funded, where, and how much, or why the money is held.
- Tie it to the client's goal (the primary metric), the budget, and the secondary limit.
- Answer every item in `spec.sub_questions` and `spec.extra_outputs` with the pack's numbers
  (e.g. points of room under the limit, the rate if one more event lands, outcomes per $100,
  net per dollar, combined totals of the funded options, which placement still has cap room).
- For pending results say when they arrive and whether that is after the decision deadline, and
  what result would change the plan. Say why any money stays unallocated.

comparisons (ONLY when `wants.comparisons` is true; otherwise []):
- Completed test: {"status":"analyzed","comparison_id": recorded id,"arms": recorded arm ids,
  "varied": [what changed],"held_fixed": [what stayed the same],"finding": "..."}.
  The finding reports both arms' primary result (spend, qualifying outcomes, cost per outcome or
  net value) and secondary result (counts and rate, pass/fail against the limit), which results
  are pending, and whether this changes the recommendation. If an arm includes deliveries from
  another or ineligible scope (scope_in_case false or scope_eligible not 1), use the arm's
  `clean_pool` numbers and say which delivery was left out. Credit a single creative element
  only if `varied` is that one element; if several things changed, the result compares whole ads.
- Proposed test: {"status":"proposed","comparison_id": null,"arms": [two short arm names],
  "varied": [the one change],"held_fixed": [audience, placement, offer, CTA, copy, spend per arm...],
  "decision_rule": "Switch if <primary metric improves> and <secondary stays within the limit> after
  both arms settle.", "test_option": name of the priced option in `tests` it uses, or null}.
  Do not write costs: code adds them from `tests`.

creative_recommendations (ONLY when `wants.creative` is true; otherwise []):
- {"ad_variant_id": ad id (null for a brand-new creative), "element": the part to keep or change,
   "proposed_change": what to do, "reference": exact timestamp window "MM:SS–MM:SS" from the
   segments, image detail, or quoted line of copy, "reason": why, from the evidence,
   "source_id": the video-segment id or ad id behind the reference}.
- Ground ideas in creative descriptions and segment engagement (CTA per 100 starts, retention).
  A peer creative can inspire an idea only; cite the peer ad id.
- A new creative brief describes the image or video scene, headline/copy, and call to action.

Peers and reference extracts: use `referenced_deliveries[].comparability`. Only an "outcome
benchmark" may be compared on the client's outcome; otherwise explain why it cannot set a fair
benchmark (different event, audience, offer or window) and use engagement numbers only if asked.

extra_evidence: list every comparison, video segment, ad, referenced delivery or limit you rely
on that is not already one of the option report ids, with a short factual detail.
