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
python -m pip install -r code/requirements.txt
cp code/.env.example .env        # at the REPOSITORY ROOT, then fill it in
```

`.env` (repository root, never committed):

| Variable | Purpose |
|---|---|
| `DEEPSEEK_API_KEY`, `DEEPSEEK_MODEL` | text roles: request spec, creative gates, narrative, evaluator judge |
| `SPEC_MODEL`, `GATE_MODEL`, `NARRATIVE_MODEL`, `JUDGE_MODEL` | optional per-role lists of `provider:model`, tried in order when one runs out of quota or balance; the judge runs as its own role, without reasoning |
| `GROQ_API_KEY`, `GROQ_TPM` | optional free-tier provider (fallback for the spec); `GROQ_TPM` caps request size to its per-minute token limit |
| `GEMINI_API_KEY`, `GEMINI_VISION_MODEL` | media only: one-time descriptions (`cache/creatives.json`) and rule checks (`cache/rule_checks.json`); a comma-separated list moves to the next model when one's free-tier daily quota runs out |
| `RULE_CHECK_MODEL` | optional vision model for the targeted rule checks (the run used `deepseek:deepseek-flash`; descriptions stay on Gemini) |
| `REASONING_OFF_ROLES` | roles that call the text model without reasoning (the run used `narrative,judge`) |
| `LLM_TEXT_PROVIDER`, `<ROLE>_PROVIDER`, `MAX_WORKERS` | optional switches |

Model ids are never hardcoded. `python code/main.py --check` lists the models your keys can use and makes
one tiny JSON call with every text model the run would use and the first media model. The dataset is read from `dataset/` at the repository root.

The submitted run used `DEEPSEEK_MODEL=deepseek-flash` for every text role, with
`SPEC_MODEL=deepseek:deepseek-flash,groq:openai/gpt-oss-120b` and
`JUDGE_MODEL=deepseek:deepseek-flash,groq:qwen/qwen3.8-27b` (DeepSeek V4 Pro did not fit the budget).
`GEMINI_VISION_MODEL` listed Gemini 3.6 Flash, 4 Hydrogen and the Flash-Lite models; each cache entry
records the model that wrote it. Prices for the cost report are in `llm/prices.json`, dated, with sources.

## Reproduce `output.csv` (one command)

```bash
python code/main.py --cases scored --fresh
```

This writes `output.csv` at the repository root (500 rows, exact header, UTF-8, LF), one trace per case
in `code/traces/`, and `code/runs/<run_id>/` (`summary.json`, `llm_calls.jsonl`).

Other commands:

```bash
python code/creative_cache/build.py              # one-time vision pass (resume-safe; already cached)
python code/creative_cache/rule_checks.py        # one-time targeted checks of the creative rules (cached)
python code/main.py --cases sample               # 37 worked samples, compared with sample_output.csv
python code/main.py --cases scored --no-llm      # deterministic safety net, no API keys needed
python code/evaluation/main.py --run latest      # evaluation/evaluation.md + evaluation/usage_report.md
python -m pytest code/tests -q                   # golden, twist and evaluator tests (offline)
python code/package_submission.py code           # code.zip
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
- Submitted run `20261213T020511Z-scored`: 500 rows, 0 invalid rows, 0 fallbacks.
  The evaluator gives 471 PASS, 29 WARN (28 judge scores of 2/5, 1 gate it could not verify because
  the ad has no media) and 0 FAIL, with a mean judge score of 4.38/5 (297 at 5/5, 126 at 4/5). No
  hard check fails in any case.
- Independent trace-free twist benchmark (`evaluation/twist_benchmark.py`): **28/28** exact
  allocations across 14 twist families (the `--no-llm` baseline fails 18/28, verified by
  `tests/test_narrative_bleed.py`).
- The same code on the 37 worked samples (LLM run) matches 36/37 allocations, 270/270 metric rows,
  evidence-ref recall 0.961, and comparison and creative presence 37/37. In case_19 the spec turned a
  remark about one candidate's unfinished review into a scope-wide exclusion; see DECISIONS D21.
- The run was produced by one fresh 500-case run plus cached re-runs that refined targeted cases
  (9 creative-version gates, 18 prompt-bleed rationales, 8 forecast/consistency refinements, and
  34 planning-deck rationales; allocations unchanged after the gate fix). `evaluation/usage_report.md`
  reports the full generation cost in every table: $2.4626 for the 500-case agent run ($0.00493 per
  request; $3.3856 overall including the one-time media passes and the evaluator judge). Details are
  in `evaluation/evaluation.md` and DECISIONS D21.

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
evaluation/             evaluator, usage report, evaluation.md, usage_report.md
tests/                  golden, twist and evaluator tests
traces/                 one JSON trace per case (generated)
DECISIONS.md            design decisions and rejected alternatives
```
