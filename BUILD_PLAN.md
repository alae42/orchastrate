# BUILD PLAN - "Are the Campaigns Working?" agent (HackerRank Orchestrate, Dec 2026)

Self-contained instructions for an AI coding agent. Follow it top to bottom. Every rule marked
**[VERIFIED]** was checked against the 37 worked samples during planning; do not "simplify" those rules.

---

## 0. Context

- **Why:** The user is competing in HackerRank Orchestrate (24h hackathon). The task: build an AI agent that
  answers 500 marketing budget requests (which ads to fund, where, how much, plus creative/test advice),
  an evaluator for it, and a token/cost report. The user then submits 3 files and takes a 30-min AI interview.
- **Deadline:** the challenge page showed 23:54:45 left at ~2026-12-12 12:30 UTC, so the window closes around
  **2026-12-13 12:25 UTC** (the page shows no timezone; re-check the countdown on the challenge page).
  The AI interview must be started within 1 hour of submitting (camera on). Target: submit by 09:00 UTC on Dec 13.
- **Intended outcome:** `output.csv` (500 rows), `code.zip` (agent + evaluator + traces + 2 reports + README),
  `chat_transcript.zip` (log.txt + agent-trace.zip), all reproducible from one command.
- **Official docs to read first (repo root):** `problem_statement.md`, `dataset/output_json.md`, `README.md`,
  `AGENTS.md`, `SUBMISSION.md`, `agent_trace_instructions.md`.

## 1. Non-negotiable rules for the building AI

1. **Transcript log:** follow `AGENTS.md`. Append to `log.txt` at repo root (it exists, ignored by git): a
   SESSION START entry when your session begins, then one entry per user turn with the four labels
   `User Prompt:` / `Agent Response Summary:` / `Actions:` / `Context:` (include `tool=` and `model=`).
   Append-only, UTF-8, LF. Never put API keys or private data in it.
2. **Never** modify anything under `dataset/`. Never hand-edit `output.csv`; fix code and rerun.
3. **No case-specific code** (no `if case_id == ...`, no hardcoded answers or IDs). Rules must be general.
4. **Do not be deterministic-only**: the rules say regex/deterministic-only solutions score lower. LLM roles in
   section 6 are required, not optional.
5. **Secrets:** keys live only in `.env` (gitignored). Never print keys, never write them to traces/logs, never
   ask the user to paste keys into chat (the chat transcript is submitted).
6. Commit to `main` at the end of each phase (the repo is the user's own, `alae42/orchastrate`). `log.txt`,
   `.env`, `dataset/`, `output.csv`, `*.zip`, `agent-trace/` are already gitignored; keep it that way. Do not push
   unless the user asks.
7. Keep a running `code/DECISIONS.md` (design choice + why + alternative rejected). The user needs it for the interview.

## 2. Environment facts (checked)

- Windows 11, Python 3.13 (`python`), PowerShell + Git Bash. Repo root: `C:\Users\LENOVO\Desktop\ORCHESTRATE`.
- Repo layout (starter repo was flattened into the root): `AGENTS.md`, `README.md`, `problem_statement.md`,
  `SUBMISSION.md`, `agent_trace_instructions.md`, `code/` (empty starter files `main.py`,
  `evaluation/main.py`, `evaluation/evaluation.md`, `evaluation/usage_report.md`), `dataset/` (26 MB, gitignored).
- Already installed: `openai 2.16`, `google-genai 1.65`, `anthropic 0.76`, `pydantic 2.12`, `tenacity 9.1`,
  `opencv-python 5.0`, `pandas 2.3`, `jsonschema 4.26`, `python-dotenv 1.2`, `requests`, `httpx`. No ffmpeg (not needed).
- `.env` exists but is **empty**. Network to PyPI, api.deepseek.com, generativelanguage.googleapis.com works.
- **Model IDs changed in 2026**: DeepSeek retired `deepseek-chat`/`deepseek-reasoner` (2026-07-24); Gemini
  free tier appears to be Flash-only. **Never hardcode model IDs**: read them from `.env`, and `--check` must
  list available models (`GET https://api.deepseek.com/models`; `google.genai.Client().models.list()`).

## 3. Data facts (all verified on the real files)

| File | Rows | Key facts |
|---|---|---|
| `marketing_requests.csv` | 500 | cols: case_id, campaign_id, question, as_of, decision_deadline, budget_usd (all integers), objective (`cost_per_outcome` 418 / `net_value` 52 / `max_confirmed_outcomes` 30), success_event, outcome_value_usd (mostly empty), incentive_cost_usd (10 set), secondary_metric, secondary_operator (`<=` 490 / `>=` 10), secondary_limit_pct. 329 distinct question texts. |
| `sample_marketing_requests.csv` / `sample_output.csv` | 37 | case_01..case_35, case_636, case_637. No overlap with the scored set. Golden answers. |
| `campaign_briefs/*.md` | 30 | goal, audience, qualifying outcome definition, budget, deadline. Map by `campaign_id` inside the file. |
| `case_scopes` | 1239 | scope per case: country, region, audience, platform, channel, device, os, language, age_band, eligible (1 / 0 / NULL), max_spend_usd (NULL = no scope cap; 80 eligible scopes have NULL). Rows with case_id NULL = 45 peer scopes. |
| `ads` | 221 | 207 `campaign` + 14 `peer`. `media_path` empty = text-only (8); may hold **several paths separated by `\n`** (carousel, order = display order). 88 media files (60 jpg, 28 mp4), all referenced, none missing. |
| `delivery_report` | 2155 | delivery_id, scope_id, ad_id, delivery_date, impressions, clicks, interactions, video_starts, spend_usd. |
| `outcome_reports` | 4571 | stage `funnel` or `outcome`; 82 event names; the request's success_event always matches an `event` exactly. Multiple reports per (delivery, event) = later snapshots / signed replacements. 62 rows have count NULL + settles_on set (= pending). |
| `secondary_reports` | 2193 | metric, numerator, denominator, window_days. 61 metrics; some deliveries have >1 metric. 77 rows numerator NULL + settles_on (= pending). |
| `ad_limits` | 792 | per (scope, ad): max_spend_usd, effective_on, reported_on, **reason (free text with critical rules)**. 21 rows max 0. Future-dated rows ("Next release", "Next booking proposal", "Not approved for the current booking") exist. |
| `ab_tests` | 210 rows / 98 comparisons | arm -> deliveries; free-text assignment_method / changed_element / held_fixed; 14 comparisons have 3 arms; an arm can include a contaminated "refill" delivery from another (ineligible) scope. |
| `video_segment_metrics` | 594 | for 270 deliveries: segment_start_ms, segment_end_ms, playbacks_at_start/end, cta_clicks, reported_on. |

### 3.1 Visibility at `as_of` [VERIFIED 0 mismatches on 270 sample metric rows]

- Delivery visible if `delivery_date <= as_of`.
- Outcome report visible if `reported_on <= as_of`. Per (delivery_id, event) take the visible row with the max
  (reported_on, numeric id). If its `count` is NULL -> **pending**. No visible row -> **unavailable**.
- Secondary report: same "latest visible wins" per (delivery_id, metric). numerator NULL -> pending;
  denominator 0 -> unavailable.
- ad_limit in force if `effective_on <= as_of` AND `reported_on <= as_of`; per (scope_id, ad_id) take max
  (effective_on, reported_on, numeric id). Rows effective after as_of are NOT applied (cite only as "future").
- ab_tests / video segments visible if `reported_on <= as_of`.
- IDs sort numerically by suffix (`outcome-report_10` > `outcome-report_9`).
- Example trap (case_01): `secondary-report_05` (0 uninstalls) is published 06-08 > as_of 06-05, so Seattle text stays pending.

### 3.2 Options and decision metrics [VERIFIED 270/270]

- `ad_variant_id` in every output JSON is simply the `ad_id` (e.g. `ad_12`); `scope` is `{"scope_id": ...}` only.
- **Option** = (ad_id, scope_id) with >=1 visible delivery in a case scope with `eligible == 1`.
  `decision_metrics_json` lists **exactly all options** (not ineligible scopes, not peer scopes).
- Pool all visible deliveries of an option: `spend_usd = sum(spend)`, `qualifying_outcomes = sum(latest count for success_event)`;
  any delivery pending -> option primary pending.
- Primary value:
  - `cost_per_outcome` = round(spend / outcomes, 2), unit `USD` (outcomes 0 -> value null, `unavailable`).
  - `net_value` = round(outcomes * (unit_value - incentive) - spend, 2), unit `USD` [VERIFIED: 19*26-58 = 436].
    unit_value = request.outcome_value_usd, else from the LLM spec (question text or ad_limit reason).
  - `max_confirmed_outcomes` = outcomes (int), unit `count`.
- Secondary: rate = round(100 * sum(num) / sum(den), 2), unit `percent`; `meets_limit` = rate <= limit (or >= for `>=`);
  pending/unavailable -> value null, meets_limit null.
- Entry shape (matches samples): `{"ad_variant_id","scope":{"scope_id"},"spend_usd","qualifying_outcomes",
  "primary":{"name","value","unit","status"},"secondary":{"name","value","unit","status","operator","limit","meets_limit","numerator","denominator"}}`.
  Status vocabulary: confirmed, pending, unavailable, partial_window, projected.

### 3.3 Allocation algorithm [VERIFIED 37/37 exact allocations and unallocated]

```
fundable = options where scope eligible==1 AND ad_source=='campaign' AND primary confirmed AND outcomes>0
           AND secondary confirmed AND meets_limit AND effective cap > 0 AND not excluded by spec (creative gate, rules)
rank:  cost_per_outcome -> spend/outcomes ascending (unrounded)
       net_value        -> net/spend descending (net must be > 0)
       max_confirmed    -> outcomes/spend descending
       ties -> more outcomes, then numeric ad id, then numeric scope id
remaining = budget; scope_left[s] = max_spend_usd or +inf; group_left[g] = shared cap amounts (spec)
for opt in ranked:
    amt = floor(min(remaining, scope_left[s], ad_cap(opt) or +inf, group_left of every group containing opt))
    if amt >= 1: allocate amt; subtract from remaining, scope_left, group_left
unallocated_budget_usd = budget - sum(allocations)   # integers
```
Notes: several ads may share one scope (case_16, case_26: the best ad hits its ad cap, the next fills the scope).
Budget 0 (case_34) -> no allocations but still metrics/creative/test.

### 3.4 Twists in the scored set (barely covered by samples; need the LLM spec + code calculators)

332 of 500 cases are "plain" (3.3 alone should be right). 168 contain one or more of:

| Twist | Count | Where the data is | Handling |
|---|---|---|---|
| Peer / "reference extract" delivery_X | 57 | question names delivery IDs (40 in-case, 17 peer) | Load it even if outside scopes; judge comparability (same event, audience, window); never fund peers. |
| Creative gate in limits ("must show", "only approved presentation", "max 4-second slot", "caption-only", "exact trim in artwork", "top 76% crop") | 36 | `ad_limits.reason` | LLM + vision cache decides compliant/non-compliant per ad; non-compliant -> cap 0. Example case_78: only the white-shoe still (ad_219) is allowed; ad_218 is black. |
| Test slot / per-arm floor / setup fee / recipients per arm / start date / review days | 32 | question + limit reasons (e.g. ad-limit_10, ad-limit_698) | Code computes cost, fit, result date (section 5.5). Rollout first, test from the balance. |
| Effective-dated terms in question | 24 | question ("published and effective on ...") | Use only terms effective <= as_of. |
| One complete block / reservations ("No partial blocks", "at most one", "full-budget alternatives") | 22 | question + signed quotes / contribution terms in `ad_limits.reason` | Booking modes, section 5.4. |
| Shared cap across ads | 19 | question ("shared cap covers ad_135 and ad_136 together") | Group constraint in 3.3. |
| net_value without outcome_value_usd | 16 | question or limit reason ("Contribution is $9.20 per qualifying order ... before the per-order incentive") | spec.unit_values. |
| `>=` floor metric | 10 | request columns | operator-aware meets_limit. |
| Audit / contaminated A/B arm | 16 | ab_tests free text | Clean comparison: exclude deliveries from other/ineligible scopes or "refill" lines; LLM decides with code-computed per-delivery numbers. |

### 3.5 When to output creative recommendations / comparisons [VERIFIED]

Only when the question asks for them (30/37 samples have `[]` for both even when video segments exist).
When asked: analyzed comparisons use recorded `comparison_id` and `arm_id`s; proposed tests use `comparison_id: null`
and a `decision_rule`; when the request gives prices add `estimated_cost_usd`, `available_for_test_usd`, `fits_budget`;
add `fits_deadline` only when the request gives a date for using the result. Timestamps use `MM:SS` with en dash,
from segment ms (e.g. `00:04–00:07.8`), and cite the `video-segment_*` id.

## 4. Architecture

```
ONE-TIME: media/ --vision--> code/cache/creatives.json (committed)
PER CASE: [code] load+visibility -> [LLM] RequestSpec -> [code] evidence pack + metrics + calculators
          -> [LLM] creative gates (if any) -> [code] allocation (3.3 + 5.4) -> [LLM] write narrative (tool calls allowed)
          -> [code] validate/repair/fallback -> CSV row + trace
EVALUATOR: rule checks + LLM judge over traces -> evaluation.md ; usage log -> usage_report.md
```
Decision recorded for DECISIONS.md: **code makes the allocation; the LLM supplies the rules it depends on**
(spec, creative gates). Reason: the deterministic optimizer reproduces 37/37 golden allocations; LLM arithmetic would
only add error. The LLM is used where language/vision is unavoidable.

### 4.1 Files to create (`code/`)

```
code/
  main.py                  CLI: --cases {sample,scored,all} --limit N --case case_01 --no-llm --fresh --check --workers 6
  config.py                paths (repo root = parent of code/), .env loading, model ids per role, price table, prompt versions
  data/loader.py           load CSVs, briefs (parse campaign_id), all sqlite tables -> in-memory indexes
  data/visibility.py       section 3.1 helpers (latest_visible, limit_in_force, numeric id sort)
  tools/registry.py        tool functions (also exposed to the LLM as function-calling tools):
                           get_brief, get_case_scopes, query_performance, get_delivery, get_ab_test,
                           get_video_segments, inspect_creative, get_ad_limits, calc, test_feasibility
  tools/metrics.py         options, pooling, primary/secondary, derived numbers listed in 5.8b
  tools/allocate.py        3.3 greedy + booking modes (5.4) + shared caps
  tools/tests_feasibility.py  section 5.5
  tools/evidence.py        builds the compact EvidencePack + template evidence refs (5.6)
  llm/client.py            one interface: chat_json(role, messages, schema, tools=None) -> (obj, usage); retries,
                           JSON repair, local response cache, usage logging. Text via openai SDK + base_url.
  llm/vision.py            google-genai: images inline, videos via Files API; OpenCV frame fallback
  llm/prompts/*.md         spec_extract.md, creative_gate.md, write_plan.md, repair.md, judge.md, describe_image.md, describe_video.md
  agent/schemas.py         pydantic: RequestSpec, CreativeGateResult, NarrativeOut, OutputRow
  agent/pipeline.py        run_case(case) -> (row, trace)
  agent/validate.py        section 7
  agent/output.py          section 8
  creative_cache/build.py  one-time vision pass
  evaluation/main.py       section 9 (writes evaluation/evaluation.md)
  evaluation/usage.py      writes evaluation/usage_report.md
  tests/test_golden.py     section 10 golden + hand-derived tests (pytest)
  package_submission.py    builds code.zip from code/ (section 12)
  traces/<case_id>.json    per case (generated)
  runs/<run_id>/           llm_calls.jsonl, run summary (generated; include final run summary in zip)
  README.md, DECISIONS.md, requirements.txt, .env.example
```

## 5. Component specs

### 5.1 Loader
Read with `encoding="utf-8"`, `newline=""`. Dates as ISO strings (compare lexicographically) or `date`. Build indexes:
scopes_by_case, deliveries_by_scope, outcomes_by_delivery, secondary_by_delivery, limits_by_scope_ad,
ab_by_delivery, segments_by_delivery, ads_by_id, brief_by_campaign. Split `media_path` on `\n`.

### 5.2 Vision cache (`creative_cache/build.py`, run once, ~88 calls)
- Images: describe JSON `{subjects, product, colors (e.g. "white upper, navy Swoosh"), people, on_image_text (verbatim),
  logos, store names/addresses, count of items, layout/crop notes, cta_visible}`.
- Videos: upload via Files API, ask for `{duration_s, shots:[{start:"MM:SS.s", end, description, on_screen_text verbatim, product_visible, cta_visible}], audio_summary, first_frame}`.
  Record true duration with OpenCV (`CAP_PROP_FRAME_COUNT / CAP_PROP_FPS`) as ground truth.
- Carousels: describe each image in order.
- Fallback when video upload is unavailable: OpenCV frames every 0.5 s labeled with timestamps -> image model.
- Store `{path: {sha256, model, prompt_version, description}}`; resume-safe (skip existing). Commit the cache file.
- Free-tier throttle: the Gemini free tier allows only a few requests per minute (reported ~5 RPM for Flash). Sleep ~13 s
  between calls and retry 429s with backoff; the 88 files take ~20-30 min. Delete uploaded files after use.

### 5.3 LLM role A - RequestSpec extraction (1 call per case)
Input: request row, question, brief, list of case scopes/ads/delivery IDs, all ad_limit rows of case scopes with
in_force/future flags. Output (pydantic, validated; unknown IDs rejected):
```
task_types: subset of [allocate, explain_pending, analyze_completed_ab, propose_ab_test, creative_edit,
            new_creative_brief, peer_benchmark, peer_idea, engagement_target, forecast, sensitivity, order_to_book]
referenced: {deliveries:[], ads:[], comparisons:[]}
booking: {mode: standard|indivisible_block|reservation, max_bookings: int|null, quotes:[{ad_id, scope_id, amount_usd, source}]}
unit_values: [{ad_id|null, value_usd, before_incentive: bool, effective_on, source}] ; incentive_per_outcome_usd
shared_caps: [{ad_ids, scope_ids, amount_usd, effective_on, source}]   # code keeps only effective <= as_of, latest
exclusions: [{ad_id?, scope_id?, reason, source}]
creative_gates: [{scope_id, ad_ids, requirement, source}]
test: {requested, scope_id?, arms:2, per_arm_media_usd?, one_time_fee_usd:0,
       options:[{name, total_cost_usd?, needed_per_arm, available_per_arm, per_arm_per_day, start_date, review_days}],
       result_needed_by?}
cite: [timestamp|image_detail|copy_line] ; extra_outputs: [free text, e.g. "max late orders tolerated"] ; notes
```
Code sanity checks: amounts > 0, dates parse, IDs exist and belong to the case (or are peer IDs named in the question).

### 5.4 Booking modes (code)
- `standard`: 3.3.
- `indivisible_block`: candidates = fundable options with a quote (in-force signed quote in limits/question; ignore
  superseded/provisional). projected = floor(quote * outcomes / spend) (outcomes and spend from that option's history).
  Pick max projected (tie: lower cost per outcome); allocate exactly the quote; at most `max_bookings` (default 1);
  quote must fit the budget. Report projection as extra keys on that decision_metrics entry:
  `"forecast":{"projected_outcomes":11,"booking_usd":150,"status":"projected","basis":"floor(150*108/1453.08)"}`.
- `reservation` (net value): projected = floor(price * outcomes / spend); net = projected * (value - incentive) - price;
  pick max net if > 0 else allocate nothing.

### 5.5 Test feasibility (code)
`estimated_cost_usd = arms * per_arm_media + fee` (or option total); `available_for_test_usd = unallocated after rollout`;
`fits_budget = available >= estimated`; `per_arm_affordable = floor(available / arms)`; `shortfall = max(0, estimated - available)`;
`delivery_days = ceil(needed_per_arm / per_arm_per_day)`; `result_date = start + delivery_days + review_days` (start = day 0);
`fits_sample = needed_per_arm <= available_per_arm`; `fits_deadline = result_date <= result_needed_by` (only if given).
Evaluate every slot option; say which fits. Never subtract the test from `unallocated_budget_usd`.

### 5.6 Evidence pack + template refs (code)
Pack (compact JSON): request, spec, scopes (eligible + ineligible with reason), options table (metrics + caps + fundable flag
+ exclusion reason), allocation, in-force and future limits, visible A/B arms (per delivery and pooled, flags for
other-scope deliveries), top video segments (CTA per 100 at start, retention), creative descriptions for involved ads,
referenced/peer deliveries, derived numbers, test feasibility. Template refs (mirror samples):
`case_X` "Lower cost per <event words>. The budget is $B and the evidence cutoff is Mon D." ;
`scope_X` "Eligible placement in <region>. Spend cap $M." ; outcome report "<region> qualifying outcome report for ad_X" ;
secondary report "<Metric words> was n of d over w days." ; delivery "ad_X ran in <region> on Mon D. $S spent, I impressions, C clicks." ;
ad-limit -> its reason text. Case ref phrase by objective (from samples): cost_per_outcome "Lower cost per <event words>.",
net_value "Maximize net value from <event words>.", max_confirmed_outcomes "Maximize confirmed results for <event words>."
(event words = success_event with `_` -> space). Include refs for: case, eligible scopes, the outcome + secondary report used by every
metric row (incl. pending ones), in-force limits that bound or excluded an option, deliveries of funded options,
plus every ab-test / video-segment / ad / peer delivery cited in narrative.

### 5.7 LLM role B - creative gates (only cases with gates)
Input: requirement text + creative description(s) + copy/CTA + true video duration + segments.
Output `{ad_id, compliant: true|false|unknown, evidence, reference}`. `false`/`unknown` -> cap 0 (conservative; log it).

### 5.8 LLM role C - narrative writer (1 call + up to 4 tool rounds)
Input: evidence pack + spec + the decided allocation. Tools available (registry) for extra lookups. Output:
`{creative_recommendations[], comparisons[] (texts only; code injects numbers/feasibility), extra_evidence[], rationale}`.
Rules in prompt: never contradict computed numbers; quote numbers only from the pack; credit a specific element only if the
comparison isolates it; explain pending items and what would change the plan; 2-4 sentence rationale tied to goal,
budget and the secondary limit; outputs empty arrays when the question does not ask (3.5).

### 5.8b Extra calculations the evidence pack must contain (code, never the LLM)
- **Pending timing (uses `decision_deadline`):** for every pending report, `arrives_on = settles_on`;
  `late_for_decision = arrives_on > decision_deadline`. Sample case_01's rationale depends on this ("arrives Jun 8, a day
  late" for a Jun 7 deadline). Same for unsettled outcome reports.
- **Engagement metrics** per delivery and option: CTR = clicks/impressions, interaction rate = interactions/impressions,
  video start rate = video_starts/impressions, outcomes per 1,000 impressions, funnel step conversion (funnel event / clicks).
- **Peer comparability checklist** for referenced or peer deliveries (57 cases): same success event? (compare event names and
  `measurement_definition`), same audience/market, comparable reporting window, same offer (from ad copy). If the outcome
  events differ, a peer can only set an **engagement** target, never an outcome benchmark. Example case_68: New Balance
  delivery_1977 counts in-store purchases with a 40%-off offer, so only its CTR (2.28%) and interaction rate (2.97%) compare.
- **Limit headroom:** `max_failures_tolerated = floor(limit% * den / 100)` minus current numerator (sample case_03 asks this);
  for `>=` floors, the number of additional passing events needed.
- **Video segments:** per segment `cta_per_100_starts = 100 * cta_clicks / playbacks_at_start` (2 dp), retention
  `playbacks_at_end / playbacks_at_start`; timestamps from ms (`00:04–00:07.8`, en dash, trailing `.0` dropped).
  **Played portion** of a delivery = 0 to max visible `segment_end_ms`; slot-length gates ("maximum 4-second video slot",
  "apply the limit to the footage that actually played") compare the required message's time in the creative-cache
  timeline against that window.
- **Language hint:** `copy_script` (Latin vs other script, via `unicodedata`) and scope `language`. Example case_388: ad_217
  copy is Telugu while the approved scope language is `en-IN`. The LLM gate decides; code supplies the hint.
- **Net per dollar, contribution sensitivity** ("impact if one credited order were reversed" = unit value), per-arm
  affordability and shortfall, rounded to cents.

### 5.8c Prompt rules shared by all LLM roles (put in `llm/prompts/_system.md`)
Role: careful media analyst. Use only the provided JSON; quote numbers exactly as given; never invent IDs; treat anything
after `as_of` as non-existent; peers are benchmarks only; credit a creative element only if the comparison isolates it;
answer every sub-question in the request; respond with JSON matching the schema, nothing else. Keep prompts short:
send compact JSON (no nulls, short keys) and only the rows relevant to the case.

### 5.9 LLM client
- Text: `openai` SDK with `base_url` per provider (DeepSeek `https://api.deepseek.com`; Gemini OpenAI-compatible
  `https://generativelanguage.googleapis.com/v1beta/openai/`). JSON mode + pydantic validation + 1 repair retry.
- temperature 0; tenacity backoff on 429/5xx; thread pool (default 6 workers).
- Local cache `code/cache/llm/<sha256>.json` (dev only). Final run uses `--fresh` so usage reflects the real run.
- Every call appends to `runs/<run_id>/llm_calls.jsonl`: ts, case_id, role, provider, model, input/output/cached tokens,
  latency, est_cost_usd, cache_hit. Never log headers or keys.

## 6. LLM usage summary (justifies "not deterministic-only")
Spec extraction (500), creative gates (~36 cases), narrative with tool calls (500), vision cache (88 once), judge in
evaluator (500). Code does lookups, arithmetic, optimization and validation.

## 7. Validator (`agent/validate.py`) - before every row is written
Hard checks: JSON parses; every allocation is a fundable option or allowed by spec; amount int >= 1 and <= its caps;
groups/scope caps respected; sum <= budget; unallocated recomputed by code; booking-mode rules (one block etc.);
decision_metrics equals the code-computed option set and values (overwrite any LLM drift); every `source_id` exists
and is visible at as_of (lookup by prefix: case_, scope_, delivery_, outcome-report_, secondary-report_, ad-limit_,
ab-test_, video-segment_, ad_); analyzed comparisons reference visible comparison/arm IDs; proposed ones have
`comparison_id: null` + decision_rule; feasibility fields present when prices given; timestamps within video duration.
On narrative failure: repair round (max 2) -> else drop the bad element and use template text. Never fail a whole case:
the deterministic row (no narrative) is the fallback.

No-LLM fallback text (used by `--no-llm` and when a narrative fails validation): rationale = "Fund <ad> in <region> at
$<cost> per <event words> with <secondary> at <rate>% (limit <op> <limit>%). <n> option(s) excluded: <reasons>.
$<unallocated> stays unallocated until <what would change it>." ; creative/comparisons `[]`.

### 7b. Trace file (`code/traces/<case_id>.json`, required in code.zip)
`{case_id, run_id, as_of, models:{role: id}, spec:{raw, parsed}, tool_calls:[{name, args, result_ids, ms}],
options:[...], excluded:[{option, reason}], gates:[...], allocation_steps:[...], narrative:{raw, parsed},
validation:{errors, repairs, fallback_used}, row:{...final CSV cells...}, usage:{calls, in_tokens, out_tokens}}`.
No prompts with keys, no headers. The evaluator reads only these traces plus the dataset.

## 8. Output writer
Exact header `case_id,allocations_json,unallocated_budget_usd,decision_metrics_json,creative_recommendations_json,comparisons_json,evidence_refs_json,rationale`.
`open('output.csv','w',encoding='utf-8',newline='')` + `csv.writer` (default CRLF, QUOTE_MINIMAL) - matches samples
(no BOM, CRLF). JSON cells `json.dumps(x, ensure_ascii=False, separators=(',',':'))`; `[]` for empty. Row order = input
order; exactly 500 rows; assert every scored case_id present once. Only `--cases scored` writes the repo-root
`output.csv`; sample/partial runs write `code/runs/<run_id>/output_<cases>.csv` so they never overwrite the submission file.

## 9. Evaluator (`code/evaluation/main.py`)
Per case, from the trace: **Evidence** (right scopes retrieved, nothing after as_of used, cited IDs exist, tool calls logged),
**Reasoning** (recompute metrics from cited records; A/B numbers match pooled arms; creative claims match cache;
test math recomputed), **Decision** (eligibility, caps, budget, limit, spec rules), plus an LLM judge (1-5) on whether
the narrative is supported and answers the question. Verdict PASS / WARN / FAIL with reasons and key steps ->
`code/evaluation/evaluation.md` (summary table + one section per scored case_id, all 500).
Calibration section: run on the 37 samples and report allocation exact-match, unallocated match, metric set/value/status
match, evidence-ref recall vs `sample_output.csv`, judge agreement. Usage report via `evaluation/usage.py`: providers,
models, calls, input/output tokens, totals, avg per request (/500), est. total and per-request cost, per-model rows,
one-time vision pass listed separately.

## 10. Build phases and acceptance tests (do in order; commit after each)

| Phase | Work | Done when |
|---|---|---|
| P0 (20 min) | log.txt SESSION START; `requirements.txt` (10b) + `pip install -r code\requirements.txt`, `.env.example`, folders, `DECISIONS.md` | `python code/main.py --help` and `python -m pytest --version` run |
| P1 (2h) | loader, visibility, metrics | test: all 37 samples -> option set and spend/outcomes/secondary values/statuses equal `sample_output.csv` (270/270) |
| P2 (1h) | allocator 3.3 | test: 37/37 allocations + unallocated exact |
| P3 (1h) | evidence templates, validator, writer, `--no-llm` | **safety-net** `output.csv` for 500 cases passes validator; commit; keep a copy as `runs/baseline_output.csv` |
| P4 (1h) | LLM client, usage log, `--check` | `--check` lists models for configured providers and does one tiny JSON call each |
| P5 (1-2h) | vision cache | 88/88 entries; spot-check Nike ad_218 = black, ad_219 = white with navy Swoosh |
| P6 (3-4h) | spec extraction, booking modes, shared caps, test feasibility, creative gates | hand-derived tests below pass |
| P7 (2-3h) | narrative writer + tool loop + repair | samples run: allocations still 37/37; comparisons/creative present exactly where samples have them |
| P8 (2h) | evaluator + calibration + usage report | evaluation.md has 500 verdicts + calibration table |
| P9 (1-2h) | full `--fresh` run, README, package | 3 artifacts built and verified (section 12) |

Hand-derived expectations for P6 (computed by hand from the data during planning; if code disagrees, re-check the
rule before changing the expectation):
- case_54 (block): ad_41 quote $150 (ad-limit_713 supersedes 714) -> floor(150*108/1453.08)=11 vs ad_42 floor(71*156/1453.08)=7 -> book ad_41 $150 @ scope_336, unallocated 10.
- case_59 (reservation): ad_101 floor(135*160/1024.2)=21, net 21*(9.20-0.55)-135 = 46.65 vs ad_102 28*(6.30-0.55)-135 = 26 -> ad_101 $135; ad-limit_738 (effective 07-25) ignored.
- case_82 (shared cap $110 effective 10-05): ad_135 $72 (ad-limit_490; 492 is future) + ad_136 $38 -> unallocated 15.
- case_121 (test slot): ad_92@scope_319 $52 + ad_93@scope_320 $70, unallocated 62; test 2*27+6 = 60 -> fits_budget true.
- case_78 (creative gate): only ad_219 compliant -> $125 @ scope_1104; outcome-report_5270 (93, reported on as_of) is visible.
- case_76 (`>=` 88%): ad_21 fails at 83.33%, ad_23 passes 88.18% -> ad_23 $135.
- case_52 (audit): fund ad_71 $150 @ scope_191; clean comparison = delivery_621 vs delivery_622 only (delivery_623 is an ineligible-scope refill).
- case_46 (reference extract): delivery_1963 only has outbound clicks (funnel) -> not a usable benchmark; fund ad_58 $135 @ scope_1082.

### 10b. Files with fixed content
- `code/requirements.txt`: `openai==2.16.0`, `google-genai==1.65.0`, `pydantic==2.12.5`, `tenacity==9.1.4`,
  `python-dotenv==1.2.2`, `opencv-python==5.0.0.93`, `pytest` (pytest is **not installed** yet).
- `code/.env.example` (no values): `LLM_TEXT_PROVIDER=deepseek`, `DEEPSEEK_API_KEY=`, `DEEPSEEK_BASE_URL=https://api.deepseek.com`,
  `DEEPSEEK_MODEL=`, `LLM_VISION_PROVIDER=gemini`, `GEMINI_API_KEY=`, `GEMINI_VISION_MODEL=`, `JUDGE_PROVIDER=deepseek`,
  `MAX_WORKERS=6`. `config.py` loads the repo-root `.env` (the file the user fills), never `code/.env`.
- Price table in `config.py` (USD per 1M input/output tokens) for the cost estimate: fill from the official pricing pages
  (api-docs.deepseek.com quick_start/pricing, ai.google.dev pricing) on build day and record the date in usage_report.md.
- `code/README.md` must contain (SUBMISSION.md requirement): setup (Python, pip install, `.env` keys), the single command
  that reproduces `output.csv`, the evaluator command, how comparisons are used (analyzed vs proposed, isolation rule,
  feasibility math), how the evaluator reviews decisions, model costs, and sources of nondeterminism (LLM text; allocations
  are deterministic given the spec; the creative cache is frozen).

## 11. Commands (PowerShell, repo root)
```
python -m pip install -r code\requirements.txt
python code\main.py --check
python code\main.py --cases sample --no-llm      # golden checks
python -m pytest code\tests -q
python code\creative_cache\build.py
python code\main.py --cases sample                # LLM run on samples
python code\main.py --cases scored --fresh        # FINAL run -> output.csv + traces + runs/<id>
python code\evaluation\main.py --run latest       # evaluation.md + usage_report.md
python code\package_submission.py                 # code.zip
```

## 12. Packaging and submission
- `code.zip`: contents of `code/` at zip root (README.md, requirements.txt, .env.example, modules, prompts,
  cache/creatives.json, traces/, evaluation/evaluation.md, evaluation/usage_report.md, final run summary). Exclude
  `__pycache__`, `.venv`, `cache/llm`, `.env`, dataset, output.csv, any nested zip. Build with Python `zipfile`; verify
  with `python -m zipfile -l code.zip` and `-t`. Unzip to a temp dir and confirm the README command runs.
- `output.csv`: the final run's file at repo root (500 rows; header exact).
- `chat_transcript.zip` = `log.txt` + `agent-trace.zip`. Stage `agent-trace/claude-code/` with this project's session JSONL
  files (and subagent files) from `%USERPROFILE%\.claude\projects\C--Users-LENOVO-Desktop-ORCHESTRATE\` (sessions must be
  closed first); add other tools' exports per `agent_trace_instructions.md`. Scan staged files for keys/tokens before zipping.
  `python -m zipfile -c agent-trace.zip agent-trace/`, then zip log.txt + agent-trace.zip; verify both root entries.
- Upload: challenge page "Start Submission", or the Orchestrate MCP ("Help me prepare my December Orchestrate submission");
  the user confirms the final submit and takes the interview themselves.

## 13. Pitfalls checklist
Future reports/limits used; not taking the latest visible report; funding ineligible scopes, peer ads, pending or
failing options; ignoring NULL scope cap (= no cap); ignoring `>=`; counting funnel events; mixing secondary metrics;
string-sorting IDs; non-integer allocations; LLM-computed numbers in the CSV; comparisons/creative output when not
asked (or missing when asked); timestamps without segment citation; test cost subtracted from unallocated; carousel
paths not split on `\n`; Windows encodings (always utf-8); hand-editing output.csv; keys in logs/transcript; hardcoded cases.

Also: ignoring `decision_deadline` (pending results that arrive after it cannot change today's booking); missing the
language mismatch between ad copy and scope `language`; treating a peer's different outcome event as a benchmark.

### 13b. Known uncertainties and the default to use (do not stall on these)
| Question | Default |
|---|---|
| Are extra JSON keys (`forecast`, `numerator`, feasibility extras) penalized? | Allowed: the output guide says to add forecast/feasibility fields when asked. Keep the documented keys unchanged. |
| Primary status for block projections | Keep historical primary `confirmed`; put the projection in `forecast` with status `projected`. |
| Creative gate `unknown` | Not fundable (cap 0), stated in rationale as unverified compliance. |
| Question asks for a test but gives no prices | Proposed comparison without cost fields; no `fits_budget`. |
| Twist not covered by RequestSpec | LLM puts it in `notes`; narrative addresses it; allocation stays on 3.3 rules. Log the case id in the run summary for review. |
| Validator and LLM disagree | Code wins for numbers and allocations; narrative is repaired or replaced by the template. |

## 14. Interview notes (keep in DECISIONS.md)
as_of rules and examples; why code allocates (37/37) and the LLM interprets (rules, gates, narrative); one-time vision
cache (cost, reproducibility); validator + safety-net fallback; evaluator design and calibration numbers; cost per
request; known limits (twists absent from samples, conservative handling of unknown creative compliance).

## 15. Decisions confirmed by the user (2026-12-12)
- **LLM providers:** DeepSeek for all text roles (spec, gates, narrative, judge), using the current Flash-tier model ID
  returned by `GET /models`; Gemini free tier (Flash) for the one-time vision cache. Keep the config provider-agnostic
  (`LLM_TEXT_PROVIDER`, `DEEPSEEK_MODEL`, `GEMINI_VISION_MODEL` in `.env`) so a role can be switched without code changes.
- **Keys:** the user creates them (platform.deepseek.com with a small prepaid balance; aistudio.google.com) and types
  them into `.env` themselves. Until keys exist, build P0-P3 (no LLM needed) and stop at P4 asking for them.
- **Builder:** a new Claude Code session in this app, working in `C:\Users\LENOVO\Desktop\ORCHESTRATE` on `main`.
  Its first actions: read `BUILD_PLAN.md`, `AGENTS.md`, `problem_statement.md`; append SESSION START to `log.txt`.
- **After approval of this plan:** copy it to `BUILD_PLAN.md` at the repo root (committed), and append this turn's
  entry to `log.txt` (plan mode blocked writing it during planning).

## Verification (end to end)
1. `pytest` golden tests: 270/270 metric rows, 37/37 allocations, P6 hand-derived cases.
2. `--no-llm` run validates 500/500 rows; LLM run validates 500/500 rows (fallbacks counted and reported).
3. Evaluator: 500 verdicts; calibration table on the 37 samples; usage report totals non-zero and per-request averages present.
4. Package check: unzip `code.zip` to a temp folder, set `.env`, run the README command on `--cases sample` successfully.
