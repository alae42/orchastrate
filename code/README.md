# Campaign budget agent ("Are the Campaigns Working?")

For each marketing request the agent decides which ads to fund, where, and how much, using only the
evidence published by the request's `as_of` date. It also explains pending results, analyzes completed
A/B comparisons, proposes tests with cost and timing checks, and suggests creative edits when asked.

Design in one line: **code computes and decides; the LLM reads language and media.** Architecture-wise,
this is a **fixed-stage hybrid pipeline with tool-calling during narrative synthesis** rather than an
unconstrained ReAct loop: retrieval order, `as_of` cutoff filtering, metric pooling, and budget
optimization are deterministic Python stages so cutoff rules and arithmetic cannot drift, while the
narrative LLM can call retrieval tools and a `calc` tool for extra lookups. Every number in
`output.csv` (metrics, ranking, budget split, unallocated amount, test cost) comes from Python. The LLM
turns the request's fine print into a structured spec, judges creatives against placement rules, and
writes the comparisons, creative ideas and rationale. A validator checks every row; the deterministic
plan is always the fallback.

## Setup

Requires Python 3.11+ (built and run on 3.13, Windows 11).

```bash
# From a flat code.zip extract alongside dataset/ (or prefix with code/ from a repo checkout):
python -m pip install -r requirements.txt
cp .env.example .env             # in the extract root (or REPOSITORY ROOT for a checkout)
```

`.env` (next to `dataset/`, never committed; `config.py` auto-detects both a flat `code.zip` extract and a `code/` repo checkout):

| Variable | Purpose |
|---|---|
| `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL` | text roles: request spec, creative gates, narrative, evaluator judge |
| `SPEC_MODEL`, `GATE_MODEL`, `NARRATIVE_MODEL`, `JUDGE_MODEL` | optional per-role lists of `provider:model`, tried in order when one runs out of quota or balance; the judge runs as its own role, without reasoning |
| `GROQ_API_KEY`, `GROQ_TPM` | optional free-tier provider (fallback for the spec); `GROQ_TPM` caps request size to its per-minute token limit |
| `GEMINI_API_KEY`, `GEMINI_VISION_MODEL` | media only: one-time descriptions (`cache/creatives.json`) and rule checks (`cache/rule_checks.json`); a comma-separated list moves to the next model when one's free-tier daily quota runs out |
| `RULE_CHECK_MODEL` | optional vision model for the targeted rule checks (the run used `deepseek:deepseek-flash`; descriptions stay on Gemini) |
| `REASONING_OFF_ROLES` | roles that call the text model without reasoning (the run used `narrative,judge`) |
| `LLM_TEXT_PROVIDER`, `<ROLE>_PROVIDER`, `MAX_WORKERS` | optional switches |

Model ids are never hardcoded. `python main.py --check` (or `python code/main.py --check` from a checkout) lists the models your keys can use and makes
one tiny JSON call with every text model the run would use and the first media model. The dataset is read from `dataset/` next to the code.

The submitted run used `DEEPSEEK_MODEL=deepseek-flash` for every text role, with
`SPEC_MODEL=deepseek:deepseek-flash,groq:openai/gpt-oss-120b` and
`JUDGE_MODEL=deepseek:deepseek-flash,groq:qwen/qwen3.8-27b` (DeepSeek V4 Pro did not fit the budget).
`GEMINI_VISION_MODEL` listed Gemini 3.8 Flash (8 calls), 3.6 Flash, 4 Hydrogen and the Flash-Lite models; each cache entry records the API model that wrote it. In a real-world production setup without free-tier daily caps, `creative_cache/build.py` would run a single stronger vision model uniformly across all 88 files; under free-tier limits that pushed 50/88 onto Flash-Lite, we audited and upgraded the 47 sketchy/incomplete entries offline (`revised` field, `$0` external API billing, while `usage_report.md` logs all 88 original Gemini API calls). Prices for the cost report are in `llm/prices.json`, dated, with sources.

## Reproduce `output.csv` (one command)

```bash
# Flat code.zip extract (or prefix with code/ from a repo checkout):
python main.py --cases scored --fresh
```

This writes `output.csv` next to `dataset/` (500 rows, exact header, UTF-8, LF), one trace per case
in `traces/`, and `runs/<run_id>/` (`summary.json`, `llm_calls.jsonl`). Bare `python main.py` defaults
to `--cases scored` (using `cache/llm/` when present). Use `--cases scored --fresh` for a full live
API reproduction (~`$2.52`; deterministic allocations given spec, minor prose variance), or
`--replay-traces` for a `$0` bit-for-bit deterministic replay of the submitted `output.csv` from
`traces/*.json`. Local cache keys hash exact `(model, prompt, payload)` so all 500 submitted rows are
genuine end-to-end pipeline outputs.

Other commands (prefix with `code/` when running from a repo checkout):

```bash
python creative_cache/build.py              # one-time vision pass (resume-safe; already cached)
python creative_cache/rule_checks.py        # one-time targeted checks of the creative rules (cached)
python main.py --cases sample               # 37 worked samples, compared with sample_output.csv
python main.py --cases scored --no-llm      # deterministic safety net, no API keys needed
python main.py --replay-traces              # zero-API deterministic replay from saved traces/*.json
python main.py --explain case_642           # 1-screen audit card for any case trace
python evaluation/main.py --run latest      # evaluation/evaluation.md + evaluation/usage_report.md
python -m pytest tests -q                   # golden, twist and evaluator tests (offline)
python code/package_submission.py code      # build code.zip (from a repo checkout)
python code/package_submission.py verify    # offline <5s parity + archive + secret check
```

## How a request is answered

```
load + as_of visibility -> [LLM] request spec -> code checks the spec -> metrics per (ad, scope)
  -> [LLM] creative gates -> allocation (code) -> evidence pack (code)
  -> [LLM] narrative with tool calls -> validator -> CSV row + trace
```

1. **Retrieve (tools).** Brief, case scopes, performance, spend limits, A/B tests, video segments and
   creatives are fetched through logged tool calls (`tools/registry.py`). Nothing published after
   `as_of` is returned.
2. **Visibility rules.** A delivery counts if it ran by `as_of`; for each delivery and event the latest
   report published by `as_of` wins; a null count is *pending*; a spend limit applies only if it is
   published and effective by `as_of` (the latest one wins); later terms are cited only as future.
3. **Request spec (LLM, checked by code).** Booking mode (complete signed blocks, full-budget
   reservations, a fixed menu of non-proratable options and bundles), quotes, contribution values with their effective dates, shared caps, explicit
   exclusions, creative gates, counts the client gives for a still-pending audit, test terms (per-arm
   media, fees, recipients, start date, review days), and which outputs the client asked for. Code verifies ids, keeps only terms in force at `as_of`,
   requires each amount to appear in its cited source, and replaces a quote that cites a superseded
   limit with the in-force one. A dollar amount in the question that the spec never uses is shown back
   to the model once, as a likely missed term.
4. **Metrics (code).** For every ad with a visible delivery in an eligible scope: pooled spend, qualifying
   outcomes, the primary metric (cost per outcome, net value, or confirmed outcomes) and the secondary
   rate with an exact pass/fail against the limit (`<=` or `>=`). When the client states counts for a
   pending audit, code adds its best and worst case; the option is fundable only if the case the client
   names meets the limit.
5. **Creative gates (LLM).** In-force limit texts such as "the still must show a light upper and
   contrasting Swoosh", "maximum 4-second slot" or "English body copy only" are judged against cached
   image/video descriptions, a cached targeted check in which a vision model looked at the media and
   answered that exact rule, the played window and the copy's script. A failed or unverifiable gate
   blocks that placement today (conservative).
6. **Allocation (code).** Fundable options are ranked by the objective (lowest cost per outcome, highest
   net value per dollar, most outcomes per dollar) and filled in whole dollars up to the budget, scope
   room, ad cap and any shared cap. Block and reservation requests book the complete signed amount with
   the best projected outcomes (`floor(price x outcomes / spend)`) or net value. A fixed menu is solved
   exactly: every allowed set of options is checked against the budget, caps, overlaps and the projected
   secondary limits (combined and per market), and the best set is booked (`tools/menu.py`).
7. **Narrative (LLM + tools).** From a compact evidence pack with every number precomputed (points of
   room under the limit, rate if one more event lands, outcomes per $100, net per dollar, cap room,
   pending dates vs the decision deadline, clean A/B pools, segment CTA per 100 starts, peer
   comparability) the model writes the rationale and, only when asked, comparisons and creative ideas.
   It can call the same retrieval tools and a `calc` tool for extra lookups. Before output, every number
   in its text must trace to the pack or a tool result; if not, it gets one repair round.
8. **Validate.** Allocations only on fundable options and within every cap and the budget; metrics equal
   the computed rows; every cited id exists and was visible at `as_of`; analyzed comparisons use recorded
   arms; proposed tests have `comparison_id: null` and a decision rule; timestamps fall inside the video.
   Bad narrative parts are dropped; if the row still fails, the template plan is used.

## How comparisons are used

- **Analyzed** (`status: analyzed`): only recorded comparison and arm ids visible at `as_of`. The finding
  reports both arms' primary and secondary results and which pass the limit. If an arm contains a
  delivery from another or ineligible scope (for example a "refill" line), the clean pool without it is
  used and the excluded delivery is named. A creative element gets credit only when it was the single
  change between arms; otherwise the result compares whole ads.
- **Proposed** (`status: proposed`, `comparison_id: null`): arms, the one varied element, what is held
  fixed, and a decision rule on the primary metric and the secondary limit. When the request gives
  prices, code adds `estimated_cost_usd` (arms x per-arm media + fees), `available_for_test_usd` (budget
  left after the rollout) and `fits_budget`; with a result date, `fits_deadline` uses start date + delivery
  days (`ceil(needed per arm / assignable per day)`) + review days. The test never reduces
  `unallocated_budget_usd`.
- Peer or "reference extract" deliveries are benchmarks only when the outcome event, audience and window
  match; otherwise only their engagement can set a target, and they are never funded.

## Creative, language, and optional output mechanics

- **Language & placement rules:** `agent/gates.py` passes both ad copy/CTA text and `scope.language`
  (the placement's audience language setting) alongside cached media copy/audio summaries when checking
  copy-language or localized-asset rules.
- **Creative ideas, new-creative briefs & timestamps:** Creative ideas cite visual/audio details and
  `video_segment_metrics` (`cta_per_100_starts`, retention). When asked for a brand-new creative, the
  writer emits `ad_variant_id: null` with scene, headline/copy, and CTA; timestamps are measured from
  original video start and validated against OpenCV durations in `agent/validate.py` (while gate
  checks sample only the played clip window).
- **Peer comparability & optional JSON fields:** `tools/pack.py` attaches `same_event`,
  `same_audience_as_eligible_scopes`, `same_window`, and `peer_ad` on referenced deliveries, plus
  optional `dataset/output_json.md` fields where applicable: `block_forecast` (for quoted options),
  `secondary_bound` (`best_case_pct`/`worst_case_pct`), and test feasibility (`estimated_cost_usd`,
  `available_for_test_usd`, `fits_budget`, `fits_deadline`).

## How the evaluator reviews decisions

`evaluation/main.py` gives one verdict per scored case (PASS / WARN / FAIL) from the case trace and the raw
data. It re-derives every decision-metric row from the raw reports, checks that every cited id was
published by `as_of`, that the brief and scopes were retrieved, that funded options are eligible campaign
ads with settled results inside the secondary limit, that ad, scope and shared caps and the budget hold,
that block bookings are complete signed amounts, that a menu booking is the best feasible set
(`evaluation/menu_check.py`), that a pending audit is funded only on a recomputed bound, that test cost math is right, and that numbers in the
rationale and findings trace back to the evidence. An LLM judge scores whether the text answers the
question. A calibration section runs the same checks on the 37 worked samples against `sample_output.csv`.
Tests in `tests/test_evaluator.py` confirm it fails tampered plans.

## Results

- Worked samples: 37/37 allocations and unallocated amounts, 270/270 decision-metric rows equal to
  `sample_output.csv` (`tests/test_golden.py`).
- Hand-derived twist cases (blocks, reservations, shared caps, test slots, creative gates, floors,
  audits, reference extracts) pass in `tests/test_twists.py`; fixed menus in `tests/test_menu.py`;
  pending-audit bounds and settled-zero counts in `tests/test_bounds.py`.
- Submitted run `20261213T082550Z-scored`: 500 rows, 0 invalid rows, 0 fallbacks, 0 spec/narrative/csv errors
  (1 invalid timestamp part in `case_581` dropped cleanly by the validator).
  The hardened evaluator gives **471 PASS, 29 WARN, 0 FAIL** (27 judge scores of 2/5, 1 conditional
  R2 test notice on `case_210`, 1 unverifiable creative gate on `case_236`), with a mean judge score of
  **4.41/5** (303 at 5/5, 127 at 4/5, 43 at 3/5, 27 at 2/5, 0 at 1/5) and **4,000/4,000** `output.csv`
  ↔ traces cell parity. No hard check fails in any case. Median rationale length is 161 words vs 30 in
  `dataset/sample_output.csv`, preserving thorough sub-question coverage and exact cache compatibility
  (see `DECISIONS.md` D21).
- Independent trace-free twist benchmark (`evaluation/twist_benchmark.py`; data in
  `evaluation/twist_benchmark_cases.json`): **28/28** exact allocations across 14 twist families
  (the `--no-llm` baseline fails 16/28 and matches 12/28, verified by `tests/test_narrative_bleed.py`).
- Offline 500-case ablation (`evaluation/ablation.py`, $0): 429/500 allocations match `--no-llm` and 71
  differ (30 creative gates, 21 booking quotes, 9 shared caps, 6 contribution values, 2 fixed menus,
  1 unverifiable creative gate (`unknown`), 1 pending bound, 1 exclusion).
- On the 37 worked samples (LLM run `20261213T000816Z-sample`), the agent matches 36/37 allocations, 270/270 metric rows,
  evidence-ref recall 0.961, and comparison and creative presence 37/37. In case_19 the spec turned a
  remark about one candidate's unfinished review into a scope-wide exclusion; see DECISIONS D21.
- The run reused responses from our fresh 500-case baseline plus targeted cached refinements
  (9 creative gates, 18 prompt-bleed repairs, forecast/deck-credit/bound/test-cost/R2 repairs,
  fixing `case_75, 89, 164, 182, 323, 446, 459, 513, 546, 584, 598, 642, 643` and 9 missing proposed
  tests). `evaluation/usage_report.md` reports full generation cost in every table: **$2.5213** for the
  500-case agent run ($0.00504 per request; **$0.5253** active one-time media API cost / **$0.7113**
  total logged media passes; **$3.4366** overall including all media passes and the evaluator judge).
  Details are in [ARCHITECTURE.md](ARCHITECTURE.md), `evaluation/evaluation.md`, and [DECISIONS.md](DECISIONS.md) D21.

## Cost and nondeterminism

- Per request: one spec call, one narrative call (plus up to 4 tool rounds), and one gate call per gated
  placement. The vision pass ran once (88 files) and is cached. Exact tokens and cost are in
  `evaluation/usage_report.md`. DeepSeek Flash is a reasoning model: most output tokens are
  reasoning, and they are billed and reported as output.
- Allocations, unallocated amounts and decision metrics are deterministic given the spec. Text varies
  with the LLM (temperature 0 reduces but does not remove variation); spec extraction can vary on
  ambiguous wording, and the code checks above limit the impact. The creative cache is frozen in the
  repository. Responses are cached locally during development; `--fresh` bypasses the cache so the
  reported usage is real.
- If a provider fails for a case, that case falls back to the deterministic plan and the trace says so.

## Layout

```
main.py                 CLI
config.py               paths, .env loading, model ids per role, price table
data/                   loader (all tables -> indexes), as_of visibility rules
tools/                  registry (retrieval tools), metrics, allocate, evidence refs, pack, feasibility
agent/                  pipeline, runner, spec, gates, narrative, template, validate, output, schemas
llm/                    client (JSON, retries, cache, usage log), vision, check, prompts/*.md
creative_cache/build.py one-time vision pass -> cache/creatives.json
creative_cache/rule_checks.py  one-time targeted rule checks -> cache/rule_checks.json
cache/                  frozen creatives.json (88), rule_checks.json (92), and vision_calls.jsonl
evaluation/             evaluator, menu_check, ablation, twist_benchmark(_cases.json), usage, reports
tests/                  golden, twist, step-A, readiness and evaluator hardening tests
traces/                 500 scored + 37 calibration JSON traces
ARCHITECTURE.md         trust boundaries, 4 verification loops, top-10 twist dossier
DECISIONS.md            design decisions and rejected alternatives
```
