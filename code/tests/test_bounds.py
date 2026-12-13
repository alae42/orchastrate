"""Pending secondary audits with client-stated counts, settled-zero counts, and the spec checks
for fixed booking menus (case_642/643, case_55, case_293/442 families)."""
from __future__ import annotations

import pytest

from agent.schemas import RequestSpec, SecondaryBound
from data import visibility as V
from tools.allocate import Constraints, OptionCaps, exclusion_reason
from tools.metrics import Option, apply_secondary_bounds, metric_entry, secondary_bound

REQ = {"case_id": "case_x", "objective": "cost_per_outcome", "secondary_metric": "live_mode_misrouting_rate",
       "secondary_operator": "<=", "secondary_limit_pct": 2, "question": ""}


def _pending_option(ad="ad_191", scope="scope_1"):
    opt = Option(case_id="case_x", ad_id=ad, scope_id=scope, spend=112.84, outcomes=28,
                 primary_status=V.CONFIRMED, primary_value=4.03, sec_status=V.PENDING)
    opt.secondary_reports = [("delivery_1", {"report_id": "secondary-report_2497", "numerator": None,
                                             "denominator": 100}, V.PENDING)]
    return opt


def _bound(events):
    return SecondaryBound(ad_id="ad_191", adjudicated=98, adjudicated_events=events, unresolved=2,
                          max_events_per_unresolved=1, denominator=100, rule="worst_case")


def test_worst_case_at_the_limit_is_fundable():
    opt = _pending_option()
    apply_secondary_bounds([opt], [_bound(0)], REQ)
    sb = opt.sec_bound
    assert (sb["best_rate_pct"], sb["worst_rate_pct"]) == (0.0, 2.0)
    assert sb["fundable"] and sb["max_additional_events"] == 2
    assert opt.meets_limit is True
    assert exclusion_reason(opt, OptionCaps(scope_cap=140), REQ, Constraints()) is None
    sec = metric_entry(opt, REQ)["secondary"]
    assert sec["status"] == "pending" and sec["value"] is None and sec["meets_limit"] is True
    assert (sec["best_case_pct"], sec["worst_case_pct"]) == (0.0, 2.0)


def test_worst_case_above_the_limit_stays_blocked():
    opt = _pending_option()
    apply_secondary_bounds([opt], [_bound(1)], REQ)
    sb = opt.sec_bound
    assert (sb["best_rate_pct"], sb["worst_rate_pct"]) == (1.0, 3.0)
    assert not sb["fundable"] and sb["max_additional_events"] == 1
    assert opt.meets_limit is None  # best case passes, worst case fails: not established
    reason = exclusion_reason(opt, OptionCaps(scope_cap=140), REQ, Constraints())
    assert reason and "worst-case rate 3" in reason


def test_bound_needs_unresolved_or_adjudicated():
    opt = _pending_option()
    assert secondary_bound(opt, SecondaryBound(ad_id="ad_191", adjudicated_events=0, denominator=100), REQ) is None
    # unresolved derived from denominator - adjudicated
    sb = secondary_bound(opt, SecondaryBound(ad_id="ad_191", adjudicated=98, adjudicated_events=0, denominator=100), REQ)
    assert sb["worst_rate_pct"] == 2.0


def test_floor_metric_swaps_best_and_worst():
    req = dict(REQ, secondary_operator=">=", secondary_limit_pct=95)
    opt = _pending_option()
    sb = secondary_bound(opt, SecondaryBound(ad_id="ad_191", adjudicated_events=94, unresolved=2, denominator=100), req)
    assert (sb["worst_rate_pct"], sb["best_rate_pct"]) == (94.0, 96.0)
    assert not sb["fundable"] and sb["meets_limit"] is None


def test_bound_ignored_for_confirmed_secondary():
    opt = _pending_option()
    opt.sec_status = V.CONFIRMED
    assert apply_secondary_bounds([opt], [_bound(0)], REQ) == []
    assert opt.sec_bound is None


def test_settled_zero_is_named_in_the_exclusion():
    opt = Option(case_id="case_x", ad_id="ad_46", scope_id="scope_1", spend=60.0, outcomes=0,
                 primary_status=V.UNAVAILABLE, sec_status=V.CONFIRMED, meets_limit=True)
    assert exclusion_reason(opt, OptionCaps(), REQ, Constraints()) == "settled count of 0 qualifying outcomes at the cutoff"


def test_spec_parses_menu_and_bounds():
    spec = RequestSpec.model_validate({
        "booking": {"mode": "menu", "menu_combined_secondary": True, "menu_scope_limit_pct": 12,
                    "menu": [{"name": "Seattle video", "parts": [{"ad_id": "ad_13", "amount_usd": 60}]},
                             {"name": "bundle", "excludes": ["Seattle video"], "max_count": "1",
                              "parts": [{"ad_id": "ad_13", "amount_usd": 42}, "not a part"]}]},
        "secondary_bounds": [{"ad_id": "ad_191", "denominator": 100, "adjudicated_events": 0, "rule": "worst case"},
                             "junk"],
    })
    assert spec.booking.mode == "menu" and len(spec.booking.menu) == 2
    assert len(spec.booking.menu[1].parts) == 1 and spec.booking.menu[1].excludes == ["Seattle video"]
    assert spec.secondary_bounds[0].rule == "worst_case" and len(spec.secondary_bounds) == 1


@pytest.mark.parametrize("mode", ["Menu", "menu", " MENU "])
def test_booking_mode_menu_spelling(mode):
    assert RequestSpec.model_validate({"booking": {"mode": mode}}).booking.mode == "menu"
