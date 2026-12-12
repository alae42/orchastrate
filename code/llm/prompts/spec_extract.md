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
 "booking": {"mode": "standard" | "indivisible_block" | "reservation" | "menu",
             "max_bookings": int or null,
             "quotes": [{"ad_id","scope_id","amount_usd","source"}],
             "menu": [{"name", "parts": [{"ad_id","scope_id","amount_usd","projected_outcomes",
                       "projected_secondary_events","projected_secondary_base"}], "excludes": [option names], "max_count"}],
             "menu_combined_secondary": bool, "menu_scope_limit_pct": number or null},
 "unit_values": [{"ad_id" or null, "value_usd", "before_incentive": bool, "effective_on": "YYYY-MM-DD" or null, "source"}],
 "incentive_per_outcome_usd": number or null,
 "shared_caps": [{"ad_ids": [...], "scope_ids": [...], "amount_usd", "effective_on", "source"}],
 "exclusions": [{"ad_id" or null, "scope_id" or null, "reason", "source"}],
 "creative_gates": [{"scope_id", "ad_ids": [...], "requirement", "source", "played_window_only": bool}],
 "secondary_bounds": [{"ad_id","scope_id","report_id","adjudicated","adjudicated_events","unresolved",
                       "max_events_per_unresolved","denominator","rule": "worst_case" | "best_case","source"}],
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
  "menu" only when the QUESTION ITSELF states projected counts for each option (orders, installs,
  uninstalls per option) and the options cannot be prorated ("three fixed booking options ... for 12
  qualifying orders from 20 installs", "cannot be prorated", a two-market bundle). Signed blocks,
  bookings or reservations whose results you must estimate from past performance are
  "indivisible_block" or "reservation", even when the question calls them fixed.
  One menu item per option, named as written; parts: one per ad and market it buys, with the amount,
  projected qualifying outcomes, and projected secondary events with the base they are counted over
  ("3 expected uninstalls from 20 installs" -> events 3, base 20); excludes: the options it overlaps
  or cannot be combined with ("The bundle overlaps both standalone buys"); max_count from "Buy each
  option at most once" (1). menu_combined_secondary: true when the secondary limit applies to the
  combined projected counts of what is booked. menu_scope_limit_pct: an extra cap on the projected
  rate "in every funded market", else null.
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
  for this buy", "do not fund the archive audience"), not ordinary performance judgments. Two test
  slots or arms that are mutually exclusive with each other are a test term (test.options), never
  an exclusion of the rollout ad.
- secondary_bounds: when the question gives counts for a secondary audit that is still pending
  ("98 have been adjudicated and two are unresolved", "each unresolved checkout can add at most one
  misroute", "the denominator stays 100", "0 misroutes among the 98") and says which case must meet
  the limit before spending ("Require the worst-case rate to be at or below the 2% limit"): one item
  per ad with adjudicated, adjudicated_events, unresolved, max_events_per_unresolved, denominator
  and rule ("worst_case" or "best_case"); report_id when the question or pack names it.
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
- outputs:
  - analyzed_comparison: true if the client asks about a completed test, comparison or its arms.
  - proposed_test: true if they ask to propose, sketch, draft, design or price a next test,
    experiment or follow-up, or ask for a "testable" change plus the result that would justify
    switching.
  - creative_recommendation: true if they ask for a NEW or CHANGED creative element: an edit, a
    cut, an opening shot, a line or sentence of copy to write or test, a timestamp for an edit, an
    idea borrowed from a peer. When the proposed test varies a creative element (opening shot,
    copy sentence, message, image), set BOTH proposed_test and creative_recommendation true: the
    recommendation states the change being tested.
    False when they only ask whether existing creative may run, travel to another placement or
    stay the same, or which message complies with a rule: that is answered in the rationale.
  - new_creative_brief: true if they ask for a new creative or a brief.
