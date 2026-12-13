"""Hard checks on a finished row before it is written. Code wins over the LLM: any error in the
numbers is a bug or a bad narrative element, never something to "accept"."""
from __future__ import annotations

import re

from data import visibility as V
from data.loader import Dataset
from tools.allocate import AllocationResult
from tools.metrics import Option, metric_entry

_TS_RE = re.compile(r"(\d{1,2}):(\d{2}(?:\.\d+)?)")
# A reference that is only a timestamp or a window ("00:04-00:07.8"). Quoted on-screen text such
# as a pickup slot "11:10-11:15" is not a position in the video and is not checked.
_TS_WINDOW = re.compile(r"^\s*\d{1,2}:\d{2}(?:\.\d+)?(?:\s*[\u2013-]\s*\d{1,2}:\d{2}(?:\.\d+)?)?\s*$")


def ref_visible(ds: Dataset, req: dict, source_id: str) -> str | None:
    """None if the id exists and was visible at as_of, else the problem."""
    if not isinstance(source_id, str) or not source_id:
        return "empty source_id"
    as_of = req["as_of"]
    prefix = source_id.rsplit("_", 1)[0]
    if prefix == "case":
        return None if source_id == req["case_id"] else f"{source_id} is another case"
    if prefix == "ab-test":
        if source_id not in ds.ab_by_comparison:
            return f"unknown {source_id}"
        return None if V.visible_ab_rows(ds, source_id, as_of) else f"{source_id} reported after the cutoff"
    dated = {
        "delivery": (ds.deliveries, "delivery_date", "delivered"),
        "outcome-report": (ds.outcome_reports, "reported_on", "published"),
        "secondary-report": (ds.secondary_reports, "reported_on", "published"),
        "ad-limit": (ds.limits, "reported_on", "published"),
        "video-segment": (ds.segments, "reported_on", "reported"),
    }.get(prefix)
    if dated is not None:
        table, date_field, verb = dated
        r = table.get(source_id)
        if r is None:
            return f"unknown {source_id}"
        return None if V.visible(r[date_field], as_of) else f"{source_id} {verb} after the cutoff"
    static = {"scope": ds.scopes, "ad": ds.ads, "campaign": ds.briefs}.get(prefix)
    if static is not None:
        return None if source_id in static else f"unknown {source_id}"
    return f"unrecognized id {source_id}"


def stamp_seconds(text: str) -> list[float]:
    return [int(m.group(1)) * 60 + float(m.group(2)) for m in _TS_RE.finditer(text or "")]


def exceeded_timestamps(cr: dict, video_durations: dict | None) -> list[float]:
    """Timestamps (seconds) in `cr['reference']` beyond the ad's video duration (+0.5s tolerance)."""
    ad = cr.get("ad_variant_id")
    ref = cr.get("reference") or ""
    if not video_durations or ad not in video_durations or not _TS_WINDOW.match(ref):
        return []
    dur = video_durations[ad]
    return [sec for sec in stamp_seconds(ref) if dur and sec > dur + 0.5]


def _validate_allocations(ds: Dataset, req: dict, row: dict, alloc: AllocationResult, cons, errors: list[str]) -> None:
    budget = float(req["budget_usd"] or 0)
    fundable = {o.key for o in alloc.ranked}
    if getattr(alloc, "mode", None) == "menu" and getattr(cons, "menu", None):
        # Fixed menu (tools/menu.py): match the exact usability check (amount, cap, budget, and
        # per-item projected secondary limit) so unfeasible menu parts cannot pass validation.
        from tools.menu import _menu_option_usable
        op = req.get("secondary_operator") or "<="
        limit_pct = req.get("secondary_limit_pct")
        combined = bool(getattr(cons, "menu_combined", False))
        for item in cons.menu:
            if _menu_option_usable(item, alloc, cons, op, limit_pct, combined) is None:
                for pt in item.get("parts") or []:
                    key = tuple(pt.get("key") or ())
                    if len(key) == 2:
                        fundable.add(key)
    total = 0.0
    per_scope: dict[str, float] = {}
    per_opt: dict[tuple, float] = {}
    for a in row["allocations_json"]:
        ad, scope, amt = a.get("ad_variant_id"), (a.get("scope") or {}).get("scope_id"), a.get("allocation_usd")
        if not isinstance(amt, (int, float)) or isinstance(amt, bool) or amt < 1:
            errors.append(f"allocation {ad}@{scope}: amount {amt!r} must be a number >= 1")
            continue
        if not isinstance(amt, int) and not float(amt).is_integer():
            errors.append(f"allocation {ad}@{scope}: amount {amt!r} must be whole dollars")
        if (ad, scope) not in fundable:
            errors.append(f"allocation {ad}@{scope} is not a fundable option")
        per_opt[(ad, scope)] = per_opt.get((ad, scope), 0.0) + float(amt)
        total += float(amt)
        per_scope[scope] = per_scope.get(scope, 0.0) + float(amt)
    for key, amt in per_opt.items():
        caps = alloc.caps.get(key)
        if caps is not None and amt > caps.effective + 1e-9:
            errors.append(f"allocation {key[0]}@{key[1]} ${amt:g} exceeds its cap ${caps.effective:g}")
    for scope, amt in per_scope.items():
        cap = (ds.scopes.get(scope) or {}).get("max_spend_usd")
        if cap is not None and amt > float(cap) + 1e-9:
            errors.append(f"scope {scope} receives ${amt:g} above its ${cap:g} cap")
    for g in (getattr(cons, "groups", None) or []):
        spent = sum(amt for key, amt in per_opt.items() if key in g["members"])
        if spent > float(g["amount"]) + 1e-9:
            errors.append(f"shared cap {g.get('name')} ${g['amount']:g} exceeded (${spent:g})")
    if total > budget + 1e-9:
        errors.append(f"allocations total ${total:g} exceed the ${budget:g} budget")
    un = row.get("unallocated_budget_usd")
    if not isinstance(un, (int, float)) or abs(float(un) - (budget - total)) > 0.005:
        errors.append(f"unallocated_budget_usd {un!r} != budget - allocations ({budget - total:g})")


def _validate_metrics(req: dict, row: dict, options: list[Option], errors: list[str]) -> None:
    expected = {(o.ad_id, o.scope_id): metric_entry(o, req) for o in options}
    got = {(m.get("ad_variant_id"), (m.get("scope") or {}).get("scope_id")): m for m in row["decision_metrics_json"]}
    if set(expected) != set(got):
        errors.append("decision_metrics option set differs from the computed options")
        return
    for k, exp in expected.items():
        g = got[k]
        for part in ("primary", "secondary"):
            if (g.get(part) or {}).get("value") != exp[part]["value"] or (g.get(part) or {}).get("status") != exp[part]["status"]:
                errors.append(f"decision_metrics {k} {part} differs from the computed value")


def comparison_errors(ds: Dataset, req: dict, c: dict) -> list[str]:
    errors: list[str] = []
    status = c.get("status")
    for fld in ("arms", "varied", "held_fixed"):
        if not isinstance(c.get(fld), list) or not all(isinstance(x, str) for x in c.get(fld) or []):
            errors.append(f"comparison {fld} must be a list of strings")
    if status == "analyzed":
        cid = c.get("comparison_id")
        rows = V.visible_ab_rows(ds, cid, req["as_of"]) if cid else []
        if not rows:
            errors.append(f"analyzed comparison {cid!r} is not visible at the cutoff")
        else:
            arm_ids = {r["arm_id"] for r in rows}
            arms = c.get("arms") or []
            if not arms:
                errors.append(f"analyzed comparison {cid} lists no arms")
            bad = [a for a in arms if a not in arm_ids]
            if bad:
                errors.append(f"analyzed comparison {cid} names unknown arms {bad}")
        if not (c.get("finding") or "").strip():
            errors.append(f"analyzed comparison {cid} has no finding")
    elif status == "proposed":
        if c.get("comparison_id") is not None:
            errors.append("proposed comparison must have comparison_id null")
        if not (c.get("decision_rule") or "").strip():
            errors.append("proposed comparison has no decision_rule")
        for fld in ("estimated_cost_usd", "available_for_test_usd"):
            if fld in c and c[fld] is not None and not isinstance(c[fld], (int, float)):
                errors.append(f"proposed comparison {fld} must be a number")
        if "fits_budget" in c and c["fits_budget"] is not None and not isinstance(c["fits_budget"], bool):
            errors.append("fits_budget must be true/false")
    else:
        errors.append(f"comparison status {status!r} must be analyzed or proposed")
    return errors


def creative_errors(ds: Dataset, req: dict, cr: dict, video_durations: dict | None = None) -> list[str]:
    errors: list[str] = []
    ad = cr.get("ad_variant_id")
    if ad is not None and ad not in ds.ads:
        errors.append(f"creative recommendation names unknown ad {ad}")
    if not (cr.get("element") or "").strip() or not (cr.get("proposed_change") or "").strip():
        errors.append("creative recommendation needs element and proposed_change")
    sid = cr.get("source_id")
    problem = ref_visible(ds, req, sid) if sid else None
    if problem:
        errors.append(f"creative recommendation source: {problem}")
    for sec in exceeded_timestamps(cr, video_durations):
        errors.append(f"timestamp {sec:g}s is beyond the {video_durations[ad]:g}s video of {ad}")
    return errors


def _validate_comparisons(ds: Dataset, req: dict, row: dict, errors: list[str]) -> None:
    for c in row["comparisons_json"]:
        errors.extend(comparison_errors(ds, req, c))


def _validate_creatives(ds: Dataset, req: dict, row: dict, video_durations: dict | None, errors: list[str]) -> None:
    for cr in row["creative_recommendations_json"]:
        errors.extend(creative_errors(ds, req, cr, video_durations))


def validate_row(ds: Dataset, req: dict, row: dict, options: list[Option], alloc: AllocationResult,
                 video_durations: dict | None = None, cons=None) -> list[str]:
    errors: list[str] = []
    for col in ("allocations_json", "decision_metrics_json", "creative_recommendations_json",
                "comparisons_json", "evidence_refs_json"):
        val = row.get(col)
        if not isinstance(val, list) or any(not isinstance(x, dict) for x in val):
            errors.append(f"{col} must be a list of objects")
    if errors:
        return errors

    _validate_allocations(ds, req, row, alloc, cons, errors)
    _validate_metrics(req, row, options, errors)
    for e in row["evidence_refs_json"]:
        problem = ref_visible(ds, req, e.get("source_id"))
        if problem:
            errors.append(f"evidence ref: {problem}")
        if not (e.get("detail") or "").strip():
            errors.append(f"evidence ref {e.get('source_id')} has no detail")
    _validate_comparisons(ds, req, row, errors)
    _validate_creatives(ds, req, row, video_durations, errors)
    if not isinstance(row.get("rationale"), str) or not row["rationale"].strip():
        errors.append("rationale is empty")
    return errors
