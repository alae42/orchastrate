"""Unit tests for fixed-option / bundle menu allocation and independent menu_check."""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

CODE_DIR = Path(__file__).resolve().parents[1]
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

from evaluation.menu_check import check_menu
from tools.allocate import AllocationResult, Constraints, OptionCaps
from tools.menu import allocate_menu


def _starbucks_menu():
    """Hand-built Starbucks three-option menu matching case_293 / case_442."""
    return [
        {
            "name": "Seattle video",
            "parts": [{
                "key": ("ad_13", "scope_291"),
                "amount": 60.0,
                "outcomes": 12,
                "sec_events": 3,
                "sec_base": 20,
            }],
            "excludes": {"Two-market bundle"},
            "max_count": 1,
        },
        {
            "name": "Boston text",
            "parts": [{
                "key": ("ad_12", "scope_292"),
                "amount": 60.0,
                "outcomes": 8,
                "sec_events": 1,
                "sec_base": 20,
            }],
            "excludes": {"Two-market bundle"},
            "max_count": 1,
        },
        {
            "name": "Two-market bundle",
            "parts": [
                {
                    "key": ("ad_13", "scope_291"),
                    "amount": 42.0,
                    "outcomes": 10,
                    "sec_events": 1,
                    "sec_base": 12,
                },
                {
                    "key": ("ad_12", "scope_292"),
                    "amount": 58.0,
                    "outcomes": 7,
                    "sec_events": 1,
                    "sec_base": 18,
                },
            ],
            "excludes": {"Seattle video", "Boston text"},
            "max_count": 1,
        },
    ]


def _make_cons(menu, *, combined=True, scope_limit_pct=None, excluded=None, groups=None):
    cons = Constraints(excluded=excluded or {}, groups=groups or [], mode="menu")
    cons.menu = menu
    cons.menu_combined = combined
    cons.menu_scope_limit_pct = scope_limit_pct
    return cons


def _starbucks_caps():
    return {
        ("ad_13", "scope_291"): OptionCaps(ad_cap=62.0, ad_cap_source="ad-limit_16", scope_cap=80.0),
        ("ad_12", "scope_292"): OptionCaps(scope_cap=64.0),
    }


def _fake_ds_for_starbucks():
    """Minimal mock dataset for independent check_menu tests (no external dataset needed)."""
    scopes = [
        {"scope_id": "scope_291", "case_id": "case_menu", "eligible": 1, "max_spend_usd": 80.0},
        {"scope_id": "scope_292", "case_id": "case_menu", "eligible": 1, "max_spend_usd": 64.0},
    ]
    limits = [
        {"limit_id": "ad-limit_16", "scope_id": "scope_291", "ad_id": "ad_13",
         "max_spend_usd": 62.0, "effective_on": "2026-06-01", "reported_on": "2026-06-01"},
    ]
    deliveries = {
        "scope_291": [{"delivery_id": "delivery_1", "ad_id": "ad_13", "delivery_date": "2026-05-20"}],
        "scope_292": [{"delivery_id": "delivery_2", "ad_id": "ad_12", "delivery_date": "2026-05-20"}],
    }
    return SimpleNamespace(
        scopes_by_case={"case_menu": scopes},
        scopes={s["scope_id"]: s for s in scopes},
        deliveries_by_scope=deliveries,
        limits_by_scope={"scope_291": limits, "scope_292": []},
    )


def _spec_menu_payload(combined=True, scope_limit_pct=None):
    return {
        "mode": "menu",
        "menu": [
            {
                "name": "Seattle video",
                "parts": [{"ad_id": "ad_13", "scope_id": "scope_291", "amount_usd": 60,
                           "projected_outcomes": 12, "projected_secondary_events": 3, "projected_secondary_base": 20}],
                "excludes": ["Two-market bundle"],
                "max_count": 1,
            },
            {
                "name": "Boston text",
                "parts": [{"ad_id": "ad_12", "scope_id": "scope_292", "amount_usd": 60,
                           "projected_outcomes": 8, "projected_secondary_events": 1, "projected_secondary_base": 20}],
                "excludes": ["Two-market bundle"],
                "max_count": 1,
            },
            {
                "name": "Two-market bundle",
                "parts": [
                    {"ad_id": "ad_13", "scope_id": "scope_291", "amount_usd": 42,
                     "projected_outcomes": 10, "projected_secondary_events": 1, "projected_secondary_base": 12},
                    {"ad_id": "ad_12", "scope_id": "scope_292", "amount_usd": 58,
                     "projected_outcomes": 7, "projected_secondary_events": 1, "projected_secondary_base": 18},
                ],
                "excludes": ["Seattle video", "Boston text"],
                "max_count": 1,
            },
        ],
        "menu_combined_secondary": combined,
        "menu_scope_limit_pct": scope_limit_pct,
    }


def test_menu_case_293_combined_rate_picks_both_standalones():
    """Case 293: combined 10% cap allows Seattle ($60, 12, 3/20) + Boston ($60, 8, 1/20) = 20 orders, 4/40 = 10%."""
    req = {
        "case_id": "case_menu",
        "as_of": "2026-06-02",
        "budget_usd": 120,
        "objective": "max_confirmed_outcomes",
        "secondary_operator": "<=",
        "secondary_limit_pct": 10,
    }
    res = AllocationResult(budget=120.0, caps=_starbucks_caps(), mode="menu")
    cons = _make_cons(_starbucks_menu(), combined=True, scope_limit_pct=None)
    allocate_menu(req, res, cons)

    assert res.allocations == [
        {"ad_id": "ad_13", "scope_id": "scope_291", "amount": 60},
        {"ad_id": "ad_12", "scope_id": "scope_292", "amount": 60},
    ]
    assert res.unallocated == 0
    assert res.forecasts[("ad_13", "scope_291")]["projected_outcomes"] == 12
    assert res.forecasts[("ad_13", "scope_291")]["projected_secondary"] == "3/20"
    assert res.forecasts[("ad_12", "scope_292")]["projected_outcomes"] == 8
    assert res.binding[("ad_13", "scope_291")] == "menu option Seattle video"
    assert any(s.startswith("chosen: Seattle video + Boston text") for s in res.steps)

    # Independent verifier agrees on optimal, rejects bundle as suboptimal and $62+$58 as infeasible
    ds = _fake_ds_for_starbucks()
    trace = {"spec": {"parsed": {"booking": _spec_menu_payload(combined=True, scope_limit_pct=None)}}, "constraints": {}}
    row_ok = {"allocations_json": [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_291"}, "allocation_usd": 60},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_292"}, "allocation_usd": 60},
    ]}
    assert check_menu(ds, req, trace, row_ok) == []

    row_subopt = {"allocations_json": [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_291"}, "allocation_usd": 42},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_292"}, "allocation_usd": 58},
    ]}
    errs_sub = check_menu(ds, req, trace, row_subopt)
    assert errs_sub and "suboptimal" in errs_sub[0]

    row_bad = {"allocations_json": [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_291"}, "allocation_usd": 62},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_292"}, "allocation_usd": 58},
    ]}
    errs_bad = check_menu(ds, req, trace, row_bad)
    assert errs_bad and "do not match any feasible" in errs_bad[0]


def test_menu_case_442_per_scope_cap_forces_bundle():
    """Case 442: adding a 12% per-market cap rules out Seattle standalone (15%) -> bundle ($42+$58, 17 orders, $20 left)."""
    req = {
        "case_id": "case_menu",
        "as_of": "2026-06-02",
        "budget_usd": 120,
        "objective": "max_confirmed_outcomes",
        "secondary_operator": "<=",
        "secondary_limit_pct": 10,
    }
    res = AllocationResult(budget=120.0, caps=_starbucks_caps(), mode="menu")
    cons = _make_cons(_starbucks_menu(), combined=True, scope_limit_pct=12)
    allocate_menu(req, res, cons)

    assert res.allocations == [
        {"ad_id": "ad_13", "scope_id": "scope_291", "amount": 42},
        {"ad_id": "ad_12", "scope_id": "scope_292", "amount": 58},
    ]
    assert res.unallocated == 20
    assert res.forecasts[("ad_13", "scope_291")] == {
        "projected_outcomes": 10,
        "projected_secondary": "1/12",
        "projected_secondary_rate_pct": 8.33,
        "status": "projected",
        "menu_option": "Two-market bundle",
    }
    assert res.forecasts[("ad_12", "scope_292")]["projected_secondary"] == "1/18"
    assert res.forecasts[("ad_12", "scope_292")]["projected_secondary_rate_pct"] == 5.56
    assert any("per-scope" in s for s in res.steps)
    assert any(s.startswith("chosen: Two-market bundle") for s in res.steps)

    ds = _fake_ds_for_starbucks()
    trace = {"spec": {"parsed": {"booking": _spec_menu_payload(combined=True, scope_limit_pct=12)}}, "constraints": {}}
    row_ok = {"allocations_json": [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_291"}, "allocation_usd": 42},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_292"}, "allocation_usd": 58},
    ]}
    assert check_menu(ds, req, trace, row_ok) == []

    # Standalones $60+$60 must be rejected under the 12% per-scope cap
    row_illegal = {"allocations_json": [
        {"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_291"}, "allocation_usd": 60},
        {"ad_variant_id": "ad_12", "scope": {"scope_id": "scope_292"}, "allocation_usd": 60},
    ]}
    assert check_menu(ds, req, trace, row_illegal)


def test_menu_cost_per_outcome_objective_and_tiebreak():
    """cost_per_outcome minimizes spend/outcomes and breaks ties toward more outcomes."""
    req = {
        "case_id": "case_cpo",
        "as_of": "2026-06-02",
        "budget_usd": 100,
        "objective": "cost_per_outcome",
        "secondary_operator": "<=",
        "secondary_limit_pct": 10,
    }
    menu = [
        {
            "name": "Small pack",
            "parts": [{"key": ("ad_1", "scope_1"), "amount": 40.0, "outcomes": 8, "sec_events": 1, "sec_base": 20}],
            "excludes": {"Large pack"},
            "max_count": 1,
        },
        {
            "name": "Large pack",
            "parts": [{"key": ("ad_1", "scope_1"), "amount": 80.0, "outcomes": 16, "sec_events": 2, "sec_base": 40}],
            "excludes": {"Small pack"},
            "max_count": 1,
        },
        {
            "name": "Expensive pack",
            "parts": [{"key": ("ad_2", "scope_2"), "amount": 60.0, "outcomes": 10, "sec_events": 1, "sec_base": 20}],
            "excludes": set(),
            "max_count": 1,
        },
    ]
    caps = {
        ("ad_1", "scope_1"): OptionCaps(scope_cap=100.0),
        ("ad_2", "scope_2"): OptionCaps(scope_cap=100.0),
    }
    res = AllocationResult(budget=100.0, caps=caps, mode="menu")
    cons = _make_cons(menu, combined=False)
    allocate_menu(req, res, cons)

    # Small pack ($5.00/out, 8) ties CPO with Large pack ($5.00/out, 16) -> Large pack wins on more outcomes!
    assert res.allocations == [{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 80}]
    assert res.unallocated == 20


def test_menu_no_feasible_set():
    """When every option violates caps, budget, or secondary limits, allocate nothing and explain why."""
    req = {
        "case_id": "case_infeas",
        "as_of": "2026-06-02",
        "budget_usd": 120,
        "objective": "max_confirmed_outcomes",
        "secondary_operator": "<=",
        "secondary_limit_pct": 5,
    }
    menu = [
        {
            "name": "High-rate option",
            "parts": [{"key": ("ad_13", "scope_291"), "amount": 60.0, "outcomes": 12, "sec_events": 3, "sec_base": 20}],
            "excludes": set(),
            "max_count": 1,
        },
        {
            "name": "Over-cap option",
            "parts": [{"key": ("ad_12", "scope_292"), "amount": 70.0, "outcomes": 15, "sec_events": 1, "sec_base": 50}],
            "excludes": set(),
            "max_count": 1,
        },
    ]
    res = AllocationResult(budget=120.0, caps=_starbucks_caps(), mode="menu")
    cons = _make_cons(menu, combined=True)
    allocate_menu(req, res, cons)

    assert res.allocations == []
    assert res.unallocated == 120
    assert any("chosen: none" in s for s in res.steps)


def test_menu_net_value_objective():
    """net_value maximizes projected contribution minus spend and rejects non-positive net value."""
    req = {
        "case_id": "case_nv",
        "as_of": "2026-06-02",
        "budget_usd": 100,
        "objective": "net_value",
        "secondary_operator": "<=",
        "secondary_limit_pct": 10,
    }
    opt_a = SimpleNamespace(key=("ad_1", "scope_1"), unit_value=10.0, incentive=1.0)  # net/out = $9
    opt_b = SimpleNamespace(key=("ad_2", "scope_1"), unit_value=4.0, incentive=0.0)   # net/out = $4
    menu = [
        {
            "name": "Profitable",
            "parts": [{"key": ("ad_1", "scope_1"), "amount": 50.0, "outcomes": 8, "sec_events": 1, "sec_base": 20}],
            "excludes": {"Unprofitable"},
            "max_count": 1,
        },
        {
            "name": "Unprofitable",
            "parts": [{"key": ("ad_2", "scope_1"), "amount": 50.0, "outcomes": 10, "sec_events": 1, "sec_base": 20}],
            "excludes": {"Profitable"},
            "max_count": 1,
        },
    ]
    caps = {
        ("ad_1", "scope_1"): OptionCaps(scope_cap=100.0),
        ("ad_2", "scope_1"): OptionCaps(scope_cap=100.0),
    }
    res = AllocationResult(budget=100.0, caps=caps, ranked=[opt_a], excluded=[(opt_b, "hist")], mode="menu")
    cons = _make_cons(menu, combined=True)
    allocate_menu(req, res, cons)

    # Profitable: 8*(10-1) - 50 = +$22; Unprofitable: 10*4 - 50 = -$10 (rejected)
    assert res.allocations == [{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 50}]
    assert res.unallocated == 50
