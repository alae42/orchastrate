# Token usage and cost report

Run: `20261213T082550Z-scored` (llm mode), 500 requests, the run that wrote the submitted `output.csv`.
Prices (USD per 1M tokens, `llm/prices.json`) from the providers' official pricing pages, checked 2026-12-12:

- deepseek deepseek-flash: input 0.3, cached input 0.006, output 1.2 (peak rate)
- gemini gemini-3.5-flash-lite: input 0.3, cached input 0.03, output 2.5
- gemini gemini-3.6-flash: input 0.75, cached input 0.075, output 3.75
- gemini gemini-3.8-flash: input 0.75, cached input 0.075, output 3.75
- gemini gemini-4-hydrogen: input 1.5, cached input 0.075, output 7.5

deepseek bills 0.5 times the peak rate outside its weekday peak windows (01:00-04:00 and 06:00-10:00 UTC); each call is priced at the rate in force at its timestamp.
Free-tier calls cost nothing; Gemini calls are priced here at the paid rate. Thinking tokens count as output tokens.

## Agent run (per-request roles: spec, creative gate, narrative)

| Provider | Model | Role | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | gate | 111 | 235,260 | 118,016 | 52,029 | 287,289 | 0.0492 |
| deepseek | deepseek-flash | narrative | 732 | 4,875,528 | 2,340,608 | 533,000 | 5,408,528 | 0.7071 |
| deepseek | deepseek-flash | spec | 501 | 1,664,129 | 1,039,616 | 2,780,365 | 4,444,494 | 1.7650 |
| **Total** | | | **1,344** | **6,774,917** | **3,498,240** | **3,365,394** | **10,140,311** | **2.5213** |

Per request (divided by the number of requests in the run):

- Model calls: 2.69
- Input tokens: 13,550; output tokens: 6,731; total tokens: 20,281
- Estimated full cost: $0.00504 per request; $2.5213 for the run ($2.5197 from cached `--fresh` responses + $0.0016 new calls in this run)
- Responses served from the local cache: 1342 (0 for a `--fresh` run)

1342 of 1344 responses came from the local response cache, filled by an earlier `--fresh` run of the same pipeline whose prompts were unchanged. Every table above and below reports each call's full generation cost ($2.5213 for the agent run, $0.00504 per request; new incremental spend in this cached re-run was $0.0016).

By provider and model:

| Provider | Model | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | 1,344 | 6,774,917 | 3,498,240 | 3,365,394 | 10,140,311 | 2.5212 |
| **Total** | | **1,344** | **6,774,917** | **3,498,240** | **3,365,394** | **10,140,311** | **2.5212** |

_Note: each table sums its 4-decimal rounded row costs, so single-row (`$2.5212`) and multi-row (`$2.5213`) agent totals differ by `$0.0001` rounding._

## One-time media passes (cached in `cache/creatives.json` and `cache/rule_checks.json`)

| Provider | Model | Role | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | rule_check | 96 | 182,676 | 61,056 | 70,884 | 253,560 | 0.0610 |
| gemini | gemini-3.5-flash-lite | describe_image | 32 | 43,226 | 0 | 8,109 | 51,335 | 0.0332 |
| gemini | gemini-3.5-flash-lite | describe_video | 18 | 32,173 | 0 | 13,525 | 45,698 | 0.0435 |
| gemini | gemini-3.5-flash-lite | rule_check | 79 | 348,914 | 0 | 14,636 | 363,550 | 0.1413 |
| gemini | gemini-3.6-flash | describe_image | 16 | 21,676 | 0 | 19,369 | 41,045 | 0.0889 |
| gemini | gemini-3.6-flash | describe_video | 2 | 7,116 | 0 | 4,533 | 11,649 | 0.0223 |
| gemini | gemini-3.8-flash | describe_image | 6 | 8,168 | 0 | 5,309 | 13,477 | 0.0260 |
| gemini | gemini-3.8-flash | rule_check | 2 | 2,663 | 0 | 1,545 | 4,208 | 0.0078 |
| gemini | gemini-4-hydrogen | describe_image | 6 | 9,150 | 0 | 7,233 | 16,383 | 0.0680 |
| gemini | gemini-4-hydrogen | describe_video | 8 | 23,392 | 0 | 24,568 | 47,960 | 0.2193 |
| **Total** | | | **265** | **679,154** | **61,056** | **169,711** | **848,865** | **0.7113** |

Logged across all passes: 88 media descriptions (88 active, 0 superseded) and 177 rule-check calls (48 active in `rule_checks.json`, 129 superseded/abandoned across earlier passes); active results are cached and reused by every request.

Cache provenance: `88` active entries in `cache/creatives.json` (`47` also carry an offline IDE `revised` audit pass at `$0` external API billing), and `48` active ad-level rule-check calls produced `92` cached rule-pair entries across `47` distinct ads in `cache/rule_checks.json`. Active media API cost: `$0.5253` (`$0.1860` superseded).

## Evaluator LLM judge (not part of producing output.csv)

| Provider | Model | Role | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | judge | 500 | 1,409,910 | 274,048 | 54,867 | 1,464,777 | 0.2041 |
| **Total** | | | **500** | **1,409,910** | **274,048** | **54,867** | **1,464,777** | **0.2041** |

Judge cache hits: 500 of 500 calls served from cache ($0.2041 cached + $0.0000 live = $0.2041 full cost).

## Overall

| Provider | Model | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | 1,940 | 8,367,503 | 3,833,344 | 3,491,145 | 11,858,648 | 2.7863 |
| gemini | gemini-3.5-flash-lite | 129 | 424,313 | 0 | 36,270 | 460,583 | 0.2180 |
| gemini | gemini-3.6-flash | 18 | 28,792 | 0 | 23,902 | 52,694 | 0.1112 |
| gemini | gemini-3.8-flash | 8 | 10,831 | 0 | 6,854 | 17,685 | 0.0338 |
| gemini | gemini-4-hydrogen | 14 | 32,542 | 0 | 31,801 | 64,343 | 0.2873 |
| **Total** | | **2,109** | **8,863,981** | **3,833,344** | **3,589,972** | **12,453,953** | **3.4366** |

Per request (500 requests): Agent `$0.00504`/req (`$2.5213`); Agent + active one-time media amortized (`$0.5253`) `$0.00609`/req; Overall incl. superseded media passes + judge `$0.00687`/req (`$3.4366`).

