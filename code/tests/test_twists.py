"""Hand-derived expectations for request twists (BUILD_PLAN P6). The LLM is replaced by a fixed
spec (what a correct extraction looks like) and a fake judge, so these run offline."""
from __future__ import annotations

import json

from agent.pipeline import RunContext, spec_unit_values
from agent.schemas import Booking, GateOut, Quote, RequestSpec, SharedCap, TestOption, TestSpec, UnitValue
from agent.spec import sanitize_spec, spec_to_constraints
from data.loader import load_dataset
from tools import feasibility
from tools.allocate import allocate
from tools.metrics import case_options
from tools.registry import ToolContext, get_ab_test, get_delivery
from tools.pack import comparability


class FakeLLM:
    """Answers gate questions from a fixed table; records calls."""

    def __init__(self, verdicts: dict | None = None):
        self.verdicts = verdicts or {}
        self.calls = []

    def chat_json(self, role, messages, validator=None, case_id=None, max_tokens=None, repairs=1):
        self.calls.append(role)
        payload = json.loads(messages[-1]["content"].split("INPUT:\n", 1)[1])
        ad = payload["creative"]["ad_id"]
        obj = {"results": [{"ad_id": ad, "compliant": self.verdicts.get(ad, "true"), "evidence": "fake", "reference": ""}]}
        return (validator(obj) if validator else obj), [{"input_tokens": 0, "output_tokens": 0}], json.dumps(obj)


def run_with_spec(case_id: str, spec: RequestSpec, verdicts: dict | None = None):
    ds = load_dataset()
    req = ds.requests[case_id]
    spec, _notes = sanitize_spec(ds, req, spec)
    uv, inc = spec_unit_values(spec, req)
    options = case_options(ds, req, uv, inc)
    rc = RunContext(ds=ds, run_id="test", use_llm=True, llm=FakeLLM(verdicts))
    cons, notes = spec_to_constraints(rc, req, spec, options, ToolContext(ds, req))
    res = allocate(ds, req, options, cons)
    return res, notes


def alloc_tuples(res):
    return sorted((a["ad_id"], a["scope_id"], a["amount"]) for a in res.allocations)


def test_case_54_block_uses_signed_quote():
    # the model cites the superseded provisional quote; code must switch to the in-force $150 one
    spec = RequestSpec(booking=Booking(mode="indivisible_block", max_bookings=1,
                                       quotes=[Quote(ad_id="ad_41", scope_id="scope_336", amount_usd=156, source="ad-limit_714")]))
    res, notes = run_with_spec("case_54", spec)
    assert alloc_tuples(res) == [("ad_41", "scope_336", 150)]
    assert res.unallocated == 10
    assert res.forecasts[("ad_41", "scope_336")]["projected_outcomes"] == 11
    assert res.forecasts[("ad_42", "scope_336")]["projected_outcomes"] == 7


def test_case_59_reservation_net_value():
    spec = RequestSpec(booking=Booking(mode="reservation", max_bookings=1),
                       unit_values=[UnitValue(ad_id="ad_101", value_usd=9.20, source="ad-limit_737"),
                                    UnitValue(ad_id="ad_101", value_usd=11.45, source="ad-limit_738"),
                                    UnitValue(ad_id="ad_102", value_usd=6.30, source="ad-limit_739")])
    res, _ = run_with_spec("case_59", spec)
    assert alloc_tuples(res) == [("ad_101", "scope_340", 135)]
    assert res.forecasts[("ad_101", "scope_340")]["projected_net_value_usd"] == 46.65
    assert res.forecasts[("ad_102", "scope_340")]["projected_net_value_usd"] == 26.0


def test_case_82_shared_cap_latest_version():
    spec = RequestSpec(shared_caps=[SharedCap(ad_ids=["ad_135", "ad_136"], amount_usd=133, effective_on="2026-09-29"),
                                    SharedCap(ad_ids=["ad_135", "ad_136"], amount_usd=110, effective_on="2026-10-05")])
    res, _ = run_with_spec("case_82", spec)
    assert alloc_tuples(res) == [("ad_135", "scope_1381", 72), ("ad_136", "scope_1382", 38)]
    assert res.unallocated == 15


def test_case_121_test_slot_fits_budget():
    spec = RequestSpec(test=TestSpec(requested=True, options=[TestOption(name="California slot", scope_id="scope_319",
                                                                         per_arm_media_usd=27, one_time_fee_usd=6)]))
    res, _ = run_with_spec("case_121", spec)
    assert alloc_tuples(res) == [("ad_92", "scope_319", 52), ("ad_93", "scope_320", 70)]
    assert res.unallocated == 62
    t = feasibility.assess_all(spec.test, res.unallocated)[0]
    assert t["estimated_cost_usd"] == 60 and t["available_for_test_usd"] == 62 and t["fits_budget"] is True


def test_case_50_test_timing_from_limit_terms():
    # terms from ad-limit_10: $22/arm + $6 once, 15 needed of 34 available, 18 per arm per day,
    # start Jan 28 (day zero), two review days; result needed by Jan 31
    opt = TestOption(name="New York slot", per_arm_media_usd=22, one_time_fee_usd=6, needed_per_arm=15,
                     available_per_arm=34, per_arm_per_day=18, start_date="2026-01-28", review_days=2)
    t = feasibility.assess(opt, 60, "2026-01-31")
    assert t["estimated_cost_usd"] == 50 and t["delivery_days"] == 1
    assert t["result_date"] == "2026-01-31" and t["fits_deadline"] is True and t["fits_sample"] is True


def test_case_78_creative_gate_blocks_noncompliant():
    res, notes = run_with_spec("case_78", RequestSpec(), verdicts={"ad_218": "false", "ad_219": "true"})
    assert alloc_tuples(res) == [("ad_219", "scope_1104", 125)]


def test_case_76_floor_operator():
    res, _ = run_with_spec("case_76", RequestSpec())
    assert alloc_tuples(res) == [("ad_23", "scope_353", 135)]


def test_case_52_clean_comparison_drops_refill():
    ds = load_dataset()
    req = ds.requests["case_52"]
    res, _ = run_with_spec("case_52", RequestSpec())
    assert alloc_tuples(res) == [("ad_71", "scope_191", 150)]
    tc = ToolContext(ds, req)
    comp_ids = {r["comparison_id"] for d in ("delivery_621", "delivery_622", "delivery_623") for r in ds.ab_by_delivery.get(d, [])}
    found_clean = False
    for cid in comp_ids:
        c = get_ab_test(tc, cid)
        for arm in c.get("arms", []):
            if "clean_pool" in arm:
                assert "delivery_623" not in arm["clean_pool"]["delivery_ids"]
                found_clean = True
    assert found_clean


def test_case_46_reference_extract_not_outcome_benchmark():
    ds = load_dataset()
    req = ds.requests["case_46"]
    res, _ = run_with_spec("case_46", RequestSpec())
    assert alloc_tuples(res) == [("ad_58", "scope_1082", 135)]
    d = get_delivery(ToolContext(ds, req), "delivery_1963")
    assert comparability(ds, req, d, case_options(ds, req))["usable_as"] != "outcome benchmark"


def test_case_323_and_164_ignore_operational_dashboard_export():
    # Signed seven-day reconciliation controls over newer operational 14-day dashboard export
    ds = load_dataset()
    opts_323 = case_options(ds, ds.requests["case_323"])
    by_ad_323 = {o.ad_id: o for o in opts_323}
    assert by_ad_323["ad_01"].outcomes == 13
    assert by_ad_323["ad_05"].outcomes == 17
    res_323, _ = run_with_spec("case_323", RequestSpec())
    assert alloc_tuples(res_323) == [("ad_05", "scope_490", 120)]

    opts_164 = case_options(ds, ds.requests["case_164"])
    by_ad_164 = {o.ad_id: o for o in opts_164}
    assert by_ad_164["ad_01"].outcomes == 23
    assert by_ad_164["ad_01"].outcome_reports[0][1]["report_id"] == "outcome-report_1879"


def test_get_delivery_never_leaks_post_cutoff_report_ids():
    # sample case_01 has secondary-report_05 published after as_of
    ds = load_dataset()
    req = ds.requests["case_01"]
    tc = ToolContext(ds, req)
    d = tc.call("get_delivery", delivery_id="delivery_04")
    assert "hidden_after_cutoff" not in d
    assert "secondary-report_05" not in tc.calls[-1]["result_ids"]


def test_mid_video_played_window_in_get_video_segments():
    from tools.registry import get_video_segments
    ds = load_dataset()
    mid_dels = [did for did, segs in ds.segments_by_delivery.items()
                if segs and min(s["segment_start_ms"] for s in segs) > 0]
    assert mid_dels
    did = mid_dels[0]
    d = ds.deliveries[did]
    req = ds.requests[ds.scopes[d["scope_id"]]["case_id"]]
    seg_info = get_video_segments(ToolContext(ds, req), did)
    assert seg_info["played_window"] is not None
    assert not seg_info["played_window"].startswith("00:00\u2013")


def test_peer_comparability_distinguishes_matching_vs_mismatched_windows():
    ds = load_dataset()
    # case_331: same success_event, same audience, same 7-day window -> outcome benchmark
    req_331 = ds.requests["case_331"]
    d_331 = get_delivery(ToolContext(ds, req_331), "delivery_2187")
    c_331 = comparability(ds, req_331, d_331, case_options(ds, req_331))
    assert c_331["same_reporting_window"] is True and c_331["usable_as"] == "outcome benchmark"
    # case_72: 14-day peer window vs 7-day client window -> NOT usable as outcome benchmark
    req_72 = ds.requests["case_72"]
    d_72 = get_delivery(ToolContext(ds, req_72), "delivery_1984")
    c_72 = comparability(ds, req_72, d_72, case_options(ds, req_72))
    assert c_72["same_reporting_window"] is False and c_72["usable_as"] != "outcome benchmark"
    # case_133: incomplete final day -> flagged not usable
    req_133 = ds.requests["case_133"]
    d_133 = get_delivery(ToolContext(ds, req_133), "delivery_2031")
    c_133 = comparability(ds, req_133, d_133, case_options(ds, req_133))
    assert c_133["incomplete_window"] is True and "incomplete" in c_133["usable_as"]


def test_case_382_option_row_exposes_extra_secondary_metric():
    from tools.pack import option_row
    ds = load_dataset()
    req = ds.requests["case_382"]
    opts = case_options(ds, req)
    res = allocate(ds, req, opts)
    row = option_row(ds, req, opts[0], res)
    extra = row.get("extra_secondary_metrics") or []
    assert any(x["metric"] == "live_mode_misrouting_rate" and x["numerator"] == 0 for x in extra)
