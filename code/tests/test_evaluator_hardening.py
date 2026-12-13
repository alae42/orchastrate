"""Offline unit tests for evaluator hardening, menu tie-break, cache-hit ts, and usage reporting."""
from __future__ import annotations

import copy
import json
import time
from types import SimpleNamespace

import config
from data.loader import load_dataset
from evaluation import main as ev_main
from evaluation import menu_check, usage
from llm import client as llm_client


def _det_trace(case_id: str = "case_01") -> tuple[object, dict]:
    from agent.pipeline import RunContext, run_case
    ds = load_dataset()
    _row, trace = run_case(RunContext(ds=ds, llm=None, use_llm=False, run_id="test-hardening"), case_id)
    return ds, json.loads(json.dumps(trace, default=str))


def test_negative_and_zero_allocation_and_negative_unallocated():
    ds, t = _det_trace("case_01")
    t["row"]["allocations_json"] = [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_29"}, "allocation_usd": -10}
    ]
    t["row"]["unallocated_budget_usd"] = -5
    res = ev_main.evaluate_case(ds, t)
    assert res["verdict"] == "FAIL"
    joined = " ".join(res["hard"])
    assert "< $1" in joined
    assert "negative" in joined


def test_duplicate_ad_scope_rows_summed_against_ad_cap():
    ds, t = _det_trace("case_01")
    # case_01 has ad_12@scope_110 with in-force limit max_spend_usd=55 (budget=180)
    lim = ev_main.in_force_limit(ds, "scope_110", "ad_12", ds.requests["case_01"]["as_of"])
    assert lim is not None
    cap = int(lim["max_spend_usd"])
    half = cap // 2 + 1
    t["row"]["allocations_json"] = [
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_110"}, "allocation_usd": half},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_110"}, "allocation_usd": half},
    ]
    t["row"]["unallocated_budget_usd"] = float(ds.requests["case_01"]["budget_usd"]) - 2 * half
    res = ev_main.evaluate_case(ds, t)
    assert res["verdict"] == "FAIL"
    assert any("D2 ('ad_12', 'scope_110')" in h and "above in-force" in h for h in res["hard"])


def test_r1_checks_pending_qualifying_outcomes_and_secondary_fields():
    ds, t = _det_trace("case_01")
    # Find the pending secondary metric row in case_01 (ad_12@scope_29)
    pending_row = next(
        m for m in t["row"]["decision_metrics_json"]
        if m["secondary"]["status"] == "pending"
    )
    pending_row["secondary"]["value"] = 2.0
    pending_row["secondary"]["numerator"] = 1
    pending_row["secondary"]["meets_limit"] = True
    res = ev_main.evaluate_case(ds, t)
    assert res["verdict"] == "FAIL"
    joined = " ".join(res["hard"])
    assert "secondary value" in joined
    assert "secondary counts must be null" in joined
    assert "secondary meets_limit must be null" in joined

    # Also check qualifying_outcomes must be None when primary is pending (case_58 has pending primary)
    t58 = _det_trace("case_58")[1]  # already a fresh JSON copy
    p_metric = next(m for m in t58["row"]["decision_metrics_json"] if m["primary"]["status"] == "pending")
    p_metric["qualifying_outcomes"] = 5
    res58 = ev_main.evaluate_case(ds, t58)
    assert res58["verdict"] == "FAIL"
    assert any("outcomes 5 != None" in h for h in res58["hard"])


def test_r4_proposed_test_cost_presence_and_multiple_errors():
    ds, t = _det_trace("case_01")
    # 1) Proposed comparison has estimated_cost_usd but spec has no test prices
    t1 = copy.deepcopy(t)
    t1["row"]["comparisons_json"] = [{
        "status": "proposed", "comparison_id": None, "decision_rule": "ship winner",
        "estimated_cost_usd": 50.0, "available_for_test_usd": 90.0, "fits_budget": True,
    }]
    res1 = ev_main.evaluate_case(ds, t1)
    assert res1["verdict"] == "FAIL"
    assert any("spec has no test prices" in h for h in res1["hard"])

    # 2) Spec has test prices, proposed comparison lacks estimated_cost_usd
    t2 = copy.deepcopy(t)
    t2["spec"] = {"parsed": {"test": {
        "requested": True,
        "options": [{"name": "A/B", "arms": 2, "per_arm_media_usd": 20.0, "one_time_fee_usd": 10.0}],
    }}}
    t2["row"]["comparisons_json"] = [{
        "status": "proposed", "comparison_id": None, "decision_rule": "ship winner",
    }]
    res2 = ev_main.evaluate_case(ds, t2)
    assert res2["verdict"] == "FAIL"
    assert any("lacks estimated_cost_usd" in h for h in res2["hard"])

    # 3) Multiple R4 inconsistencies all reported (not masked by elif)
    t3 = copy.deepcopy(t2)
    t3["spec"]["parsed"]["test"]["result_needed_by"] = "2020-01-01"
    t3["spec"]["parsed"]["test"]["options"][0].update({
        "start_date": "2020-01-10", "needed_per_arm": 10, "per_arm_per_day": 1,
    })
    un = float(t3["row"]["unallocated_budget_usd"])
    t3["row"]["comparisons_json"] = [{
        "status": "proposed", "comparison_id": None, "decision_rule": "ship winner",
        "estimated_cost_usd": 50.0,
        "available_for_test_usd": 999.0,          # wrong
        "fits_budget": not (un + 1e-9 >= 50.0),   # wrong
        "fits_deadline": True,                    # wrong (2020-02-01 > 2020-01-01)
    }]
    res3 = ev_main.evaluate_case(ds, t3)
    joined = " ".join(res3["hard"])
    assert "available_for_test_usd" in joined
    assert "fits_budget" in joined
    assert "fits_deadline" in joined


def test_r2_proposed_test_required_and_validation_errors_warn():
    ds, t = _det_trace("case_01")
    t["spec"] = {"parsed": {"outputs": {"proposed_test": True},
                            "sub_questions": ["What one follow-up A/B test should be proposed on the rollout-ready creative?"]}}
    t["row"]["comparisons_json"] = []
    res = ev_main.evaluate_case(ds, t)
    assert res["verdict"] == "FAIL"
    assert any("proposed_test" in h for h in res["hard"])

    ds2, t2 = _det_trace("case_01")
    t2["validation"]["errors"] = ["spec_error:ValueError"]
    res2 = ev_main.evaluate_case(ds2, t2)
    assert res2["verdict"] == "WARN"
    assert any("validation error (spec_error:ValueError)" in s for s in res2["soft"])


def test_r2_test_request_kinds():
    kind = ev_main.requested_test_kind
    assert kind(["How should the follow-up A/B test isolate one creative edit?"]) == "required"
    assert kind(["Propose one way to reduce return risk in a follow-up."]) == "required"
    assert kind(["What should happen to the test?",  # the current test, not a new one
                 "Should a follow-up creative test for ad_1 be recommended only if the cohort settles at zero?"]) == "conditional"
    assert kind(["What can we credibly claim?", "Where could we repeat the creative change next?"]) is None
    assert kind(None) is None


def test_r2_flag_without_an_ask_passes_and_conditional_ask_warns():
    ds, t = _det_trace("case_01")
    t["row"]["comparisons_json"] = []
    t["spec"] = {"parsed": {"outputs": {"proposed_test": True}, "sub_questions": ["What can we claim?"]}}
    res = ev_main.evaluate_case(ds, t)
    assert not any(h.startswith("R2 spec requires") for h in res["hard"])
    assert not any(s.startswith("R2 conditional") for s in res["soft"])

    t["spec"]["parsed"]["sub_questions"] = ["Recommend a follow-up test only if the current cohort settles at zero?"]
    res = ev_main.evaluate_case(ds, t)
    assert not any(h.startswith("R2 spec requires") for h in res["hard"])
    assert any(s.startswith("R2 conditional test request not proposed") for s in res["soft"])
    assert res["verdict"] in ("WARN", "FAIL") and res["verdict"] != "PASS"


def test_stage_error_reported_once():
    ds, t = _det_trace("case_01")
    t["spec"] = {"error": "ValueError: bad spec"}
    t["validation"]["errors"] = ["spec_error:ValueError"]
    res = ev_main.evaluate_case(ds, t)
    assert sum("spec extraction failed" in s for s in res["soft"]) == 1
    assert not any("validation error (spec_error" in s for s in res["soft"])


def test_main_judge_none_missing_trace_and_no_judge_clears_eval(tmp_path, monkeypatch):
    _, t1 = _det_trace("case_01")
    run_id = "20990101T000000Z-scored"
    runs_dir = tmp_path / "runs"
    traces_dir = tmp_path / "traces"
    eval_dir_out = tmp_path / "evaluation"
    runs_dir.mkdir()
    traces_dir.mkdir()
    eval_dir_out.mkdir()
    (runs_dir / run_id).mkdir()
    (runs_dir / run_id / "summary.json").write_text(
        json.dumps({"mode": "llm", "cases": 2, "case_ids": ["case_01", "case_02"]}),
        encoding="utf-8",
    )
    (traces_dir / "case_01.json").write_text(json.dumps(t1), encoding="utf-8")
    # case_02 trace intentionally missing

    monkeypatch.setattr(config, "RUNS_DIR", runs_dir)
    monkeypatch.setattr(config, "TRACES_DIR", traces_dir)
    monkeypatch.setattr(config, "EVALUATION_DIR", eval_dir_out)
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path / "cache")

    # 1) Judge returning score=None -> WARN, and missing case_02 -> WARN
    import evaluation.twist_benchmark as tb
    monkeypatch.setattr(llm_client, "missing_keys", lambda roles: [])
    monkeypatch.setattr(llm_client, "LLMClient", lambda run_dir=None, fresh=False: SimpleNamespace())
    monkeypatch.setattr(ev_main, "judge_case", lambda llm, d, tr: {"score": None, "error": "TimeoutError"})
    monkeypatch.setattr(tb, "evaluate_twist_benchmark", lambda trs: {"total": 28, "matched": 0, "by_family": {}, "mismatches": []})
    monkeypatch.setattr(ev_main, "calibration", lambda d, trs: None)

    assert ev_main.main(["--run", run_id, "--workers", "1"]) == 0
    report = (eval_dir_out / "evaluation.md").read_text(encoding="utf-8")
    assert "### case_01: WARN" in report
    assert "J judge failed (TimeoutError)" in report
    assert "### case_02: WARN" in report
    assert "E0 trace file missing" in report

    # 2) --no-judge removes stale *-eval/llm_calls.jsonl
    stale = runs_dir / f"{run_id}-eval" / "llm_calls.jsonl"
    stale.parent.mkdir(parents=True, exist_ok=True)
    stale.write_text('{"ts":"2026-12-13T00:00:00Z","provider":"deepseek","model":"deepseek-flash","role":"judge","input_tokens":100,"output_tokens":10,"cached_tokens":0}\n', encoding="utf-8")
    assert stale.exists()
    assert ev_main.main(["--run", run_id, "--no-judge"]) == 0
    assert not stale.exists()


def test_write_report_uses_real_twist_total(tmp_path):
    out = tmp_path / "eval.md"
    ev_main.write_report(
        out, "test-run", [], {}, None, {"mode": "llm"},
        twist_bench={"total": 31, "matched": 29, "by_family": {}, "mismatches": []},
    )
    text = out.read_text(encoding="utf-8")
    assert "grades 31 hand-derived" in text
    assert "grades 28 hand-derived" not in text


def test_menu_unit_economics_tie_breaker_keeps_ad_specific():
    req = {"as_of": "2026-12-10", "outcome_value_usd": None, "incentive_cost_usd": 0.0}
    trace = {
        "spec": {
            "parsed": {
                "unit_values": [
                    {"ad_id": "ad_10", "value_usd": 45.0, "effective_on": None, "before_incentive": True},
                    {"ad_id": None, "value_usd": 20.0, "effective_on": "", "before_incentive": True},
                ]
            }
        }
    }
    val, _inc = menu_check.unit_economics(SimpleNamespace(limits={}), req, trace, "ad_10")
    assert val == 45.0


def test_unit_economics_is_shared_and_follows_the_pipeline_incentive_rule():
    # R1/D4 (main) and D5 (menu check) use one lookup, so they cannot price an ad differently.
    assert ev_main.unit_economics is menu_check.unit_economics
    no_limits = SimpleNamespace(limits={})
    spec = {"spec": {"parsed": {"incentive_per_outcome_usd": 3.0, "unit_values": [
        {"ad_id": None, "value_usd": 20.0, "effective_on": "2026-11-01", "before_incentive": True},
        {"ad_id": None, "value_usd": 25.0, "effective_on": "2026-11-01", "before_incentive": False}]}}}
    # request value with an empty incentive column: the spec's incentive applies (tools/metrics.build_option)
    req = {"as_of": "2026-12-10", "outcome_value_usd": 30.0, "incentive_cost_usd": None}
    assert menu_check.unit_economics(no_limits, req, spec, "ad_1") == (30.0, 3.0)
    # request incentive wins over the spec's
    assert menu_check.unit_economics(no_limits, dict(req, incentive_cost_usd=1.0), spec, "ad_1") == (30.0, 1.0)
    # spec value: a full tie keeps the last row; a value already net of the incentive carries no incentive
    req = {"as_of": "2026-12-10", "outcome_value_usd": None, "incentive_cost_usd": None}
    assert menu_check.unit_economics(no_limits, req, spec, "ad_1") == (25.0, 0.0)
    # same effective date: the limit reported later wins
    limits = SimpleNamespace(limits={"ad-limit_1": {"reported_on": "2026-11-05"}, "ad-limit_2": {"reported_on": "2026-11-02"}})
    spec2 = {"spec": {"parsed": {"unit_values": [
        {"ad_id": "ad_1", "value_usd": 40.0, "effective_on": "2026-11-01", "source": "ad-limit_1"},
        {"ad_id": "ad_1", "value_usd": 50.0, "effective_on": "2026-11-01", "source": "ad-limit_2"}]}}}
    assert menu_check.unit_economics(limits, req, spec2, "ad_1") == (40.0, 0.0)


def test_llm_client_cache_hit_uses_original_created_ts(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LLM_CACHE_DIR", tmp_path)
    monkeypatch.setattr(config, "role_models", lambda role: [("deepseek", "deepseek-flash")])
    monkeypatch.setattr(config, "tokens_per_minute", lambda p: None)
    monkeypatch.setattr(config, "reasoning_off_roles", lambda: set())

    cli = llm_client.LLMClient(run_dir=tmp_path, fresh=False)
    created_epoch = 1797120324  # 2026-12-13T00:05:24Z
    expected_ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(created_epoch))

    calls = 0

    def fake_create(provider, model, payload):
        nonlocal calls
        calls += 1
        return {
            "created": created_epoch,
            "choices": [{"message": {"content": '{"ok": true}'}, "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 100, "completion_tokens": 20, "total_tokens": 120},
        }

    cli._create = fake_create
    msgs = [{"role": "user", "content": "hello"}]
    _m1, r1 = cli.complete("spec", msgs, case_id="case_01")
    _m2, r2 = cli.complete("spec", msgs, case_id="case_01")
    assert calls == 1
    assert r1["cache_hit"] is False
    assert r2["cache_hit"] is True
    assert r2["ts"] == expected_ts


def test_usage_rounding_judge_hits_and_vision_breakdown(tmp_path, monkeypatch):
    runs_dir = tmp_path / "runs"
    cache_dir = tmp_path / "cache"
    eval_dir = tmp_path / "evaluation"
    run_id = "20261213T020511Z-scored"
    (runs_dir / run_id).mkdir(parents=True)
    (runs_dir / f"{run_id}-eval").mkdir(parents=True)
    cache_dir.mkdir(parents=True)
    eval_dir.mkdir(parents=True)

    (runs_dir / run_id / "summary.json").write_text(json.dumps({"mode": "llm", "cases": 2}), encoding="utf-8")
    # Two rows whose raw est_cost_usd each round to 0.0001 (sum=0.00028 -> 0.0003 unrounded vs 0.0002 rounded parts)
    agent_calls = [
        {"ts": "2026-12-13T00:00:00Z", "provider": "deepseek", "model": "deepseek-flash", "role": "spec",
         "input_tokens": 10, "cached_tokens": 0, "output_tokens": 10, "cache_hit": True, "est_cost_usd": 0.0},
        {"ts": "2026-12-13T00:00:00Z", "provider": "deepseek", "model": "deepseek-flash", "role": "narrative",
         "input_tokens": 10, "cached_tokens": 0, "output_tokens": 10, "cache_hit": False, "est_cost_usd": 0.00014},
        {"ts": "2026-12-13T00:00:00Z", "provider": "deepseek", "model": "deepseek-flash", "role": "gate",
         "input_tokens": 10, "cached_tokens": 0, "output_tokens": 10, "cache_hit": False, "est_cost_usd": 0.00014},
    ]
    (runs_dir / run_id / "llm_calls.jsonl").write_text(
        "\n".join(json.dumps(r) for r in agent_calls) + "\n", encoding="utf-8"
    )
    judge_calls = [
        {"ts": "2026-12-13T00:00:00Z", "provider": "deepseek", "model": "deepseek-flash", "role": "judge",
         "input_tokens": 1000, "cached_tokens": 0, "output_tokens": 100, "cache_hit": True, "est_cost_usd": 0.0},
        {"ts": "2026-12-13T00:00:00Z", "provider": "deepseek", "model": "deepseek-flash", "role": "judge",
         "input_tokens": 1000, "cached_tokens": 0, "output_tokens": 100, "cache_hit": False, "est_cost_usd": 0.0002},
    ]
    (runs_dir / f"{run_id}-eval" / "llm_calls.jsonl").write_text(
        "\n".join(json.dumps(r) for r in judge_calls) + "\n", encoding="utf-8"
    )
    vision_calls = [
        {"ts": "2026-12-12T17:00:00Z", "provider": "gemini", "model": "gemini-3.5-flash-lite", "role": "describe_image",
         "file": "a.jpg", "input_tokens": 100, "cached_tokens": 0, "output_tokens": 50},
        {"ts": "2026-12-12T18:00:00Z", "provider": "gemini", "model": "gemini-3.5-flash-lite", "role": "rule_check",
         "input_tokens": 100, "cached_tokens": 0, "output_tokens": 50},
        {"ts": "2026-12-12T22:00:00Z", "provider": "deepseek", "model": "deepseek-flash", "role": "rule_check",
         "input_tokens": 100, "cached_tokens": 0, "output_tokens": 50},
    ]
    (cache_dir / "vision_calls.jsonl").write_text(
        "\n".join(json.dumps(r) for r in vision_calls) + "\n", encoding="utf-8"
    )
    (cache_dir / "creatives.json").write_text(
        json.dumps({"files": {"a.jpg": {"described_at": "2026-12-12T17:00:00Z", "model": "gemini-3.5-flash-lite"}}}),
        encoding="utf-8",
    )
    (cache_dir / "rule_checks.json").write_text(
        json.dumps({"checks": {"k1": {"checked_at": "2026-12-12T22:00:00Z", "checker": "deepseek:deepseek-flash"}}}),
        encoding="utf-8",
    )

    monkeypatch.setattr(config, "RUNS_DIR", runs_dir)
    monkeypatch.setattr(config, "CACHE_DIR", cache_dir)
    monkeypatch.setattr(config, "EVALUATION_DIR", eval_dir)

    out = usage.write_usage_report(run_id)
    text = out.read_text(encoding="utf-8")
    assert "Judge cache hits: 1 of 2 calls served from cache" in text
    assert "1 media descriptions (1 active, 0 superseded) and 2 rule-check calls (1 active in `rule_checks.json`, 1 superseded/abandoned" in text
    # Verify agent breakdown parts sum to printed total
    _, tot = usage._table(agent_calls)
    assert tot["cost"] == 0.0002


def test_twist_benchmark_data_file_is_evaluator_only():
    from pathlib import Path
    from evaluation import twist_benchmark as tb
    assert len(tb.TWIST_BENCHMARK) == 28
    assert len({fam for fam, _ in tb.TWIST_BENCHMARK.values()}) == 14
    assert all(allocs == sorted(allocs) for _, allocs in tb.TWIST_BENCHMARK.values())
    code_dir = Path(config.CODE_DIR)
    for pkg in ("agent", "tools", "data", "llm"):  # the pipeline never reads the answer file
        for py in (code_dir / pkg).rglob("*.py"):
            text = py.read_text(encoding="utf-8")
            assert "twist_benchmark" not in text, py


def test_ablation_mechanism_labels_and_guardrail_counts():
    from evaluation import ablation
    menu = {"constraints": {"menu": [{"name": "A"}], "quotes": {"x": 1}}}
    gate = {"gates": [{"compliant": "false"}]}
    uv = {"spec": {"parsed": {"unit_values": [{"value_usd": 5}]}}, "request": {"outcome_value_usd": None}}
    assert ablation.mechanism(menu) == "fixed menu"  # first match wins
    assert ablation.mechanism(gate) == "creative gate failed"
    assert ablation.mechanism(uv) == "value per outcome from the text"
    assert ablation.mechanism({"constraints": {"error": "x"}}) == "other"
    traces = {
        "a": {"narrative": {"number_check": {"untraced_before": [3.0], "repaired": True}}, "validation": {"fallback_used": False}},
        "b": {"narrative": {"number_check": {"example_bleed_before": ["Seattle"]}}, "validation": {"fallback_used": True}},
    }
    rows = {name: (fired, kept) for name, fired, kept in ablation.guardrails(traces)}
    assert rows["Writer self-check: numbers not traced to the evidence"] == (1, 1)
    assert rows["Writer self-check: place names copied from the prompt's examples"] == (1, 0)
    assert rows["Template fallback for the whole narrative"] == (1, None)


def test_ablation_baseline_matches_a_no_llm_trace():
    from evaluation import ablation
    ds, t = _det_trace("case_01")
    ab = ablation.ablation(ds, {"case_01": t})
    assert ab["cases"] == 1 and ab["differ"] == 0 and not ab["baseline_failed"]


def test_parity_detects_a_changed_cell(tmp_path):
    import csv as _csv
    from agent.output import write_csv
    from evaluation import ablation
    _ds, t = _det_trace("case_01")
    path = tmp_path / "output.csv"
    write_csv(path, [t["row"]])
    par = ablation.parity({"case_01": t}, csv_path=path)
    assert par["header_ok"] and par["cells"] == len(config.OUTPUT_HEADER) and par["mismatches"] == []
    rows = list(_csv.reader(open(path, encoding="utf-8", newline="")))
    rows[1][-1] = rows[1][-1] + " changed"
    with open(path, "w", encoding="utf-8", newline="") as fh:
        _csv.writer(fh, lineterminator="\n").writerows(rows)
    assert ablation.parity({"case_01": t}, csv_path=path)["mismatches"] == ["case_01.rationale"]
    assert ablation.parity({"case_01": t}, csv_path=tmp_path / "missing.csv") == {"missing_file": True}


def test_conciseness_counts_a_funded_lead():
    from evaluation import ablation
    rows = [{"rationale": "Fund ad_1 in scope_2. More text here.", "allocations_json": [{"ad_variant_id": "ad_1"}]},
            {"rationale": "Nothing qualifies today.", "allocations_json": []}]
    s = ablation._concise_stats(rows)
    assert s["n"] == 2 and s["funded"] == 1 and s["lead"] == 1 and s["words_median"] == 5  # 7 and 3 words
