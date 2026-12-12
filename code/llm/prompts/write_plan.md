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

rationale (always): written for the client, 3-6 short sentences, about 60-140 words.
- Plain English. Name ads and places the way a client would ("the Seattle video", "Boston text
  ad"), not internal labels such as "ad_13@scope_29"; record ids belong in extra_evidence. An id
  is fine only when the client's question uses it.
- Start with the decision: what is funded, where, and how much, or why the money is held.
- Give the one or two numbers that decide it (the primary metric, and the secondary rate against
  its limit). Do not restate every metric of every option.
- Answer every item in `spec.sub_questions` and `spec.extra_outputs`, briefly, with the pack's
  numbers (e.g. points of room under the limit, the rate if one more event lands, outcomes per
  $100, net per dollar, combined totals of the funded options, which placement has cap room).
- For pending results say when they arrive and whether that is after the decision deadline.
  Say why any money stays unallocated. Leave out facts the client did not ask about.
- `outcome_count_status` "settled_zero" means the count IS settled at 0 (cost per outcome is
  undefined, which is the only reason the primary shows "unavailable"); a condition such as "only if
  the cohort has a settled count of zero" is met. "pending" means reconciliation is still open: a
  dashboard placeholder 0 is not a settled count.
- An option with `secondary_bound` has a pending audit the client gave counts for: report its
  best_rate_pct and worst_rate_pct, max_additional_events (more events it can absorb and still meet
  the limit), which bound the client's rule uses, and the evidence that would change the decision.
- When `allocation.mode` is "menu", the client offered fixed booking options: name the option(s)
  booked, their planned counts (block_forecast) and why the other combinations lost (fill_steps).

comparisons (ONLY when `wants.comparisons` is true; otherwise []):
- Completed test: {"status":"analyzed","comparison_id": recorded id,"arms": recorded arm ids,
  "varied": [what changed],"held_fixed": [what stayed the same],"finding": "..."}.
  The finding (1-3 sentences) reports both arms' primary result (cost per outcome or net value)
  and secondary result (rate, pass/fail against the limit), any pending result, and whether this
  changes the recommendation. If an arm includes deliveries from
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
on that is not already one of the option report ids, with a short factual detail. When the question
asks about a second metric that an option lists under extra_secondary_metrics (a separate audit or
review), cite that report id here.
