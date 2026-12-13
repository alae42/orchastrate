# Token usage and cost report

Run: `20261213T020511Z-scored` (llm mode), 500 requests, the run that wrote the submitted `output.csv`.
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
| deepseek | deepseek-flash | gate | 110 | 233,689 | 117,248 | 51,810 | 285,499 | 0.0489 |
| deepseek | deepseek-flash | narrative | 693 | 4,618,115 | 2,285,696 | 484,857 | 5,102,972 | 0.6476 |
| deepseek | deepseek-flash | spec | 502 | 1,668,515 | 1,042,816 | 2,781,880 | 4,450,395 | 1.7661 |
| **Total** | | | **1,305** | **6,520,319** | **3,445,760** | **3,318,547** | **9,838,866** | **2.4626** |

Per request (divided by the number of requests in the run):

- Model calls: 2.61
- Input tokens: 13,041; output tokens: 6,637; total tokens: 19,678
- Estimated full cost: $0.00493 per request; $2.4626 for the run ($2.4341 from cached `--fresh` responses + $0.0286 new calls in this run)
- Responses served from the local cache: 1268 (0 for a `--fresh` run)

1268 of 1305 responses came from the local response cache, filled by an earlier `--fresh` run of the same pipeline whose prompts were unchanged. Every table above and below reports each call's full generation cost ($2.4626 for the agent run, $0.00493 per request; new incremental spend in this cached re-run was $0.0286).

By provider and model:

| Provider | Model | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | 1,305 | 6,520,319 | 3,445,760 | 3,318,547 | 9,838,866 | 2.4626 |
| **Total** | | **1,305** | **6,520,319** | **3,445,760** | **3,318,547** | **9,838,866** | **2.4626** |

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

Run once (88 media descriptions, 177 rule-check calls); cached and reused by every request.

## Evaluator LLM judge (not part of producing output.csv)

| Provider | Model | Role | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | judge | 500 | 1,408,693 | 227,200 | 56,258 | 1,464,951 | 0.2117 |
| **Total** | | | **500** | **1,408,693** | **227,200** | **56,258** | **1,464,951** | **0.2117** |

## Overall

| Provider | Model | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |
|---|---|---|---|---|---|---|---|
| deepseek | deepseek-flash | 1,901 | 8,111,688 | 3,734,016 | 3,445,689 | 11,557,377 | 2.7353 |
| gemini | gemini-3.5-flash-lite | 129 | 424,313 | 0 | 36,270 | 460,583 | 0.2180 |
| gemini | gemini-3.6-flash | 18 | 28,792 | 0 | 23,902 | 52,694 | 0.1112 |
| gemini | gemini-3.8-flash | 8 | 10,831 | 0 | 6,854 | 17,685 | 0.0338 |
| gemini | gemini-4-hydrogen | 14 | 32,542 | 0 | 31,801 | 64,343 | 0.2873 |
| **Total** | | **2,070** | **8,608,166** | **3,734,016** | **3,544,516** | **12,152,682** | **3.3856** |

