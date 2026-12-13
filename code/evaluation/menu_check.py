"""Independent evaluator check for fixed-option / bundle menu bookings.

Recomputes all feasible menu selections directly from the dataset and trace spec (without
calling tools.menu) and verifies that row["allocations_json"] matches a feasible, optimal set.
"""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction

from data import visibility as V
from data.loader import id_num


def _frac(x: float | int) -> Fraction:
    return Fraction(str(x))


def _passes_rate(events: float, base: float, op: str, limit_pct: float) -> bool:
    if base <= 0:
        return False
    rate = _frac(events) * 100 / _frac(base)
    lim = _frac(limit_pct)
    if op == ">=":
        return rate >= lim
    if op == ">":
        return rate > lim
    if op == "<":
        return rate < lim
    return rate <= lim


def unit_economics(ds, req: dict, trace: dict, ad_id: str) -> tuple[float | None, float]:
    """(value per qualifying outcome, incentive per outcome) for one ad: the evaluator's single lookup,
    used by the net-value checks in main.py (R1, D4) and by the menu check (D5).

    Same contract as the pipeline (tools/metrics.build_option), recomputed from the request and the
    trace's spec:
    - value: the request's outcome_value_usd; otherwise the spec's unit value in force at as_of. An
      ad-specific value beats a general one; then the latest effective_on, then the latest
      limit-reported_on and limit id when the value comes from a limit row; a full tie keeps the last.
    - incentive: the request's incentive_cost_usd; otherwise the spec's incentive_per_outcome_usd;
      otherwise 0. It is 0 when the spec's value is already net of the incentive (before_incentive false).
    """
    spec = (trace.get("spec") or {}).get("parsed") or {}
    req_inc = req.get("incentive_cost_usd")
    spec_inc = spec.get("incentive_per_outcome_usd")
    inc = float(req_inc) if req_inc is not None else float(spec_inc) if spec_inc is not None else 0.0
    if req.get("outcome_value_usd") is not None:
        return float(req["outcome_value_usd"]), inc
    best_rank = best_val = None
    best_before = True
    for uv in spec.get("unit_values") or []:
        uv_ad = uv.get("ad_id") or None
        if uv_ad not in (None, ad_id):
            continue
        eff = uv.get("effective_on") or ""
        if eff and eff > req["as_of"]:
            continue
        src = uv.get("source") or ""
        lim = ds.limits.get(src) if src.startswith("ad-limit_") else None
        rank = (uv_ad == ad_id, eff, (lim or {}).get("reported_on") or "", id_num(src) if lim else -1)
        if best_rank is None or rank >= best_rank:
            best_rank, best_val, best_before = rank, uv.get("value_usd"), bool(uv.get("before_incentive", True))
    if best_val is None:
        return None, inc
    return float(best_val), (inc if best_before else 0.0)


def _normalize_row_allocs(row: dict) -> dict[tuple[str, str], float]:
    out: dict[tuple[str, str], float] = defaultdict(float)
    for a in row.get("allocations_json") or []:
        key = (a["ad_variant_id"], a["scope"]["scope_id"])
        out[key] += float(a["allocation_usd"])
    return {k: v for k, v in out.items() if abs(v) > 1e-9}


def _allocs_match(a: dict[tuple[str, str], float], b: dict[tuple[str, str], float]) -> bool:
    if set(a.keys()) != set(b.keys()):
        return False
    return all(abs(a[k] - b[k]) < 0.005 for k in a)


def check_menu(ds, req: dict, trace: dict, row: dict) -> list[str]:
    """Independently verify menu-mode allocations against all feasible selections and the optimum."""
    booking = ((trace.get("spec") or {}).get("parsed") or {}).get("booking") or {}
    if booking.get("mode") != "menu":
        return []

    raw_menu = booking.get("menu") or []
    actual = _normalize_row_allocs(row)
    if not raw_menu:
        return ["D5 menu booking mode has no menu options but budget was allocated"] if actual else []

    as_of = req["as_of"]
    budget = float(req.get("budget_usd") or 0.0)
    objective = req["objective"]
    op = req.get("secondary_operator") or "<="
    limit_pct = req.get("secondary_limit_pct")
    combined = bool(booking.get("menu_combined_secondary", False))
    scope_limit_pct = booking.get("menu_scope_limit_pct")

    # Eligible scopes & valid visible (ad, scope) options from raw dataset
    eligible_scopes = {
        s["scope_id"]: s
        for s in ds.scopes_by_case.get(req["case_id"], [])
        if s.get("eligible") == 1
    }
    visible_keys: set[tuple[str, str]] = set()
    for sid in eligible_scopes:
        for d in V.visible_deliveries(ds, sid, as_of):
            visible_keys.add((d["ad_id"], sid))

    cons = trace.get("constraints") or {}
    excluded_keys: set[tuple[str, str]] = set()
    for ex in cons.get("excluded") or []:
        opt_lbl = ex.get("option") if isinstance(ex, dict) else None
        if opt_lbl and "@" in opt_lbl:
            a, s = opt_lbl.split("@", 1)
            excluded_keys.add((a, s))
    for g in cons.get("gates") or []:
        if isinstance(g, dict) and g.get("compliant") != "true" and g.get("ad_id") and g.get("scope_id"):
            excluded_keys.add((g["ad_id"], g["scope_id"]))

    shared_groups = []
    for g in cons.get("groups") or []:
        members = {tuple(x.split("@", 1)) for x in g.get("members", []) if "@" in x}
        if members:
            shared_groups.append((members, float(g["amount"])))

    # Normalize menu items & symmetric exclusions
    items = []
    for raw in raw_menu:
        parts = []
        for p in raw.get("parts") or []:
            ad_id = p.get("ad_id")
            scope_id = p.get("scope_id")
            amt = p.get("amount_usd")
            if amt is None:
                amt = p.get("amount")
            outc = p.get("projected_outcomes")
            if outc is None:
                outc = p.get("outcomes")
            ev = p.get("projected_secondary_events")
            if ev is None:
                ev = p.get("sec_events")
            bs = p.get("projected_secondary_base")
            if bs is None:
                bs = p.get("sec_base")
            parts.append({
                "key": (ad_id, scope_id),
                "amount": float(amt) if amt is not None else 0.0,
                "outcomes": float(outc) if outc is not None else 0.0,
                "events": float(ev) if ev is not None else None,
                "base": float(bs) if bs is not None else None,
            })
        items.append({
            "name": str(raw.get("name") or ""),
            "parts": parts,
            "excludes": set(raw.get("excludes") or ()),
            "max_count": int(raw.get("max_count", 1) or 1),
        })

    for i in range(len(items)):
        for j in range(len(items)):
            if i != j and (items[j]["name"] in items[i]["excludes"] or items[i]["name"] in items[j]["excludes"]):
                items[i]["excludes"].add(items[j]["name"])
                items[j]["excludes"].add(items[i]["name"])

    def key_cap(key: tuple[str, str]) -> tuple[float, float | None]:
        ad_id, sid = key
        lim = V.limit_in_force(ds, sid, ad_id, as_of)
        ad_cap = float(lim["max_spend_usd"]) if lim is not None else float("inf")
        sc = eligible_scopes.get(sid, {}).get("max_spend_usd")
        scope_cap = float(sc) if sc is not None else None
        eff = min(ad_cap, scope_cap) if scope_cap is not None else ad_cap
        return eff, scope_cap

    # Pre-check per-item usability
    usable = []
    item_costs = []
    for it in items:
        ok = bool(it["parts"]) and it["max_count"] >= 1
        cost = 0.0
        ev_s, bs_s = 0.0, 0.0
        for p in it["parts"]:
            k = p["key"]
            if p["amount"] <= 0 or k not in visible_keys or k in excluded_keys:
                ok = False
                break
            eff, _ = key_cap(k)
            if eff <= 0 or p["amount"] > eff + 1e-9:
                ok = False
                break
            cost += p["amount"]
            if p["events"] is not None and p["base"] is not None:
                ev_s += p["events"]
                bs_s += p["base"]
        if ok and cost > budget + 1e-9:
            ok = False
        if ok and not combined and bs_s > 0 and limit_pct is not None:
            if not _passes_rate(ev_s, bs_s, op, limit_pct):
                ok = False
        usable.append(ok)
        item_costs.append(cost if ok else float("inf"))

    # Enumerate all feasible non-empty combinations independently
    feasible: list[dict] = []
    n = len(items)
    counts = [0] * n

    def _search(idx: int, spent: float) -> None:
        if idx == n:
            if not any(counts):
                return
            per_key: dict[tuple[str, str], float] = defaultdict(float)
            per_scope: dict[str, float] = defaultdict(float)
            per_scope_sec: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
            tot_amt, tot_out, tot_ev, tot_bs = 0.0, 0.0, 0.0, 0.0
            net_val = Fraction(0)
            names = []
            for i, c in enumerate(counts):
                if c <= 0:
                    continue
                names.extend([items[i]["name"]] * c)
                for p in items[i]["parts"]:
                    k = p["key"]
                    amt = p["amount"] * c
                    outc = p["outcomes"] * c
                    tot_amt += amt
                    tot_out += outc
                    per_key[k] += amt
                    per_scope[k[1]] += amt
                    if p["events"] is not None and p["base"] is not None:
                        tot_ev += p["events"] * c
                        tot_bs += p["base"] * c
                        per_scope_sec[k[1]][0] += p["events"] * c
                        per_scope_sec[k[1]][1] += p["base"] * c
                    if objective == "net_value":
                        uv, inc = unit_economics(ds, req, trace, k[0])
                        if uv is None:
                            return
                        net_val += _frac(outc) * (_frac(uv) - _frac(inc))
            if objective == "net_value":
                net_val -= _frac(tot_amt)
            if tot_amt > budget + 1e-9:
                return
            for k, amt in per_key.items():
                eff, _ = key_cap(k)
                if amt > eff + 1e-9:
                    return
            for sid, amt in per_scope.items():
                sc = eligible_scopes.get(sid, {}).get("max_spend_usd")
                if sc is not None and amt > float(sc) + 1e-9:
                    return
            for members, g_cap in shared_groups:
                if sum(amt for k, amt in per_key.items() if k in members) > g_cap + 1e-9:
                    return
            if combined and tot_bs > 0 and limit_pct is not None:
                if not _passes_rate(tot_ev, tot_bs, op, limit_pct):
                    return
            if scope_limit_pct is not None:
                for ev, bs in per_scope_sec.values():
                    if bs > 0 and not _passes_rate(ev, bs, op, scope_limit_pct):
                        return
            if objective == "net_value":
                if net_val <= 0:
                    return
                obj_key = (-net_val,)
                obj_desc = f"net_value=${float(net_val):.2f}"
            elif objective == "cost_per_outcome":
                if tot_out <= 0:
                    return
                cpo = _frac(tot_amt) / _frac(tot_out)
                obj_key = (cpo, -_frac(tot_out))
                obj_desc = f"cpo=${float(cpo):.2f}, outcomes={tot_out:g}"
            else:
                if tot_out <= 0:
                    return
                obj_key = (-_frac(tot_out),)
                obj_desc = f"outcomes={tot_out:g}"
            feasible.append({
                "names": " + ".join(names),
                "allocs": dict(per_key),
                "obj_key": obj_key,
                "obj_desc": obj_desc,
                "full_rank": obj_key + (_frac(tot_amt), sum(counts), tuple(names)),
            })
            return

        counts[idx] = 0
        _search(idx + 1, spent)
        if not usable[idx]:
            return
        name_i = items[idx]["name"]
        for prev in range(idx):
            if counts[prev] > 0 and name_i in items[prev]["excludes"]:
                return
        cost_i = item_costs[idx]
        max_c = items[idx]["max_count"]
        if cost_i > 0:
            max_c = min(max_c, int((budget - spent + 1e-9) // cost_i))
        for c in range(1, max_c + 1):
            counts[idx] = c
            _search(idx + 1, spent + c * cost_i)
        counts[idx] = 0

    _search(0, 0.0)

    if not feasible:
        if actual:
            return [f"D5 menu has no feasible selection but allocated {actual}"]
        return []

    best = min(feasible, key=lambda x: x["full_rank"])
    matches = [f for f in feasible if _allocs_match(f["allocs"], actual)]
    if not matches:
        return [
            f"D5 menu allocations {actual} do not match any feasible menu selection "
            f"(optimal: {best['names']} -> {best['allocs']})"
        ]

    best_match = min(matches, key=lambda x: x["full_rank"])
    if best_match["obj_key"] > best["obj_key"]:
        return [
            f"D5 menu selection {best_match['names']} ({best_match['obj_desc']}) "
            f"is suboptimal vs {best['names']} ({best['obj_desc']})"
        ]
    return []
