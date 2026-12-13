"""The as_of cutoff: which records could the analyst see on the decision date?

Rules (checked against the 270 metric rows of the 37 worked samples):
- delivery visible if delivery_date <= as_of
- outcome / secondary report visible if reported_on <= as_of; per (delivery, event|metric)
  the latest visible snapshot wins (max reported_on, then numeric id)
- null count / numerator -> pending; no visible report -> unavailable; denominator 0 -> unavailable
- spend limit in force if effective_on <= as_of and reported_on <= as_of; latest per (scope, ad) wins
- a limit published by as_of but effective later is a known *future* term (cite, never apply)
- A/B rows and video segments visible if reported_on <= as_of
"""
from __future__ import annotations

from data.loader import Dataset, id_num

CONFIRMED = "confirmed"
PENDING = "pending"
UNAVAILABLE = "unavailable"


def visible(date_value: str | None, as_of: str) -> bool:
    return bool(date_value) and str(date_value) <= as_of


def is_operational_outcome(row: dict) -> bool:
    """True for non-authoritative operational dashboard exports / placeholders that must not
    override a signed qualifying outcome reconciliation."""
    md = (row.get("measurement_definition") or "").lower()
    return "operational dashboard export" in md or "dashboard placeholder" in md


def visible_deliveries(ds: Dataset, scope_id: str, as_of: str) -> list[dict]:
    return [d for d in ds.deliveries_by_scope.get(scope_id, []) if visible(d["delivery_date"], as_of)]


def _latest(rows: list[dict], id_field: str) -> dict | None:
    if not rows:
        return None
    return max(rows, key=lambda r: (r["reported_on"], id_num(r[id_field])))


def latest_outcome(ds: Dataset, delivery_id: str, event: str, as_of: str) -> tuple[dict | None, str]:
    rows = [r for r in ds.outcomes_by_delivery.get(delivery_id, [])
            if r["event"] == event and visible(r["reported_on"], as_of)]
    authoritative = [r for r in rows if not is_operational_outcome(r)]
    row = _latest(authoritative or rows, "report_id")
    if row is None:
        return None, UNAVAILABLE
    if row["count"] is None:
        return row, PENDING
    return row, CONFIRMED


def operational_outcomes(ds: Dataset, delivery_id: str, event: str, as_of: str) -> list[dict]:
    """Visible operational dashboard exports for (delivery, event): informational context only."""
    return sorted(
        [r for r in ds.outcomes_by_delivery.get(delivery_id, [])
         if r["event"] == event and visible(r["reported_on"], as_of) and is_operational_outcome(r)],
        key=lambda r: (r["reported_on"], id_num(r["report_id"])),
    )


def aggregate_status(statuses: list[str], valid: bool = True) -> str:
    """Pool delivery statuses: confirmed only when every delivery is confirmed (and valid),
    pending if any is pending, else unavailable."""
    if statuses and all(s == CONFIRMED for s in statuses) and valid:
        return CONFIRMED
    if any(s == PENDING for s in statuses):
        return PENDING
    return UNAVAILABLE


def extra_secondary_reports(ds: Dataset, delivery_id: str, exclude_metric: str | None, as_of: str) -> list[dict]:
    """Latest visible snapshot for every secondary metric on `delivery_id` other than `exclude_metric`."""
    by_metric: dict[str, list[dict]] = {}
    for r in ds.secondary_by_delivery.get(delivery_id, []):
        if (exclude_metric is None or r["metric"] != exclude_metric) and visible(r["reported_on"], as_of):
            by_metric.setdefault(r["metric"], []).append(r)
    out = []
    for metric in sorted(by_metric):
        row = _latest(by_metric[metric], "report_id")
        if row is not None:
            out.append(row)
    return out


def latest_secondary(ds: Dataset, delivery_id: str, metric: str, as_of: str) -> tuple[dict | None, str]:
    rows = [r for r in ds.secondary_by_delivery.get(delivery_id, [])
            if r["metric"] == metric and visible(r["reported_on"], as_of)]
    row = _latest(rows, "report_id")
    if row is None:
        return None, UNAVAILABLE
    if row["numerator"] is None:
        return row, PENDING
    if not row["denominator"]:
        return row, UNAVAILABLE
    return row, CONFIRMED


def hidden_reports_after(ds: Dataset, delivery_id: str, key: str, as_of: str, kind: str) -> list[dict]:
    """Reports for the same delivery and event/metric published after as_of (never used, only noted)."""
    if kind == "outcome":
        rows = [r for r in ds.outcomes_by_delivery.get(delivery_id, []) if r["event"] == key]
    else:
        rows = [r for r in ds.secondary_by_delivery.get(delivery_id, []) if r["metric"] == key]
    return sorted([r for r in rows if not visible(r["reported_on"], as_of)],
                  key=lambda r: (r["reported_on"], id_num(r["report_id"])))


def limit_rows_for(ds: Dataset, scope_id: str, ad_id: str | None = None) -> list[dict]:
    rows = ds.limits_by_scope.get(scope_id, [])
    if ad_id is None:
        return list(rows)
    return [r for r in rows if r["ad_id"] == ad_id]


def limit_in_force(ds: Dataset, scope_id: str, ad_id: str, as_of: str) -> dict | None:
    rows = [r for r in limit_rows_for(ds, scope_id, ad_id)
            if visible(r["effective_on"], as_of) and visible(r["reported_on"], as_of)]
    if not rows:
        return None
    return max(rows, key=lambda r: (r["effective_on"], r["reported_on"], id_num(r["limit_id"])))


def is_superseded_limit(ds: Dataset, lim: dict | None, as_of: str) -> bool:
    """True when an effective limit has been replaced by a newer limit in force at `as_of`."""
    if lim is None or not visible(lim["effective_on"], as_of):
        return False
    cur = limit_in_force(ds, lim["scope_id"], lim["ad_id"], as_of)
    return cur is not None and cur["limit_id"] != lim["limit_id"]


def active_limit(ds: Dataset, limit_id: str | None, as_of: str) -> dict | None:
    """Return the limit row iff `limit_id` exists, is visible, effective, and currently in force."""
    if not limit_id:
        return None
    lim = ds.limits.get(limit_id)
    if lim is None or not visible(lim["reported_on"], as_of) or not visible(lim["effective_on"], as_of):
        return None
    # A visible, effective limit is itself a candidate of limit_in_force, so it is in force unless superseded.
    return None if is_superseded_limit(ds, lim, as_of) else lim


def future_limits(ds: Dataset, scope_id: str, ad_id: str, as_of: str) -> list[dict]:
    """Published by as_of but effective later: known future terms, never applied today."""
    return [r for r in limit_rows_for(ds, scope_id, ad_id)
            if visible(r["reported_on"], as_of) and not visible(r["effective_on"], as_of)]


def superseded_limits(ds: Dataset, scope_id: str, ad_id: str, as_of: str) -> list[dict]:
    current = limit_in_force(ds, scope_id, ad_id, as_of)
    if current is None:
        return []
    return [r for r in limit_rows_for(ds, scope_id, ad_id)
            if r["limit_id"] != current["limit_id"]
            and visible(r["effective_on"], as_of) and visible(r["reported_on"], as_of)]


def visible_ab_rows(ds: Dataset, comparison_id: str, as_of: str) -> list[dict]:
    return [r for r in ds.ab_by_comparison.get(comparison_id, []) if visible(r["reported_on"], as_of)]


def visible_segments(ds: Dataset, delivery_id: str, as_of: str) -> list[dict]:
    return [r for r in ds.segments_by_delivery.get(delivery_id, []) if visible(r["reported_on"], as_of)]
