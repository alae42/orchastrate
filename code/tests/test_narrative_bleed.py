"""Prompt-example bleed: the writer prompt's example place names are flagged only when the case's
own evidence never mentions them."""
from __future__ import annotations

from types import SimpleNamespace

from agent.narrative import PROMPT_EXAMPLE_NAMES, _consistency_issues, _example_bleed
from agent.schemas import NarrativeOut
from llm.prompts import load_prompt
from tools.allocate import Constraints, allocate
from tools.metrics import Option


def _out(rationale: str) -> NarrativeOut:
    return NarrativeOut.model_validate({"rationale": rationale, "comparisons": [], "creative_recommendations": [],
                                        "extra_evidence": []})


def test_example_names_are_in_the_writer_prompt():
    prompt = load_prompt("write_plan")
    assert all(name in prompt for name in PROMPT_EXAMPLE_NAMES)


def test_copied_example_name_is_flagged():
    evidence = '{"scopes": [{"region": "Greater London"}], "question": "Which Kangoo ad should run?"}'
    assert _example_bleed(_out("Fund the Boston-style Kangoo ad in Greater London."), evidence) == ["Boston"]


def test_real_place_name_is_not_flagged():
    evidence = '{"scopes": [{"region": "Seattle"}, {"region": "Boston"}]}'
    assert _example_bleed(_out("Fund the Seattle video and the Boston text ad."), evidence) == []


def test_clean_answer_is_not_flagged():
    assert _example_bleed(_out("Fund the Greater London ad."), '{"region": "Greater London"}') == []


def test_consistency_catches_wrong_funded_ad_in_opening_sentence():
    alloc = SimpleNamespace(allocations=[{"ad_id": "ad_107", "scope_id": "scope_1", "amount": 140}])
    bad = _out("Today's $140 goes to ad_191 in scope_1. The English ad ad_107 is confirmed.")
    good = _out("Today's $140 goes to ad_107 in scope_1. The Spanish ad ad_191 is pending.")
    assert len(_consistency_issues(bad, {}, alloc)) == 1
    assert _consistency_issues(good, {}, alloc) == []


def test_consistency_catches_false_missing_claims():
    alloc = SimpleNamespace(allocations=[])
    pack = {
        "options": [{
            "qualifying_outcomes": 40,
            "secondary": {"status": "confirmed", "rate_pct": 6.0},
            "block_forecast": {"projected_outcomes": 18, "projected_net_value_usd": -20.0},
        }],
    }
    bad = _out("No outcome counts were supplied. Projected counts are not computable from the visible pack. No closed cancellation cohort rows were supplied.")
    assert len(_consistency_issues(bad, pack, alloc)) == 3
    assert _consistency_issues(bad, {"options": []}, alloc) == []


def test_excluded_negative_net_reservation_still_gets_forecast():
    ds = SimpleNamespace(scopes={"s1": {"max_spend_usd": 135}}, limits_by_scope={})
    req = {"budget_usd": 135, "objective": "net_value", "as_of": "2026-08-01",
           "secondary_metric": "cancel_rate", "secondary_operator": "<=", "secondary_limit_pct": 8.0}
    opt = Option(
        case_id="case_test", ad_id="ad_1", scope_id="s1", ad_source="campaign", spend=900.0, outcomes=144,
        primary_value=-200.0, primary_status="confirmed",
        net_value=-200.0, unit_value=5.85, incentive=0.60,
        sec_num=10, sec_den=200, sec_rate=5.0, sec_status="confirmed", meets_limit=True,
    )
    cons = Constraints(mode="reservation", max_bookings=1, quotes={("ad_1", "s1"): (135.0, "lim_1")})
    res = allocate(ds, req, [opt], cons)
    assert res.allocations == []
    assert ("ad_1", "s1") in res.forecasts
    fc = res.forecasts[("ad_1", "s1")]
    assert fc["projected_outcomes"] == 21
    assert fc["projected_net_value_usd"] == round(21 * (5.85 - 0.60) - 135.0, 2)


def test_consistency_catches_inverted_deck_credit_ratio():
    alloc = SimpleNamespace(allocations=[])
    pack = {"options": [{"deck_credit_fact": "ad_93 in California: planning deck credited 200; 140 of those 200 (70.0%) are settled qualifying outcomes"}]}
    bad = _out("The black ad's 200 credited outcomes are only 70.0% of its 140 settled retained orders.")
    good = _out("Only 140 of the black ad's 200 credited outcomes (70.0%) are settled retained orders.")
    assert len(_consistency_issues(bad, pack, alloc)) == 1
    assert _consistency_issues(good, pack, alloc) == []


def test_nollm_baseline_fails_independent_twist_benchmark():
    from agent.pipeline import RunContext, run_case
    from data.loader import load_dataset
    from evaluation.twist_benchmark import TWIST_BENCHMARK, evaluate_twist_benchmark
    ds = load_dataset()
    rc = RunContext(ds=ds, llm=None, use_llm=False, run_id="test-nollm")
    traces = {cid: run_case(rc, cid)[1] for cid in TWIST_BENCHMARK}
    bench = evaluate_twist_benchmark(traces)
    assert bench["total"] == len(TWIST_BENCHMARK)
    # Deterministic --no-llm ignores request-specific rules and fails 16/28 twist cases (12/28 match).
    assert bench["matched"] == 12
    assert bench["total"] - bench["matched"] == 16


def test_evaluator_warns_on_spec_error():
    from agent.pipeline import RunContext, run_case
    from data.loader import load_dataset
    from evaluation.main import evaluate_case
    ds = load_dataset()
    rc = RunContext(ds=ds, llm=None, use_llm=False, run_id="test-spec-err")
    _row, trace = run_case(rc, "case_36")
    trace["spec"] = {"error": "RuntimeError: simulated failure"}
    ev = evaluate_case(ds, trace)
    assert ev["verdict"] == "WARN"
    assert any("spec extraction failed" in s for s in ev["soft"])
