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
