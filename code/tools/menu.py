"""Fixed-option / bundle menu allocation: exact subset search over non-proratable options.

Each menu item in cons.menu has:
  {"name": str,
   "parts": [{"key": (ad_id, scope_id), "amount": float,
              "outcomes": float|None, "sec_events": float|None, "sec_base": float|None}],
   "excludes": set[str],
   "max_count": int}

The menu's projected secondary counts replace historical secondary eligibility checks (items do
not need to appear in res.ranked), while per-key and per-scope spend caps, shared caps, and
explicit exclusions are still strictly enforced.
"""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from typing import Any

from data.loader import id_num
from tools.metrics import compare_rate

INF = float("inf")


def _num(x: float | int):
    f = float(x)
    return int(round(f)) if abs(f - round(f)) < 1e-9 else round(f, 2)


def _frac(x: float | int) -> Fraction:
    return Fraction(str(x))


def _meets_exact(events: float, base: float, operator: str, limit_pct: float) -> bool:
    if base <= 0:
        return False
    return compare_rate(_frac(events) * 100 / _frac(base), operator, limit_pct)


def _fmt_rate(events: float, base: float) -> str:
    if base <= 0:
        return "n/a"
    return f"{_num(events)}/{_num(base)} ({100.0 * events / base:.2f}%)"


def _option_economics(res) -> dict[tuple[str, str], tuple[float | None, float]]:
    """Map (ad_id, scope_id) -> (unit_value, incentive) from ranked and excluded options."""
    econ: dict[tuple[str, str], tuple[float | None, float]] = {}
    for opt in getattr(res, "ranked", []) or []:
        econ[opt.key] = (getattr(opt, "unit_value", None), float(getattr(opt, "incentive", 0.0) or 0.0))
    for item in getattr(res, "excluded", []) or []:
        opt = item[0] if isinstance(item, tuple) else item
        if hasattr(opt, "key") and opt.key not in econ:
            econ[opt.key] = (getattr(opt, "unit_value", None), float(getattr(opt, "incentive", 0.0) or 0.0))
    return econ


def _normalize_excludes(menu: list[dict]) -> list[set[str]]:
    """Make mutual exclusions symmetric across menu options."""
    names = [str(item["name"]) for item in menu]
    ex = [set(item.get("excludes") or ()) for item in menu]
    for i, ni in enumerate(names):
        for j, nj in enumerate(names):
            if i != j and (nj in ex[i] or ni in ex[j]):
                ex[i].add(nj)
                ex[j].add(ni)
    return ex


def _menu_option_usable(item: dict, res, cons, op: str, limit_pct: float, combined: bool) -> str | None:
    """Return rejection reason if a single menu option is unusable on its own, else None."""
    parts = item.get("parts") or []
    if not parts:
        return "no parts defined"
    max_count = int(item.get("max_count", 1) or 0)
    if max_count < 1:
        return "max_count < 1"
    tot_amt = 0.0
    ev_sum, base_sum = 0.0, 0.0
    for p in parts:
        key = tuple(p["key"])
        amt = float(p.get("amount") or 0.0)
        if amt <= 0:
            return f"{key[0]}@{key[1]} non-positive amount {amt:g}"
        if key not in res.caps:
            return f"{key[0]}@{key[1]} not in eligible case options"
        if key in cons.excluded:
            return f"{key[0]}@{key[1]} excluded ({cons.excluded[key]})"
        caps = res.caps[key]
        if caps.effective <= 0:
            return f"{key[0]}@{key[1]} zero cap"
        if amt > caps.effective + 1e-9:
            return f"{key[0]}@{key[1]} ${amt:g} exceeds cap ${caps.effective:g}"
        tot_amt += amt
        if p.get("sec_events") is not None and p.get("sec_base") is not None:
            ev_sum += float(p["sec_events"])
            base_sum += float(p["sec_base"])
    if tot_amt > res.budget + 1e-9:
        return f"cost ${tot_amt:g} exceeds budget ${res.budget:g}"
    if not combined and base_sum > 0 and limit_pct is not None:
        if not _meets_exact(ev_sum, base_sum, op, limit_pct):
            return f"projected secondary {_fmt_rate(ev_sum, base_sum)} misses {op} {limit_pct:g}%"
    return None


def _accumulate_selection(
    counts: list[int],
    menu: list[dict],
    objective: str,
    econ: dict[tuple[str, str], tuple[float | None, float]],
) -> dict[str, Any]:
    """Sum spend, outcomes, secondary counts, and net value across the chosen menu counts."""
    chosen_names = [menu[i]["name"] for i, c in enumerate(counts) for _ in range(c)]
    total_amount = total_outcomes = total_events = total_base = 0.0
    per_key_amt: dict[tuple[str, str], float] = defaultdict(float)
    per_scope_amt: dict[str, float] = defaultdict(float)
    per_scope_sec: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    per_key_proj: dict[tuple[str, str], dict[str, Any]] = {}
    net_exact = Fraction(0)
    missing_uv = False

    for i, c in enumerate(counts):
        if c <= 0:
            continue
        item = menu[i]
        name = str(item["name"])
        for p in item["parts"]:
            key = tuple(p["key"])
            amt = float(p["amount"]) * c
            outc = float(p["outcomes"]) * c if p.get("outcomes") is not None else 0.0
            ev = float(p["sec_events"]) * c if p.get("sec_events") is not None else None
            bs = float(p["sec_base"]) * c if p.get("sec_base") is not None else None

            total_amount += amt
            total_outcomes += outc
            per_key_amt[key] += amt
            per_scope_amt[key[1]] += amt
            if ev is not None and bs is not None:
                total_events += ev
                total_base += bs
                per_scope_sec[key[1]][0] += ev
                per_scope_sec[key[1]][1] += bs

            if objective == "net_value":
                uv, inc = econ.get(key, (None, 0.0))
                if uv is None:
                    missing_uv = True
                else:
                    net_exact += _frac(outc) * (_frac(uv) - _frac(inc))

            entry = per_key_proj.setdefault(
                key, {"outcomes": 0.0, "events": 0.0, "base": 0.0, "has_sec": False, "options": [], "amount": 0.0}
            )
            entry["outcomes"] += outc
            entry["amount"] += amt
            if ev is not None and bs is not None:
                entry["events"] += ev
                entry["base"] += bs
                entry["has_sec"] = True
            if name not in entry["options"]:
                entry["options"].append(name)

    if objective == "net_value":
        net_exact -= _frac(total_amount)

    info = {
        "label": " + ".join(chosen_names),
        "names": tuple(chosen_names),
        "count": sum(counts),
        "total_amount": total_amount,
        "total_outcomes": total_outcomes,
        "total_events": total_events,
        "total_base": total_base,
        "per_key_amt": dict(per_key_amt),
        "per_key_proj": per_key_proj,
        "per_scope_amt": dict(per_scope_amt),
        "per_scope_sec": {s: tuple(v) for s, v in per_scope_sec.items()},
        "net_exact": net_exact,
        "missing_uv": missing_uv,
    }
    return info


def _check_selection_feasible(
    info: dict[str, Any],
    res,
    cons,
    req: dict,
    combined: bool,
    scope_limit_pct: float | None,
) -> str | None:
    """Return a rejection reason if `info` violates any budget/cap/secondary constraint, else None."""
    label = info["label"]
    total_amount = info["total_amount"]
    if total_amount > res.budget + 1e-9:
        return f"{label}: rejected (spend ${total_amount:g} exceeds budget ${res.budget:g})"

    per_key_amt = info["per_key_amt"]
    for key, amt in per_key_amt.items():
        cap = res.caps[key].effective
        if amt > cap + 1e-9:
            return f"{label}: rejected ({key[0]}@{key[1]} ${amt:g} exceeds cap ${cap:g})"

    scope_caps: dict[str, float] = {}
    for key in per_key_amt:
        sc = res.caps[key].scope_cap
        if sc is not None:
            scope_caps[key[1]] = min(scope_caps.get(key[1], INF), sc)
    for sid, amt in info["per_scope_amt"].items():
        if sid in scope_caps and amt > scope_caps[sid] + 1e-9:
            return f"{label}: rejected (scope {sid} ${amt:g} exceeds scope cap ${scope_caps[sid]:g})"

    for gi, g in enumerate(getattr(cons, "groups", None) or []):
        g_spent = sum(amt for k, amt in per_key_amt.items() if k in g["members"])
        if g_spent > float(g["amount"]) + 1e-9:
            gname = g.get("name") or str(gi)
            return f"{label}: rejected (shared cap {gname} ${float(g['amount']):g} exceeded at ${g_spent:g})"

    op = req.get("secondary_operator") or "<="
    limit_pct = req.get("secondary_limit_pct")
    if combined and info["total_base"] > 0 and limit_pct is not None:
        if not _meets_exact(info["total_events"], info["total_base"], op, limit_pct):
            return (f"{label}: rejected (combined secondary "
                    f"{_fmt_rate(info['total_events'], info['total_base'])} misses {op} {limit_pct:g}%)")

    if scope_limit_pct is not None:
        for sid in sorted(info["per_scope_sec"], key=id_num):
            ev, bs = info["per_scope_sec"][sid]
            if bs > 0 and not _meets_exact(ev, bs, op, scope_limit_pct):
                return (f"{label}: rejected (scope {sid} secondary "
                        f"{_fmt_rate(ev, bs)} misses per-scope {op} {scope_limit_pct:g}%)")

    if req["objective"] == "net_value":
        if info["missing_uv"]:
            return f"{label}: rejected (missing unit value for net_value calculation)"
        if info["net_exact"] <= 0:
            return f"{label}: rejected (projected net value ${float(info['net_exact']):.2f} is not positive)"
    elif info["total_outcomes"] <= 0:
        return f"{label}: rejected (projected outcomes {_num(info['total_outcomes'])} <= 0)"
    return None


def _rank_selection(info: dict[str, Any], objective: str) -> tuple[tuple, str]:
    tot_amt_f = _frac(info["total_amount"])
    tot_out_f = _frac(info["total_outcomes"])
    if objective == "cost_per_outcome":
        cpo_f = tot_amt_f / tot_out_f
        return (cpo_f, -tot_out_f, tot_amt_f, info["count"], info["names"]), (
            f"${float(cpo_f):.2f}/outcome ({_num(info['total_outcomes'])} outcomes)"
        )
    if objective == "net_value":
        net_exact = info["net_exact"]
        return (-net_exact, tot_amt_f, info["count"], info["names"]), (
            f"net value ${float(net_exact):.2f} ({_num(info['total_outcomes'])} outcomes)"
        )
    return (-tot_out_f, tot_amt_f, info["count"], info["names"]), f"{_num(info['total_outcomes'])} outcomes"


def _evaluate_selection(
    counts: list[int],
    menu: list[dict],
    req: dict,
    res,
    cons,
    econ: dict[tuple[str, str], tuple[float | None, float]],
    combined: bool,
    scope_limit_pct: float | None,
) -> tuple[bool, str, dict[str, Any]]:
    """Check feasibility and compute objective metrics for a candidate multiplicity vector."""
    info = _accumulate_selection(counts, menu, req["objective"], econ)
    fail_msg = _check_selection_feasible(info, res, cons, req, combined, scope_limit_pct)
    if fail_msg:
        return False, fail_msg, info
    info["rank"], obj_txt = _rank_selection(info, req["objective"])
    sec_txt = f", secondary {_fmt_rate(info['total_events'], info['total_base'])}" if info["total_base"] > 0 else ""
    return True, f"{info['label']}: feasible (${_num(info['total_amount'])}, {obj_txt}{sec_txt})", info


def allocate_menu(req: dict, res, cons) -> None:
    """Solve a fixed-option / bundle menu allocation and populate res in place."""
    menu = list(getattr(cons, "menu", None) or [])
    if not menu:
        res.steps.append("chosen: none (empty menu)")
        return

    op = req.get("secondary_operator") or "<="
    limit_pct = req.get("secondary_limit_pct")
    combined = bool(getattr(cons, "menu_combined", False))
    scope_limit_pct = getattr(cons, "menu_scope_limit_pct", None)
    econ = _option_economics(res)
    sym_excludes = _normalize_excludes(menu)

    usable = []
    option_costs = []
    for i, item in enumerate(menu):
        reason = _menu_option_usable(item, res, cons, op, limit_pct, combined)
        if reason:
            res.steps.append(f"{item['name']}: unusable ({reason})")
            usable.append(False)
            option_costs.append(INF)
        else:
            usable.append(True)
            option_costs.append(sum(float(p["amount"]) for p in item["parts"]))

    n = len(menu)
    counts = [0] * n
    best: dict[str, Any] | None = None

    def _dfs(idx: int, spent: float) -> None:
        nonlocal best
        if idx == n:
            if not any(counts):
                return
            ok, msg, info = _evaluate_selection(counts, menu, req, res, cons, econ, combined, scope_limit_pct)
            res.steps.append(msg)
            if ok and (best is None or info["rank"] < best["rank"]):
                best = info
            return

        # Branch 0: skip option idx
        counts[idx] = 0
        _dfs(idx + 1, spent)

        if not usable[idx]:
            return
        # Check mutual exclusion against already-picked options
        name_i = str(menu[idx]["name"])
        for prev in range(idx):
            if counts[prev] > 0 and name_i in sym_excludes[prev]:
                return

        cost_i = option_costs[idx]
        max_c = int(menu[idx].get("max_count", 1) or 1)
        if cost_i > 0:
            max_by_budget = int((res.budget - spent + 1e-9) // cost_i)
            max_c = min(max_c, max_by_budget)
        for c in range(1, max_c + 1):
            counts[idx] = c
            _dfs(idx + 1, spent + c * cost_i)
        counts[idx] = 0

    _dfs(0, 0.0)

    if best is None:
        res.steps.append("chosen: none (no feasible menu option set)")
        res.unallocated = _num(res.budget)
        return

    for key in sorted(best["per_key_amt"], key=lambda k: (id_num(k[1]), id_num(k[0]))):
        amt = _num(best["per_key_amt"][key])
        res.allocations.append({"ad_id": key[0], "scope_id": key[1], "amount": amt})
        proj = best["per_key_proj"][key]
        opt_label = " + ".join(proj["options"])
        fc: dict[str, Any] = {
            "projected_outcomes": _num(proj["outcomes"]),
            "status": "projected",
            "menu_option": opt_label,
        }
        if proj["has_sec"] and proj["base"] > 0:
            fc["projected_secondary"] = f"{_num(proj['events'])}/{_num(proj['base'])}"
            fc["projected_secondary_rate_pct"] = round(100.0 * proj["events"] / proj["base"], 2)
        res.forecasts[key] = fc
        res.binding[key] = f"menu option {opt_label}"

    spent = sum(a["amount"] for a in res.allocations)
    unalloc = res.budget - spent
    res.unallocated = _num(unalloc)
    sec_summary = (
        f", secondary {_fmt_rate(best['total_events'], best['total_base'])}"
        if best["total_base"] > 0
        else ""
    )
    res.steps.append(
        f"chosen: {best['label']} (${_num(best['total_amount'])}, {_num(best['total_outcomes'])} outcomes{sec_summary})"
    )
