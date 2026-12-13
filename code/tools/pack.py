"""Evidence pack for the narrative LLM: every number it may quote, computed here (5.8b)."""
from __future__ import annotations

import math
import re
from fractions import Fraction

from data import visibility as V
from data.loader import id_num
from tools import evidence as E
from tools.metrics import Option


def _r(x, nd=2):
    return None if x is None else round(float(x), nd)


def funnel_counts(ds, req: dict, opt: Option) -> dict:
    """Latest visible count per event (funnel and outcome stages), summed over the option's deliveries.
    Authoritative (non-operational) rows win for an event; operational exports are used only when
    no authoritative row exists for that (delivery_id, event)."""
    totals: dict = {}
    for d in opt.deliveries:
        by_event: dict[str, list[dict]] = {}
        for r in ds.outcomes_by_delivery.get(d["delivery_id"], []):
            if V.visible(r["reported_on"], req["as_of"]):
                by_event.setdefault(r["event"], []).append(r)
        for ev, rows in by_event.items():
            auth = [r for r in rows if not V.is_operational_outcome(r)]
            r = max(auth or rows, key=lambda row: (row["reported_on"], id_num(row["report_id"])))
            if r["count"] is None:
                totals[ev] = "pending"
            elif totals.get(ev) != "pending":
                totals[ev] = totals.get(ev, 0) + int(r["count"])
    return totals


def event_shares(counts: dict) -> dict:
    """Share of each larger event count that reached each smaller one (funnel conversion), so the
    writer can quote "54.05% of order starts reached delivery" without doing arithmetic."""
    known = {e: c for e, c in counts.items() if isinstance(c, int) and c > 0}
    out = {}
    for a, ca in known.items():
        for b, cb in known.items():
            if a != b and cb <= ca:
                out[f"{b} / {a}"] = _r(100 * cb / ca)
    return out


def headroom(opt: Option, req: dict) -> dict:
    if opt.sec_status != V.CONFIRMED or not opt.sec_den:
        return {}
    op, lim, num, den = req["secondary_operator"], float(req["secondary_limit_pct"]), opt.sec_num, opt.sec_den
    out = {"rate_pct": opt.sec_rate, "counts": f"{num} of {den}"}
    if op.startswith("<"):
        tol = math.floor(Fraction(str(lim)) * den / 100)
        out["points_below_limit"] = _r(lim - 100 * num / den)
        if 100 * num / den > lim:  # failing options: the gap as the text states it, a positive number
            out["points_over_limit"] = _r(100 * num / den - lim)
        out["max_events_tolerated_in_cohort"] = int(tol)
        out["additional_events_before_fail"] = int(tol - num)
        out["rate_if_one_more_event_pct"] = _r(100 * (num + 1) / den)
        out["complement_rate_pct"] = _r(100 * (den - num) / den)
        out["complement_counts"] = f"{den - num} of {den}"
    else:
        need = math.ceil(Fraction(str(lim)) * den / 100)
        out["points_above_floor"] = _r(100 * num / den - lim)
        if 100 * num / den < lim:
            out["points_below_floor"] = _r(lim - 100 * num / den)
        out["min_passing_needed_in_cohort"] = int(need)
        out["failures_allowed_before_missing_floor"] = int(num - need)
        out["rate_if_one_fewer_pass_pct"] = _r(100 * (num - 1) / den)
    return out


def pending_info(req: dict, opt: Option) -> list[dict]:
    out = []
    for kind, reports in (("outcome", opt.outcome_reports), ("secondary", opt.secondary_reports)):
        for did, row, st in reports:
            if st == V.PENDING and row is not None:
                due = row.get("settles_on")
                out.append({"report_id": row["report_id"], "kind": kind, "delivery_id": did, "arrives_on": due,
                            "late_for_decision": bool(due and req.get("decision_deadline") and due > req["decision_deadline"])})
    return out


def option_row(ds, req: dict, opt: Option, alloc) -> dict:
    caps = alloc.caps.get(opt.key)
    funded = alloc.amount_for(opt.key)
    excl = next((r for o, r in alloc.excluded if o.key == opt.key), None)
    imps = sum(d["impressions"] or 0 for d in opt.deliveries)
    clicks = sum(d["clicks"] or 0 for d in opt.deliveries)
    inter = sum(d["interactions"] or 0 for d in opt.deliveries)
    row = {
        "option": opt.label, "ad_id": opt.ad_id, "scope_id": opt.scope_id, "region": E.region_of(ds, opt.scope_id),
        "deliveries": [d["delivery_id"] for d in opt.deliveries],
        "outcome_report_ids": [r["report_id"] for _d, r, _s in opt.outcome_reports if r],
        "secondary_report_ids": [r["report_id"] for _d, r, _s in opt.secondary_reports if r],
        "spend_usd": opt.spend, "qualifying_outcomes": opt.outcomes,
        "primary": {"value": opt.primary_value, "status": opt.primary_status},
        "secondary": {"rate_pct": opt.sec_rate, "numerator": opt.sec_num, "denominator": opt.sec_den,
                      "status": opt.sec_status, "meets_limit": opt.meets_limit},
        "funded_usd": funded, "fundable": excl is None, "excluded_because": excl,
        "ad_cap": caps.ad_cap if caps else None, "ad_cap_source": caps.ad_cap_source if caps else None,
        "scope_cap": caps.scope_cap if caps else None,
        "cap_room_after_allocation_usd": (_r(caps.effective - funded) if caps and caps.effective != float("inf") else None),
        "engagement": {"impressions": imps, "clicks": clicks, "ctr_pct": _r(100 * clicks / imps) if imps else None,
                       "interaction_rate_pct": _r(100 * inter / imps) if imps else None},
        "event_counts": (counts := funnel_counts(ds, req, opt)),
        "event_shares_pct": event_shares(counts),
        "secondary_headroom": headroom(opt, req),
        "pending": pending_info(req, opt),
        "outcome_count_status": ("settled_zero" if opt.outcomes == 0 else "settled" if opt.outcomes
                                 else "pending" if opt.primary_status == V.PENDING else "unavailable"),
    }
    if opt.sec_bound:  # client-stated counts for a pending audit: best and worst case, and what it can absorb
        row["secondary_bound"] = opt.sec_bound
    deck_n = counts.get("planning_deck_credited_outcomes")
    if isinstance(deck_n, int) and deck_n > 0 and opt.outcomes is not None:
        pct = _r(100 * opt.outcomes / deck_n)
        row["deck_credit_fact"] = (
            f"{opt.ad_id} in {row['region']}: planning deck credited {deck_n}; "
            f"{opt.outcomes} of those {deck_n} ({pct}%) are settled qualifying outcomes"
        )
    if opt.outcomes:
        row["cost_per_outcome_usd"] = _r(opt.spend / opt.outcomes)
        row["outcomes_per_100_usd"] = _r(100 * opt.outcomes / opt.spend) if opt.spend else None
    if opt.net_value is not None:
        row["net_value_usd"] = _r(opt.net_value)
        row["net_per_dollar"] = _r(opt.net_value / opt.spend) if opt.spend else None
        row["unit_value_usd"] = opt.unit_value
        row["incentive_usd"] = opt.incentive
        row["impact_if_one_outcome_reversed_usd"] = _r((opt.unit_value or 0) - (opt.incentive or 0))
    extra_sec = []
    op_reports = []
    for d in opt.deliveries:
        for r in V.extra_secondary_reports(ds, d["delivery_id"], req["secondary_metric"], req["as_of"]):
            rate = _r(100 * r["numerator"] / r["denominator"]) if r["numerator"] is not None and r["denominator"] else None
            extra_sec.append({"report_id": r["report_id"], "delivery_id": d["delivery_id"], "metric": r["metric"],
                              "numerator": r["numerator"], "denominator": r["denominator"], "rate_pct": rate,
                              "window_days": r["window_days"], "reported_on": r["reported_on"]})
        for r in V.operational_outcomes(ds, d["delivery_id"], req["success_event"], req["as_of"]):
            op_reports.append({"report_id": r["report_id"], "delivery_id": d["delivery_id"], "count": r["count"],
                               "reported_on": r["reported_on"], "note": r.get("measurement_definition")})
    if extra_sec:
        row["extra_secondary_metrics"] = extra_sec
    if op_reports:
        row["operational_dashboard_exports"] = op_reports
    fc = alloc.forecasts.get(opt.key)
    if fc:
        row["block_forecast"] = fc
    return {k: v for k, v in row.items() if v not in (None, [], {})}


def funded_totals(req: dict, options: list[Option], alloc) -> dict:
    keys = alloc.allocated_keys()
    fo = [o for o in options if o.key in keys]
    if not fo:
        return {}
    spend = sum(o.spend for o in fo)
    outc = sum(o.outcomes or 0 for o in fo)
    num = sum(o.sec_num or 0 for o in fo)
    den = sum(o.sec_den or 0 for o in fo)
    return {"options": [o.label for o in fo], "historical_spend_usd": _r(spend), "qualifying_outcomes": outc,
            "cost_per_outcome_usd": _r(spend / outc) if outc else None,
            "secondary_counts": f"{num} of {den}", "secondary_rate_pct": _r(100 * num / den) if den else None,
            "allocated_usd": sum(a["amount"] for a in alloc.allocations)}


_WINDOW_RE = re.compile(r"Reporting window (\d{4}-\d{2}-\d{2}) through (\d{4}-\d{2}-\d{2})", re.I)


def _reporting_window(reports: list[dict]) -> str | None:
    for r in reports:
        m = _WINDOW_RE.search(r.get("measurement_definition") or "")
        if m:
            return f"{m.group(1)}..{m.group(2)}"
    return None


def comparability(ds, req: dict, delivery: dict, options: list[Option]) -> dict:
    """Checklist for a referenced or peer delivery against the client's case."""
    if not delivery or delivery.get("error"):
        return {}
    out_reports = delivery.get("outcome_reports", [])
    events = [r["event"] for r in out_reports]
    same_event = any(r["event"] == req["success_event"] and r.get("status") == "confirmed" for r in out_reports)
    case_scope_ids = {s["scope_id"] for s in ds.scopes_by_case.get(req["case_id"], [])}
    defs = [r.get("measurement_definition") for r in out_reports if r.get("measurement_definition")]
    incomplete_window = any("incomplete" in d.lower() for d in defs)
    peer_window = _reporting_window(out_reports)
    client_reports = [
        r for o in options for d in o.deliveries
        for r in ds.outcomes_by_delivery.get(d["delivery_id"], [])
        if V.visible(r["reported_on"], req["as_of"])
    ]
    client_window = _reporting_window(client_reports)
    same_window = (peer_window == client_window) if (peer_window and client_window) else None
    case_aud = {ds.scopes[s]["audience"] for s in case_scope_ids if s in ds.scopes and ds.scopes[s].get("eligible") == 1}
    same_aud = delivery.get("audience") in case_aud
    if incomplete_window:
        usable = "not usable (incomplete reporting window)"
    elif same_event and same_aud and same_window is not False:
        usable = "outcome benchmark"
    elif delivery.get("ctr_pct") is not None and same_window is not False:
        usable = "engagement reference only"
    else:
        usable = "not usable"
    out = {
        "same_success_event": same_event,
        "events_reported": events,
        "measurement_definitions": defs,
        "in_case_scope": delivery.get("scope_id") in case_scope_ids,
        "scope_eligible": delivery.get("scope_eligible"),
        "same_audience_as_eligible_scopes": same_aud,
        "peer_ad": delivery.get("ad_source") == "peer",
        "incomplete_window": incomplete_window,
        "usable_as": usable,
    }
    if peer_window:
        out["reporting_window"] = peer_window
    if client_window:
        out["client_reporting_window"] = client_window
    if same_window is not None:
        out["same_reporting_window"] = same_window
    return out


def relevant_ads(ds, req: dict, options: list[Option], alloc, spec, comparisons: list[dict]) -> list[str]:
    ads = {a["ad_id"] for a in alloc.allocations}
    ads |= {o.ad_id for o in options}
    for c in comparisons:
        for arm in c.get("arms", []):
            for d in arm.get("deliveries", []):
                if d.get("ad_id"):
                    ads.add(d["ad_id"])
    if spec is not None:
        ads |= set(spec.referenced.ads)
        for did in spec.referenced.deliveries:
            d = ds.deliveries.get(did)
            if d:
                ads.add(d["ad_id"])
    ads |= set(re.findall(r"\bad_\d+\b", req["question"]))
    return sorted((a for a in ads if a in ds.ads), key=id_num)
