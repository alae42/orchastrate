# Design decisions

A running log of the main design choices, why they were made, and what was rejected.
Written for the interview: each entry says what I decided, the evidence, and the alternative.

## D1. Code decides the allocation; the LLM supplies the rules it depends on

- **Decision:** Python code computes every number in the CSV (metrics, ranking, budget split,
  unallocated amount). The LLM reads natural language and media: it turns the request text and the
  free-text limit reasons into a structured spec, judges creative gates against image/video
  descriptions, and writes the comparisons, creative ideas and rationale.
- **Why:** A deterministic greedy allocator reproduces all 37 worked sample allocations exactly.
  LLM arithmetic would only add errors, and numbers must be auditable from cited records.
- **Rejected:** letting the LLM choose amounts (unverifiable, drifts), or a regex-only parser
  (the challenge says deterministic-only solutions score lower, and 329 of 500 question texts are
  distinct, with fine print that regexes would miss).

## D2. "What did we know at as_of?" visibility rules

- A delivery counts if `delivery_date <= as_of`.
- An outcome or secondary report counts if `reported_on <= as_of`. For each (delivery, event or
  metric) the latest visible snapshot wins (max `reported_on`, then the numeric id). A null count
  means **pending**; no visible report means **unavailable**.
- A spend limit is in force if both `effective_on` and `reported_on` are `<= as_of`; the latest one
  per (scope, ad) wins. Limits that start later are only cited as future terms.
- Ids sort by their numeric suffix (`outcome-report_10` comes after `outcome-report_9`).
- Example trap (sample case_01): `secondary-report_05` was published the day after the cutoff, so
  the Seattle text ad's uninstall rate stays pending even though the data file has a value.

## D3. Output file format

- Header exactly as published; one row per scored case, in input order.
- **LF line endings** and UTF-8 without BOM, as SUBMISSION.md requires. The sample CSVs in the
  checkout have CRLF, most likely added by git's autocrlf on Windows, so I follow the written contract.
- JSON cells are compact single-line arrays; `[]` when empty, `null` for pending, `0` for a
  measured zero.
- `decision_metrics_json` entries follow the majority shape of the worked samples (266 of 270 rows):
  `ad_variant_id`, `scope`, `spend_usd`, `qualifying_outcomes`, `primary`, `secondary`. I also add
  the secondary `numerator` and `denominator` (used in 4 sample rows) so every rate can be re-checked.

## D4. Providers and model ids

- DeepSeek for all text roles (cheap, OpenAI-compatible, JSON output); Gemini (free tier) only for a
  one-time description of the 88 images and videos, cached in `cache/creatives.json`.
- Model ids are never hardcoded: `.env` names them and `--check` lists what the keys can use.
  Both providers went through model renames in 2026, so hardcoded ids would have broken.

## D5. Allocation algorithm (greedy fill, whole dollars)

- **Fundable** = campaign ad (not a peer), eligible scope, primary result confirmed with at least one
  outcome, secondary rate confirmed and inside the limit, positive net value for net-value requests,
  more than $1 of room under its caps, and not excluded by a request rule.
- **Rank** by the client's objective: lowest spend per outcome (cost_per_outcome), highest net value
  per dollar (net_value), most outcomes per dollar (max_confirmed_outcomes). Ties: more outcomes,
  then lower ad id, then lower scope id. Ranking uses unrounded ratios.
- **Fill** each option in rank order with floor(min(budget left, scope room, ad cap, shared-group
  room)). Scope room is shared by all ads in the scope, which is why a capped best ad can leave room
  for the second ad in the same scope (samples case_16 and case_26).
- **Result:** 37/37 sample allocations and unallocated amounts match exactly (`tests/test_golden.py`).
- **Rejected:** proportional splits or "fund only the single best option": both fail the samples,
  which fill several placements up to their caps and leave the rest unallocated.
- Booking modes for "one complete block" and "reservation" requests project outcomes as
  floor(price x outcomes / spend) from the option's own history and book the best whole block.

## D6. Validator, safety net and fallbacks

- Every row is checked before it is written: allocations only on fundable options, whole dollars,
  never above an ad cap, scope cap, shared cap or the budget; `unallocated = budget - allocations`;
  decision metrics identical to the code-computed rows; every cited id exists and was published by
  `as_of`; analyzed comparisons use visible comparison and arm ids; proposed ones have
  `comparison_id: null` and a decision rule; video timestamps fall inside the video.
- If the LLM narrative fails, the bad parts are dropped and re-checked; if it still fails, the
  deterministic template row is used. A case never fails the run.
- `--no-llm` produces a complete, valid 500-row file from the same code path (kept as
  `runs/baseline_output.csv`). It is the floor the LLM version has to beat.

## D7. Evidence citations

- Citations follow the worked samples' templates: the case (goal, budget, cutoff, limit), each
  eligible scope with its cap, the outcome and secondary report behind every metric row (pending
  ones say when they are due and whether that is after the decision deadline), the limits that
  bound or block a candidate, and the deliveries of funded options. Narrative-cited records
  (A/B tests, video segments, ads, peer deliveries) are appended and validated like the rest.
- Retrieval steps (brief, scopes, performance, limits, A/B tests, segments, creatives) run as
  logged tool calls, so each trace shows what the agent looked at.

## D8. Request spec: the LLM extracts rules, code checks them

- **Decision:** one LLM call per case turns the question, the brief and the spend-limit texts into a
  typed `RequestSpec` (booking mode, quotes, contribution values with effective dates, shared caps,
  exclusions, creative gates, test terms, requested outputs, sub-questions).
- **Checks before use:** ids must exist and belong to the case; every amount must literally appear in
  its cited source (question or limit id); limit-sourced terms take the limit's own dates; terms not
  in force at `as_of` are dropped; a quote that cites a superseded or provisional limit is replaced by
  the in-force one (test: case_54 cites ad-limit_714 $156, code books ad-limit_713 $150).
- **Why:** the 500 questions have 329 distinct texts and the rules hide in free text; an LLM reads
  them reliably, but a wrong number would silently move money, so code gets the last word.
- **Rejected:** regex-only parsing (brittle across 329 phrasings, and scored lower by the rules).

## D9. Creative gates are conservative

- In-force limit texts that say what the creative must show ("light upper and contrasting Swoosh",
  "maximum 4-second video slot", "English body copy only") are found by stripping 30+ boilerplate
  sentence patterns; 51 cases have one. Superseded and future limits never gate.
- The LLM judges each (ad, placement) against cached image/video descriptions, the played window and
  the copy's script; "false" or "unknown" sets that placement's cap to 0 for today.
- **Why conservative:** funding a creative the publisher has not cleared is a hard failure; leaving
  money unallocated is explainable. The trace records every verdict and its evidence.

## D10. One-time vision cache instead of per-request vision calls

- 88 media files (60 images, 28 videos) are described once with Gemini (images inline, videos via the
  Files API, OpenCV frames as fallback) and stored in `cache/creatives.json` with the true video
  duration from OpenCV. Every request reuses the cache.
- **Why:** the same 88 creatives serve 500 requests; describing them once is ~88 calls instead of
  thousands, makes runs reproducible (frozen descriptions), and keeps the text model cheap.

## D11. Narrative from a precomputed evidence pack

- The narrative model receives every number it may need, computed in code: points of room under the
  limit, rate if one more event lands, outcomes per $100, net per dollar, cap room left, combined totals
  of funded options, pending report dates versus the decision deadline, clean A/B pools, video segment
  CTA per 100 starts, peer comparability. It may still call the retrieval tools and `calc`.
- Comparisons and creative ideas are emitted only when the request asks (30 of 37 worked samples have
  none). Test cost/feasibility fields are injected by code, never written by the model.
- **Why:** the worked rationales quote exactly these derived numbers; precomputing them removes LLM
  arithmetic errors and keeps the text auditable.

## D12. Evaluator design

- Independent re-derivation from the raw data rather than trusting the agent's own numbers: metrics
  recomputed from raw reports, caps re-read from limits, citations re-checked against `as_of`, numbers
  in free text traced to the evidence pack. Hard failures make a case FAIL; soft issues WARN.
- Calibrated on the 37 worked samples (allocations, metrics, evidence-ref recall, output presence) and
  tested against deliberately broken plans (overspend, funding a failing option, a citation published
  after the cutoff, a wrong metric value), which it must fail.
