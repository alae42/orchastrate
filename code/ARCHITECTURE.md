# Architecture

The pipeline answers each request in a fixed sequence of stages. Deterministic Python decides every
number and every dollar. LLMs have three bounded roles:

- read the request into a structured spec;
- judge creative rules against cached media evidence;
- write the client-facing text.

Each LLM output is checked by code before anything downstream uses it. If a check fails, the stage
drops the bad part or falls back to a deterministic answer; it never guesses.

## Trust boundary and the four verification loops

```mermaid
flowchart LR
  subgraph IN["Inputs: dataset/ (read-only)"]
    Q["request + question"]
    DB[("reports, limits, deliveries")]
    MEDIA["ad images and videos"]
  end
  subgraph ONCE["One-time media passes (cached)"]
    DESC["vision descriptions<br/>cache/creatives.json"]
    RC["targeted rule checks<br/>cache/rule_checks.json"]
  end
  subgraph LLM["Bounded LLM roles: JSON out, checked by code"]
    SPEC["spec extraction"]
    GATE["creative gate judge"]
    WRITER["narrative writer<br/>(read-only tool calls)"]
  end
  subgraph CODE["Deterministic Python: decides every number"]
    RET["retrieval tools<br/>(as_of cutoff)"]
    MET["metrics: pooled,<br/>settled vs pending, bounds"]
    CON["constraints: exclusions,<br/>caps, quotes, menu"]
    ALLOC["allocation: standard,<br/>block, menu"]
    ROW["row + evidence refs"]
    VAL["validator"]
    CSV["CSV writer"]
  end
  L1{{"Loop 1: sanitize spec,<br/>review unused amounts"}}
  L2{{"Loop 2: unknown = blocked"}}
  L3{{"Loop 3: writer self-checks"}}
  L4{{"Loop 4: drop bad parts,<br/>else template row"}}
  Q --> SPEC --> L1 --> CON
  DB --> RET --> MET --> CON
  MEDIA --> DESC & RC
  DESC & RC --> GATE
  CON --> GATE --> L2 --> ALLOC
  CON --> ALLOC --> WRITER --> L3 --> ROW
  ALLOC --> ROW --> VAL --> L4 --> CSV
  CSV --> OUT["output.csv + one trace per case"]
  OUT --> EVAL[["offline evaluator:<br/>rules, judge, benchmark,<br/>ablation, parity"]]
```

| Loop | Code | What it checks | When the check fails |
|---|---|---|---|
| 1. Spec | `agent/spec.py` (`sanitize_spec`, amount review) | Every term's number appears in its source. Superseded and future limits are dropped. Quotes appear in the question. Dollar amounts the spec did not use get one review round. | The term is dropped and noted in `sanity_notes`. The review is kept only if coverage improves. |
| 2. Gates | `agent/gates.py` | Each creative rule in force is judged against the cached media answers. A question rule shared by several candidates is judged once, jointly. | `false` excludes the option. `unknown` blocks it conservatively (evaluator WARN). |
| 3. Writer | `agent/narrative.py` | Numbers not traced to the evidence; place names copied from the prompt's examples; facts that contradict the allocation. | One repair round per issue type. The repair is kept only if the issue count falls and nothing else gets worse. |
| 4. Validator | `agent/validate.py`, `agent/pipeline.py` | Output contract, ids, visibility of every cited record at the cutoff, whole dollars, caps, budget. | Invalid parts are dropped. If the row is still invalid, the deterministic template row is used. |

The evaluator (`evaluation/main.py`) is the outer check. It gives one verdict per case from hard and
soft rules. An LLM judge reads the writer's computed facts. There is also a trace-free benchmark of
28 hand-derived twist cases (`evaluation/twist_benchmark.py`, data in
`evaluation/twist_benchmark_cases.json`, which the pipeline never reads). `evaluation/ablation.py`
adds four $0 sections:

- the no-LLM rerun against the evaluated run;
- guardrail counts;
- an output.csv-to-traces parity check, cell by cell;
- rationale length against the worked samples.

## Where each decision is made

| Stage | Module | Decides |
|---|---|---|
| Retrieval | `tools/registry.py`, `data/visibility.py` | Which records exist at the cutoff (`as_of`). Signed reports beat operational exports. |
| Metrics | `tools/metrics.py` | Pooled outcomes, spend and secondary rates. Settled, pending and settled-at-zero status. Worst/best-case bounds for a pending audit. |
| Constraints | `agent/spec.py` (`spec_to_constraints`) | Exclusions, shared caps, booking quotes, menus and creative gates, each only from a checked source. |
| Allocation | `tools/allocate.py`, `tools/menu.py` | Greedy whole-dollar fill by the client's objective, complete blocks, or exact menu search with `Fraction` rates. |
| Text | `agent/narrative.py` | Prose only. Numbers come from the pack that code computed. |
| Output | `agent/output.py` | Exact header, compact JSON cells, LF line endings. |

## Twist dossier: ten cases and the rule that handles each

| Case | Dataset trap | Code rule | Where it shows in the CSV | Limitation |
|---|---|---|---|---|
| case_323 | A newer delivery-dashboard export competes with the signed seven-day reconciliation. | `is_operational_outcome`: a report whose measurement definition says operational dashboard export or placeholder never overrides a signed outcome report. | `allocations_json`: ad_05@scope_490 $120; counts in `decision_metrics_json` from the signed report. | Depends on the export being labelled in `measurement_definition`. |
| case_442 | Fixed, non-proratable media-plan options, including a bundle that excludes the single options, each with a projected secondary rate. | `tools/menu.allocate_menu`: exact subset search; mutual exclusions; combined and per-scope secondary checked with exact fractions. | Bundle $42 + $58 (17 projected orders, 2/30 uninstalls); `unallocated_budget_usd` 20. | Runs only when the question itself states projected counts (menu guard). |
| case_642 / case_643 | A pending routing audit: 98 checkouts adjudicated, 2 unresolved, each unresolved checkout adds at most one event. | `metrics.secondary_bound`: rate bounded between best and worst case; fundable only if the worst case meets the limit. Null-`ad_id` bounds resolve onto the single pending campaign option. | 642: `status: pending`, `value: null`, worst case 2% meets `<= 2%` (`meets_limit: true`), Spanish ad_191 funded $140, `ab-test_642` analyzed. 643: 1 + 2 = 3% fails (`best_case_pct: 1.0`, `worst_case_pct: 3.0`), English ad_107 funded $140, `ab-test_643` analyzed. | Relies on deterministic `spec` bound extraction (`unresolved`, `adjudicated_events`) from the prompt text. |
| case_513 | The in-force placement rule bans single-serve oolong artwork and needs both matcha presentations; neither card can run today. | `sanitize_spec` drops `ad_id=None` exclusions citing a positive-cap limit so creative gates evaluate the card directly; `ad_101` still fails on `8.91% > 8%` cancellations while `ad_102` fails its creative gate. | `allocations_json` empty; $135 unallocated; rationale separates `ad_101`'s performance block from `ad_102`'s oolong artwork block. | The meaning of the creative rule is read by the LLM gate. Code checks dates and sources, not visual meaning. |
| case_638 | Both arms use one storefront image; the rule needs confirmed Panchvati copy and no other store address. | Creative gates judged on the cached vision description of each ad's media. | ad_188@scope_1453 $150; `comparisons_json` analyzed ab-test_638. | The gate verdict is an LLM judgement on a one-time vision answer. |
| case_55 | ad_46's cohort settled at zero (not pending); the account wants a follow-up test only in that case. | `exclusion_reason`: "settled count of 0 qualifying outcomes", kept apart from pending and missing; test feasibility from `tools/feasibility.py`. | ad_47 $60, $60 unallocated; `comparisons_json` proposed (comparison_id null). | Whether to propose depends on the writer honouring the condition. R2 only WARNs on conditional asks. |
| case_470 | Two full-budget reservation alternatives with signed whole-order contributions, both with negative net value. | Net-value objective: a booking with non-positive projected net value is not booked. Excluded quotes still get a forecast for the text. | `allocations_json` empty; $135 unallocated; the rationale quotes the projected net. | Projections are linear: floor(amount x outcomes / spend) from observed delivery. |
| case_19 (sample) | Chicago is out of slots; one Atlanta candidate has an unfinished substitution review. | Scope cap 0 for Chicago; a pending secondary excludes only that ad. | Expected: ad_82 $81. Ours: nothing funded. | The spec applied the pending note to the whole Atlanta scope (calibration 36/37; DECISIONS D21). The code checks a rule's source, not which ads it names. |
| case_236 | The Seattle clearance is a video rule; one candidate is a text ad that cannot be verified against it. | `unknown` gate verdict blocks the option conservatively. | ad_13 $105 (its ad cap); $25 unallocated. | The conservative block can leave money unspent when the ad would in fact comply. |

## What `code/traces/` holds

- One JSON file per case. There are 500 scored traces from the run that wrote `output.csv`, and 37
  worked-sample traces from the calibration run `20261213T000816Z-sample`. The sample traces are used
  only for the calibration section of `evaluation/evaluation.md`.
- Each trace records:
  - the request;
  - the spec: raw, parsed and sanity notes;
  - every tool call;
  - each option's metrics;
  - gate verdicts;
  - allocation steps;
  - the writer's pack and self-checks;
  - validation;
  - the final row;
  - token usage.
- The evaluator reads only these traces, `output.csv` and `dataset/`. The parity section confirms
  that every `output.csv` cell equals its trace row as serialized by the CSV writer.

Commands to run, evaluate and package are in `README.md`; the design choices are in `DECISIONS.md`.
