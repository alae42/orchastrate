Task: turn the client's request into a structured spec. Code will compute every metric and the
budget split from your spec, so extract the RULES and TERMS exactly; do not decide the allocation.

You get: the request row and question, the campaign brief, the case scopes, the campaign ads,
the spend-limit rows of the case scopes (each with `state`: in_force, superseded or future at
`as_of`, plus free-text `reason`), and visible A/B comparisons that touch the case.

Return this JSON object (omit nothing; use [] / null / false when not applicable):
{
 "task_types": subset of ["allocate","explain_pending","analyze_completed_ab","propose_ab_test",
   "creative_edit","new_creative_brief","peer_benchmark","peer_idea","engagement_target",
   "forecast","sensitivity","order_to_book","limit_headroom","language_check","audit"],
 "referenced": {"deliveries": [ids named in the question], "ads": [...], "comparisons": [...], "scopes": [...]},
 "booking": {"mode": "standard" | "indivisible_block" | "reservation",
             "max_bookings": int or null,
             "quotes": [{"ad_id","scope_id","amount_usd","source"}]},
 "unit_values": [{"ad_id" or null, "value_usd", "before_incentive": bool, "effective_on": "YYYY-MM-DD" or null, "source"}],
 "incentive_per_outcome_usd": number or null,
 "shared_caps": [{"ad_ids": [...], "scope_ids": [...], "amount_usd", "effective_on", "source"}],
 "exclusions": [{"ad_id" or null, "scope_id" or null, "reason", "source"}],
 "creative_gates": [{"scope_id", "ad_ids": [...], "requirement", "source", "played_window_only": bool}],
 "test": {"requested": bool, "result_needed_by": "YYYY-MM-DD" or null,
          "options": [{"name","scope_id","arms","per_arm_media_usd","one_time_fee_usd","total_cost_usd",
                       "needed_per_arm","available_per_arm","per_arm_per_day","start_date","review_days","source"}]},
 "outputs": {"analyzed_comparison": bool, "proposed_test": bool, "creative_recommendation": bool, "new_creative_brief": bool},
 "sub_questions": ["each distinct thing the client asks you to answer, in your own short words"],
 "extra_outputs": ["specific figures the client asks for, e.g. 'late orders the cohort could tolerate'"],
 "notes": "anything unusual that the fields above cannot express"
}

How to fill it:
- `source` is "question" or the limit_id (for example "ad-limit_713") that states the term.
- booking.mode: "indivisible_block" when the request says only complete/whole signed blocks can be
  booked (e.g. "No partial blocks", "Book at most one complete block at its signed amount").
  "reservation" when it offers full-budget reservations to compare on net value ("full-budget
  alternatives", "Use at most one"). Otherwise "standard". max_bookings: the stated maximum
  ("at most one" = 1), else null. quotes: one per bookable (ad, scope) taken from the IN-FORCE
  limit that states the signed amount (never a superseded/provisional or future one).
- unit_values: contribution per qualifying outcome when `outcome_value_usd` is empty, from the
  question or a limit reason ("Contribution is $9.20 per qualifying order ... before the per-order
  incentive" -> value 9.20, before_incentive true). Give every dated version with its
  effective_on; code keeps the latest one in force at as_of. ad_id null if it applies to all ads.
  If a value already "reflects" incentives/credits, before_incentive is false.
- incentive_per_outcome_usd: a per-outcome incentive stated in the question (the request column
  `incentive_cost_usd` already covers the usual case; repeat it if the question restates it).
- shared_caps: a cap shared by several ads/scopes ("The shared cap covers ad_135 and ad_136
  together"). List every dated version with its effective_on.
- exclusions: only explicit rules that forbid funding an ad or scope today (e.g. "Boston is closed
  for this buy", "do not fund the archive audience"), not ordinary performance judgments.
- creative_gates: requirements on what the creative must show/say to run in a placement, from the
  question or from IN-FORCE limit reasons ("must visibly show a light upper and contrasting Swoosh",
  "maximum 4-second video slot", "signed off only the English body copy"). One gate per
  requirement and placement; ad_ids = the ads it applies to (the limit's ad_id). played_window_only
  true when the text says to judge the footage that actually played.
- test: requested true if the client asks to propose/assess/price a test. options: every priced
  test slot (per-arm media floor, one-time setup/readout fee, recipients needed per arm, recipients
  available per arm, recipients assignable per arm per day, start date, review days after delivery).
  Terms can sit in the question or in an in-force limit reason. result_needed_by: the date the
  client needs the test result by, if stated ("can both arms report by January 31").
- outputs: analyzed_comparison true if the client asks about a completed test/comparison/arms;
  proposed_test true if they ask for a next test, follow-up, or what to test; creative_recommendation
  true if they ask for a creative edit, an idea, a cut, a line of copy, or which creative element to
  keep/change; new_creative_brief true if they ask for a new creative or a brief.
