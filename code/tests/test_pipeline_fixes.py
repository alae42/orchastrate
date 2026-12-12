"""Offline unit tests for pipeline, validator, LLM client, and evaluator edge cases."""
from __future__ import annotations

import copy
import json

from agent.pipeline import _drop_bad_parts
from agent.schemas import TestOption
from agent.validate import validate_row
from data.loader import Dataset
from llm import client
from tools import feasibility
from tools.allocate import AllocationResult, Constraints, OptionCaps, allocate
from tools.evidence import ms_to_stamp
from tools.metrics import Option
from tools.numbers import collect_numbers, untraced, with_roundings


def test_numbers_accepts_negative_pack_values_written_without_minus():
    pack = {"net_value_usd": -12.5, "additional_events_before_fail": -3}
    acc = with_roundings(collect_numbers(pack, set()))
    assert untraced("Observed net value -$12.50 is 3 events over the limit.", acc) == []


def test_ms_to_stamp_handles_rounding_boundaries():
    assert ms_to_stamp(4000) == "00:04"
    assert ms_to_stamp(4040) == "00:04"
    assert ms_to_stamp(6500) == "00:06.5"
    assert ms_to_stamp(9960) == "00:10"
    assert ms_to_stamp(59960) == "01:00"


def test_feasibility_does_not_assume_zero_delivery_days_when_rate_missing():
    opt = TestOption(name="slot", needed_per_arm=20, start_date="2026-05-01", review_days=2)
    out = feasibility.assess(opt, 100.0, "2026-05-05")
    assert "result_date" not in out and "fits_deadline" not in out


def test_allocate_blocks_respects_scope_cap_and_shared_cap():
    ds = Dataset(root=None)
    ds.scopes["scope_1"] = {"scope_id": "scope_1", "max_spend_usd": 150}
    req = {"case_id": "c1", "as_of": "2026-05-01", "budget_usd": 300, "objective": "cost_per_outcome",
           "secondary_metric": "return_rate", "secondary_operator": "<=", "secondary_limit_pct": 10}
    o1 = Option(case_id="c1", ad_id="ad_1", scope_id="scope_1", spend=100, outcomes=20,
                primary_status="confirmed", primary_value=5.0, sec_status="confirmed", sec_num=1, sec_den=20,
                sec_rate=5.0, meets_limit=True)
    o2 = Option(case_id="c1", ad_id="ad_2", scope_id="scope_1", spend=100, outcomes=15,
                primary_status="confirmed", primary_value=6.67, sec_status="confirmed", sec_num=1, sec_den=20,
                sec_rate=5.0, meets_limit=True)
    cons = Constraints(
        mode="indivisible_block", max_bookings=2,
        quotes={("ad_1", "scope_1"): (100, "question"), ("ad_2", "scope_1"): (100, "question")},
    )
    res = allocate(ds, req, [o1, o2], cons)
    # Scope cap is 150, so only one $100 block fits (not both $200)
    assert len(res.allocations) == 1 and res.allocations[0]["ad_id"] == "ad_1"

    # Shared cap blocks a quote that exceeds it
    cons2 = Constraints(
        mode="indivisible_block", max_bookings=1,
        quotes={("ad_1", "scope_1"): (100, "question")},
        groups=[{"name": "g1", "members": {("ad_1", "scope_1")}, "amount": 80, "source": "question"}],
    )
    res2 = allocate(ds, req, [o1], cons2)
    assert res2.allocations == []


def test_drop_bad_parts_removes_only_out_of_bounds_timestamp():
    ds = Dataset(root=None)
    ds.ads["ad_1"] = {"ad_id": "ad_1"}
    req = {"case_id": "c1", "as_of": "2026-05-01"}
    nar = {
        "rationale": "Keep good rationale.",
        "comparisons": [],
        "extra_evidence": [],
        "creative_recommendations": [
            {"ad_variant_id": "ad_1", "element": "hook", "proposed_change": "keep", "reference": "00:02–00:04"},
            {"ad_variant_id": "ad_1", "element": "end", "proposed_change": "bad", "reference": "00:25–00:30"},
        ],
    }
    cleaned = _drop_bad_parts(ds, req, nar, ["timestamp 25s is beyond the 10s video of ad_1"], video_durations={"ad_1": 10.0})
    assert len(cleaned["creative_recommendations"]) == 1
    assert cleaned["creative_recommendations"][0]["element"] == "hook"
    assert cleaned["rationale"] == "Keep good rationale."


def test_validate_row_checks_whole_dollars_and_shared_caps():
    ds = Dataset(root=None)
    ds.scopes["scope_1"] = {"scope_id": "scope_1", "max_spend_usd": 200}
    req = {"case_id": "c1", "as_of": "2026-05-01", "budget_usd": 200, "objective": "cost_per_outcome",
           "secondary_metric": "return_rate", "secondary_operator": "<=", "secondary_limit_pct": 10}
    o1 = Option(case_id="c1", ad_id="ad_1", scope_id="scope_1", spend=100, outcomes=20,
                primary_status="confirmed", primary_value=5.0, sec_status="confirmed", sec_num=1, sec_den=20,
                sec_rate=5.0, meets_limit=True)
    from tools.metrics import metric_entry
    alloc = AllocationResult(budget=200, ranked=[o1], caps={o1.key: OptionCaps(scope_cap=200)})
    cons = Constraints(groups=[{"name": "g1", "members": {o1.key}, "amount": 50, "source": "question"}])
    row = {
        "allocations_json": [{"ad_variant_id": "ad_1", "scope": {"scope_id": "scope_1"}, "allocation_usd": 60.5}],
        "unallocated_budget_usd": 139.5,
        "decision_metrics_json": [metric_entry(o1, req)],
        "creative_recommendations_json": [],
        "comparisons_json": [],
        "evidence_refs_json": [],
        "rationale": "ok",
    }
    errs = validate_row(ds, req, row, [o1], alloc, cons=cons)
    assert any("whole dollars" in e for e in errs)
    assert any("shared cap" in e for e in errs)


def test_chat_tools_json_never_sends_consecutive_user_messages(monkeypatch, tmp_path):
    import config
    monkeypatch.setattr(config, "role_models", lambda role: [("deepseek", "m")])
    monkeypatch.setattr(config, "LLM_CACHE_DIR", tmp_path)
    llm = client.LLMClient(run_dir=None, fresh=True)
    seen_roles = []

    def fake_create(provider, model, payload):
        roles = [m["role"] for m in payload["messages"]]
        seen_roles.append(roles)
        # Verify no two consecutive user messages ever occur
        for a, b in zip(roles, roles[1:]):
            assert not (a == "user" and b == "user"), f"consecutive user messages: {roles}"
        if len(seen_roles) == 1:
            return {"choices": [{"message": {"content": "not json"}, "finish_reason": "stop"}], "usage": {}}
        return {"choices": [{"message": {"content": '{"ok": true}'}, "finish_reason": "stop"}], "usage": {}}

    monkeypatch.setattr(llm, "_create", fake_create)
    obj, _usages, _raw, _tools = llm.chat_tools_json("narrative", [{"role": "user", "content": "hi"}], [], lambda n, a: {})
    assert obj == {"ok": True} and len(seen_roles) == 2


def test_missing_keys_allows_optional_fallback_without_key(monkeypatch):
    import config
    monkeypatch.setattr(config, "role_models", lambda role: [("deepseek", "deepseek-flash"), ("groq", "gpt-oss-120b")])
    monkeypatch.setattr(config, "has_key", lambda var: var == "DEEPSEEK_API_KEY")
    assert client.missing_keys(("text",)) == []
    assert client.missing_keys(("judge",)) == []
