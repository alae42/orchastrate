"""Budget allocation: deterministic, whole dollars, never above any cap.

standard            rank fundable options by the client's objective, then fill each one up to
                    min(remaining budget, scope room, ad cap, shared-group room), floored to $1.
indivisible_block   the request allows only complete signed blocks: book the quote with the most
                    projected outcomes (floor(quote * outcomes / spend)); at most max_bookings.
reservation         net-value reservations at a fixed price: book the one with the highest projected
                    net value, only if it is positive.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from data import visibility as V
from data.loader import Dataset, id_num
from tools.metrics import Option

INF = float("inf")


@dataclass
class Constraints:
    """Rules from the request spec (LLM-extracted, code-checked). Empty = plain request."""
    excluded: dict = field(default_factory=dict)       # (ad_id, scope_id) -> reason
    extra_caps: dict = field(default_factory=dict)     # (ad_id, scope_id) -> (amount_usd, source)
    groups: list = field(default_factory=list)         # [{"name", "members": set[(ad, scope)], "amount", "source"}]
    mode: str = "standard"
    quotes: dict = field(default_factory=dict)         # (ad_id, scope_id) -> (amount_usd, source)
    max_bookings: int | None = None
    # fixed booking menu (mode "menu"): [{"name", "parts": [{"key": (ad, scope), "amount", "outcomes",
    # "sec_events", "sec_base"}], "excludes": set[str], "max_count": int}]; solved by tools/menu.py
    menu: list = field(default_factory=list)
    menu_combined: bool = False                        # limit applies to the combined projected counts
    menu_scope_limit_pct: float | None = None          # extra cap on the projected rate per funded scope


@dataclass
class OptionCaps:
    ad_cap: float | None = None          # in-force ad limit (None = no ad-specific cap)
    ad_cap_source: str | None = None     # ad-limit id
    scope_cap: float | None = None       # scope max_spend_usd (None = no scope cap)
    extra_cap: float | None = None
    extra_cap_source: str | None = None

    @property
    def effective(self) -> float:
        vals = [c for c in (self.ad_cap, self.scope_cap, self.extra_cap) if c is not None]
        return min(vals) if vals else INF


@dataclass
class AllocationResult:
    allocations: list = field(default_factory=list)    # [{"ad_id", "scope_id", "amount"}]
    unallocated: float = 0
    budget: float = 0
    ranked: list = field(default_factory=list)         # fundable options in rank order
    excluded: list = field(default_factory=list)       # [(Option, reason)]
    caps: dict = field(default_factory=dict)           # option key -> OptionCaps
    steps: list = field(default_factory=list)          # human-readable trace of the fill
    binding: dict = field(default_factory=dict)        # option key -> what stopped the fill
    forecasts: dict = field(default_factory=dict)      # option key -> forecast dict (block modes)
    mode: str = "standard"

    def allocated_keys(self) -> set:
        return {(a["ad_id"], a["scope_id"]) for a in self.allocations}

    def amount_for(self, key) -> int:
        return sum(a["amount"] for a in self.allocations if (a["ad_id"], a["scope_id"]) == key)


def option_caps(ds: Dataset, req: dict, opt: Option, cons: Constraints) -> OptionCaps:
    caps = OptionCaps()
    lim = V.limit_in_force(ds, opt.scope_id, opt.ad_id, req["as_of"])
    if lim is not None:
        caps.ad_cap = float(lim["max_spend_usd"])
        caps.ad_cap_source = lim["limit_id"]
    scope = ds.scopes.get(opt.scope_id, {})
    if scope.get("max_spend_usd") is not None:
        caps.scope_cap = float(scope["max_spend_usd"])
    extra = cons.extra_caps.get(opt.key)
    if extra is not None:
        caps.extra_cap = float(extra[0])
        caps.extra_cap_source = extra[1]
    return caps


def exclusion_reason(opt: Option, caps: OptionCaps, req: dict, cons: Constraints) -> str | None:
    """Why an option cannot be funded today (None = fundable)."""
    if opt.ad_source != "campaign":
        return "peer ad (benchmark only)"
    if opt.key in cons.excluded:
        return cons.excluded[opt.key]
    if opt.outcomes == 0:  # settled at zero (cost per outcome undefined), not missing or pending
        return "settled count of 0 qualifying outcomes at the cutoff"
    if opt.primary_status != V.CONFIRMED:
        return f"primary result {opt.primary_status} at the cutoff"
    if not opt.outcomes:
        return "no confirmed qualifying outcomes"
    bound = getattr(opt, "sec_bound", None)
    if opt.sec_status != V.CONFIRMED and not (bound and bound.get("fundable")):
        if bound:
            return (f"{req['secondary_metric']} {opt.sec_status}: the {bound['rule'].replace('_', '-')} rate "
                    f"{bound['rule_rate_pct']:g}% misses the {req['secondary_operator']} {req['secondary_limit_pct']}% limit")
        return f"{req['secondary_metric']} {opt.sec_status} at the cutoff"
    if not opt.meets_limit:
        return f"{req['secondary_metric']} {opt.sec_rate}% misses the {req['secondary_operator']} {req['secondary_limit_pct']}% limit"
    if req["objective"] == "net_value":
        if opt.net_value is None:
            return "no contribution value in force at the cutoff"
        if opt.net_value <= 0:
            return "observed net value is not positive"
    if caps.effective <= 0:
        if caps.extra_cap is not None and caps.extra_cap <= 0:
            return f"not allowed: {caps.extra_cap_source}"
        if caps.ad_cap is not None and caps.ad_cap <= 0:
            return f"zero spend cap ({caps.ad_cap_source})"
        return "zero scope spend cap"
    if caps.effective < 1:
        return "less than $1 of room under its cap"
    return None


def rank_key(opt: Option, objective: str):
    tie = (-(opt.outcomes or 0), id_num(opt.ad_id), id_num(opt.scope_id))
    if objective == "net_value":
        return (-(opt.net_value / opt.spend if opt.spend else INF),) + tie
    if objective == "max_confirmed_outcomes":
        return (-(opt.outcomes / opt.spend if opt.spend else INF),) + tie
    return ((opt.spend / opt.outcomes) if opt.outcomes else INF,) + tie


def projected_outcomes(opt: Option, amount: float) -> int:
    if not opt.spend or opt.outcomes is None:
        return 0
    return math.floor(amount * opt.outcomes / opt.spend + 1e-9)


def allocate(ds: Dataset, req: dict, options: list[Option], cons: Constraints | None = None) -> AllocationResult:
    cons = cons or Constraints()
    budget = float(req["budget_usd"] or 0)
    res = AllocationResult(budget=budget, mode=cons.mode)
    fundable = []
    for opt in options:
        caps = option_caps(ds, req, opt, cons)
        res.caps[opt.key] = caps
        reason = exclusion_reason(opt, caps, req, cons)
        if reason:
            res.excluded.append((opt, reason))
        else:
            fundable.append(opt)
    res.ranked = sorted(fundable, key=lambda o: rank_key(o, req["objective"]))

    if cons.mode in ("indivisible_block", "reservation") and cons.quotes:
        _allocate_blocks(req, res, cons)
    elif cons.mode == "menu" and cons.menu:
        from tools.menu import allocate_menu  # fixed, non-proratable booking options
        allocate_menu(req, res, cons)
    else:
        _allocate_standard(ds, req, res, cons)

    spent = sum(a["amount"] for a in res.allocations)
    unalloc = budget - spent
    res.unallocated = int(unalloc) if float(unalloc).is_integer() else round(unalloc, 2)
    return res


def _allocate_standard(ds: Dataset, req: dict, res: AllocationResult, cons: Constraints) -> None:
    remaining = res.budget
    scope_left: dict[str, float] = {}
    group_left = [g["amount"] for g in cons.groups]
    for opt in res.ranked:
        caps = res.caps[opt.key]
        if opt.scope_id not in scope_left:
            scope_left[opt.scope_id] = caps.scope_cap if caps.scope_cap is not None else INF
        limits = {
            "budget": remaining,
            "scope room": scope_left[opt.scope_id],
            "ad cap": caps.ad_cap if caps.ad_cap is not None else INF,
            "extra cap": caps.extra_cap if caps.extra_cap is not None else INF,
        }
        for gi, g in enumerate(cons.groups):
            if opt.key in g["members"]:
                limits[f"shared cap {g.get('name') or gi}"] = group_left[gi]
        bound_by = min(limits, key=limits.get)
        room = limits[bound_by]
        amount = int(math.floor(room + 1e-9)) if room != INF else None
        if amount is None:
            amount = int(math.floor(remaining + 1e-9))
        if amount >= 1:
            res.allocations.append({"ad_id": opt.ad_id, "scope_id": opt.scope_id, "amount": amount})
            remaining -= amount
            scope_left[opt.scope_id] -= amount
            for gi, g in enumerate(cons.groups):
                if opt.key in g["members"]:
                    group_left[gi] -= amount
            res.binding[opt.key] = bound_by
            res.steps.append(f"{opt.label}: +${amount} (stopped by {bound_by}); ${remaining:g} left")
        else:
            res.binding[opt.key] = bound_by
            res.steps.append(f"{opt.label}: no room ({bound_by} exhausted)")


def _allocate_blocks(req: dict, res: AllocationResult, cons: Constraints) -> None:
    remaining = res.budget
    max_n = cons.max_bookings or 1
    scope_left: dict[str, float] = {}
    group_left = [float(g["amount"]) for g in cons.groups]
    # Rank bookings by the client's stated objective: net value only when the objective is net value
    # (a reservation request with a cost-per-outcome objective is ranked on projected outcomes).
    use_net = req["objective"] == "net_value"
    candidates = []
    for opt in res.ranked:
        quote = cons.quotes.get(opt.key)
        if quote is None:
            continue
        amount, source = float(quote[0]), quote[1]
        caps = res.caps[opt.key]
        if opt.scope_id not in scope_left:
            scope_left[opt.scope_id] = caps.scope_cap if caps.scope_cap is not None else INF
        if caps.ad_cap is not None and amount > caps.ad_cap + 1e-9:
            res.steps.append(f"{opt.label}: quote ${amount:g} exceeds ad cap ${caps.ad_cap:g}; skipped")
            continue
        if caps.scope_cap is not None and amount > caps.scope_cap + 1e-9:
            res.steps.append(f"{opt.label}: quote ${amount:g} exceeds scope cap ${caps.scope_cap:g}; skipped")
            continue
        if caps.extra_cap is not None and amount > caps.extra_cap + 1e-9:
            res.steps.append(f"{opt.label}: quote ${amount:g} exceeds extra cap ${caps.extra_cap:g}; skipped")
            continue
        proj = projected_outcomes(opt, amount)
        fc = {"projected_outcomes": proj, "booking_usd": _num(amount), "status": "projected",
              "basis": f"floor({amount:g}*{opt.outcomes}/{opt.spend:g})"}
        if use_net:
            if opt.unit_value is None:  # no value per outcome in force: its net value is unknown
                res.steps.append(f"{opt.label}: no value per outcome in force, so its net value is unknown; not booked")
                continue
            incentive = opt.incentive or 0
            net = proj * (opt.unit_value - incentive) - amount
            fc["projected_net_value_usd"] = round(net, 2)
            fc["basis"] += f"; net = {proj}*({opt.unit_value:g}-{incentive:g})-{amount:g}"
            score = (net, -opt.cost_per_outcome if opt.cost_per_outcome else 0)
        else:
            score = (proj, -(opt.cost_per_outcome or INF))
        res.forecasts[opt.key] = fc
        candidates.append((score, opt, amount, source))
    # Also compute projected counts/net value for excluded quoted options (e.g. negative-net reservations)
    # so the narrative can quote exact projections when explaining why a quote was not booked.
    for opt, _reason in res.excluded:
        if opt.key in res.forecasts or opt.key not in cons.quotes:
            continue
        if not opt.spend or opt.outcomes is None:
            continue
        amount = float(cons.quotes[opt.key][0])
        proj = projected_outcomes(opt, amount)
        fc = {"projected_outcomes": proj, "booking_usd": _num(amount), "status": "projected",
              "basis": f"floor({amount:g}*{opt.outcomes}/{opt.spend:g})"}
        if use_net and opt.unit_value is not None:
            incentive = opt.incentive or 0
            net = proj * (opt.unit_value - incentive) - amount
            fc["projected_net_value_usd"] = round(net, 2)
            fc["basis"] += f"; net = {proj}*({opt.unit_value:g}-{incentive:g})-{amount:g}"
        res.forecasts[opt.key] = fc
    candidates.sort(key=lambda c: c[0], reverse=True)
    booked = 0
    for score, opt, amount, source in candidates:
        if booked >= max_n:
            break
        if use_net and score[0] <= 0:
            res.steps.append(f"{opt.label}: projected net value {score[0]:g} is not positive; not booked")
            continue
        if amount > remaining + 1e-9:
            res.steps.append(f"{opt.label}: quote ${amount:g} does not fit the ${remaining:g} left")
            continue
        if amount > scope_left[opt.scope_id] + 1e-9:
            res.steps.append(f"{opt.label}: quote ${amount:g} exceeds remaining scope room ${scope_left[opt.scope_id]:g}")
            continue
        blocked_group = next(
            (g.get("name") or str(gi) for gi, g in enumerate(cons.groups)
             if opt.key in g["members"] and amount > group_left[gi] + 1e-9),
            None,
        )
        if blocked_group is not None:
            res.steps.append(f"{opt.label}: quote ${amount:g} exceeds shared cap {blocked_group}; skipped")
            continue
        amt = int(amount) if float(amount).is_integer() else round(amount, 2)
        res.allocations.append({"ad_id": opt.ad_id, "scope_id": opt.scope_id, "amount": amt})
        remaining -= amount
        scope_left[opt.scope_id] -= amount
        for gi, g in enumerate(cons.groups):
            if opt.key in g["members"]:
                group_left[gi] -= amount
        booked += 1
        res.binding[opt.key] = "signed block"
        res.steps.append(f"{opt.label}: booked the complete ${amount:g} block ({source}); "
                         f"projected {res.forecasts[opt.key]['projected_outcomes']} outcomes")


def _num(x: float):
    return int(x) if float(x).is_integer() else round(x, 2)
