"""Test cost and timing (code, never the LLM).

estimated_cost_usd     = arms x per-arm media + one-time fees (or the option's total price)
available_for_test_usd = budget left after the recommended rollout (unallocated_budget_usd)
fits_budget            = available >= estimated
per_arm_affordable     = floor((available - fees) / arms, to the cent)
shortfall_usd          = max(0, estimated - available)
delivery_days          = ceil(needed_per_arm / per_arm_per_day)
result_date            = start_date + delivery_days + review_days   (the start date is day zero)
fits_sample            = needed_per_arm <= available_per_arm
fits_deadline          = result_date <= result_needed_by           (only when a date is given)
The test is never subtracted from unallocated_budget_usd.
"""
from __future__ import annotations

import datetime as dt
import math


def _money(x: float) -> float | int:
    x = round(float(x), 2)
    return int(x) if x.is_integer() else x


def assess(option, available_for_test: float, result_needed_by: str | None = None) -> dict:
    arms = option.arms or 2
    fee = float(option.one_time_fee_usd or 0)
    if option.total_cost_usd is not None:
        estimated = float(option.total_cost_usd)
        # When a flat-price slot has no per-arm media cost, models sometimes mirror total_cost_usd
        # into one_time_fee_usd; don't subtract the slot price as an extra fee in per_arm_affordable.
        if option.per_arm_media_usd is None and abs(fee - estimated) < 1e-9:
            fee = 0.0
    elif option.per_arm_media_usd is not None:
        estimated = arms * float(option.per_arm_media_usd) + fee
    else:
        estimated = None
    out: dict = {"name": option.name, "arms": arms}
    if option.scope_id:
        out["scope_id"] = option.scope_id
    available = float(available_for_test)
    out["available_for_test_usd"] = _money(available)
    if estimated is not None:
        out["estimated_cost_usd"] = _money(estimated)
        out["fits_budget"] = available + 1e-9 >= estimated
        out["shortfall_usd"] = _money(max(0.0, estimated - available))
        out["per_arm_affordable_usd"] = _money(math.floor(max(0.0, available - fee) / arms * 100) / 100)
        if option.per_arm_media_usd is not None:
            out["per_arm_media_usd"] = _money(option.per_arm_media_usd)
        if fee:
            out["one_time_fee_usd"] = _money(fee)
    needed = option.needed_per_arm
    if (needed is not None and option.available_per_arm is None and option.per_arm_per_day is None
            and option.per_arm_media_usd is not None and abs(float(needed) - float(option.per_arm_media_usd)) < 1e-9):
        needed = None
    if needed is not None:
        out["needed_per_arm"] = needed
        if option.available_per_arm is not None:
            out["available_per_arm"] = option.available_per_arm
            out["fits_sample"] = needed <= option.available_per_arm
        if option.per_arm_per_day:
            out["delivery_days"] = math.ceil(needed / float(option.per_arm_per_day) - 1e-9)
    if option.start_date:
        out["start_date"] = option.start_date
        if option.review_days is not None:
            out["review_days"] = int(option.review_days)
        if needed is None or "delivery_days" in out:
            days = out.get("delivery_days", 0) + int(option.review_days or 0)
            try:
                start = dt.date.fromisoformat(option.start_date[:10])
                out["result_date"] = (start + dt.timedelta(days=days)).isoformat()
            except ValueError:
                pass
    if result_needed_by and out.get("result_date"):
        out["result_needed_by"] = result_needed_by
        out["fits_deadline"] = out["result_date"] <= result_needed_by
    return out


def assess_all(test_spec, available_for_test: float) -> list[dict]:
    if test_spec is None:
        return []
    return [assess(o, available_for_test, test_spec.result_needed_by) for o in test_spec.options]
