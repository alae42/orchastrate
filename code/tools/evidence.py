"""Evidence citations (evidence_refs_json) built from templates that mirror the worked samples,
plus small formatting helpers shared by the rationale and the evidence pack."""
from __future__ import annotations

import datetime as dt

from data import visibility as V
from data.loader import Dataset, id_num
from tools.metrics import Option

_THE_REGIONS = {"Northeast", "Midwest", "West Coast", "East Coast", "Southeast", "Southwest",
                "Northwest", "Pacific Northwest", "Mid-Atlantic", "South", "Gulf Coast"}
_MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_date(iso: str | None) -> str:
    if not iso:
        return "an unknown date"
    try:
        d = dt.date.fromisoformat(str(iso)[:10])
    except ValueError:
        return str(iso)
    return f"{_MONTHS[d.month - 1]} {d.day}"


def days_between(a: str, b: str) -> int:
    return (dt.date.fromisoformat(b[:10]) - dt.date.fromisoformat(a[:10])).days


def fmt_money(x: float | int | None) -> str:
    if x is None:
        return "n/a"
    x = float(x)
    if x.is_integer():
        return f"${int(x):,}"
    return f"${x:,.2f}"


def fmt_num(x: float | int | None) -> str:
    if x is None:
        return "n/a"
    x = float(x)
    if x.is_integer():
        return f"{int(x):,}"
    return f"{x:,.2f}"


def fmt_pct(x: float | None) -> str:
    if x is None:
        return "n/a"
    return f"{float(x):g}%"


def region_of(ds: Dataset, scope_id: str) -> str:
    return (ds.scopes.get(scope_id) or {}).get("region") or scope_id


def region_phrase(ds: Dataset, scope_id: str) -> str:
    region = region_of(ds, scope_id)
    return f"the {region}" if region in _THE_REGIONS else region


def words(identifier: str | None) -> str:
    return (identifier or "").replace("_", " ").strip()


def metric_words(metric: str) -> str:
    w = words(metric)
    return w[:1].upper() + w[1:]


OBJECTIVE_PHRASE = {
    "cost_per_outcome": "Lower cost per {event}.",
    "net_value": "Maximize net value from {event}.",
    "max_confirmed_outcomes": "Maximize confirmed results for {event}.",
}


def case_detail(req: dict) -> str:
    phrase = OBJECTIVE_PHRASE.get(req["objective"], "Optimize {event}.").format(event=words(req["success_event"]))
    return (f"{phrase} The budget is {fmt_money(req['budget_usd'])} and the evidence cutoff is "
            f"{fmt_date(req['as_of'])}. The {words(req['secondary_metric'])} must stay "
            f"{'at or above' if req['secondary_operator'].startswith('>') else 'at or below'} "
            f"{fmt_pct(req['secondary_limit_pct'])}.")


def scope_detail(ds: Dataset, scope_id: str) -> str:
    sc = ds.scopes.get(scope_id) or {}
    cap = sc.get("max_spend_usd")
    eligible = sc.get("eligible")
    head = "Eligible placement" if eligible == 1 else ("Ineligible placement" if eligible == 0 else "Peer placement")
    cap_txt = f"Spend cap {fmt_money(cap)}." if cap is not None else "No scope spend cap."
    aud = sc.get("audience")
    aud_txt = f" Audience: {aud}." if aud and eligible != 1 else ""
    return f"{head} in {region_phrase(ds, scope_id)}. {cap_txt}{aud_txt}"


def pending_note(settles_on: str | None, deadline: str | None) -> str:
    if not settles_on:
        return "is pending."
    note = f"is pending. Expected {fmt_date(settles_on)}"
    if deadline and settles_on > deadline:
        note += f", after the {fmt_date(deadline)} decision deadline"
    return note + "."


def outcome_detail(ds: Dataset, req: dict, opt: Option, row: dict | None, status: str) -> str:
    where = region_of(ds, opt.scope_id)
    if row is None:
        return f"No visible qualifying outcome report for {opt.ad_id} in {where} at the cutoff."
    if status == V.PENDING:
        return f"{where} qualifying outcome report for {opt.ad_id} " + pending_note(row.get("settles_on"), req.get("decision_deadline"))
    return f"{where} qualifying outcome report for {opt.ad_id}: {row['count']} confirmed."


def secondary_detail(req: dict, row: dict | None, status: str) -> str:
    name = metric_words(req["secondary_metric"])
    if row is None:
        return f"{name} has no visible report at the cutoff."
    if status == V.PENDING:
        return f"{name} " + pending_note(row.get("settles_on"), req.get("decision_deadline"))
    if status == V.UNAVAILABLE:
        return f"{name} has no usable denominator at the cutoff."
    days = row.get("window_days")
    window = f" over {days} days" if days else ""
    return f"{name} was {row['numerator']} of {row['denominator']}{window}."


def limit_detail(ds: Dataset, req: dict, row: dict) -> str:
    reason = (row.get("reason") or "").strip()
    cap = row.get("max_spend_usd")
    where = region_of(ds, row["scope_id"])
    future = row.get("effective_on") and row["effective_on"] > req["as_of"]
    tail = f"{fmt_money(cap)} cap for {row['ad_id']} in {where}"
    if future:
        tail += f", effective {fmt_date(row['effective_on'])} (after the cutoff)"
    return f"{reason} ({tail})." if reason else f"{tail[0].upper()}{tail[1:]}."


def delivery_detail(ds: Dataset, delivery_id: str, short: bool = False) -> str:
    d = ds.deliveries.get(delivery_id)
    if not d:
        return f"{delivery_id} not found."
    where = region_phrase(ds, d["scope_id"])
    when = fmt_date(d["delivery_date"])
    if short:
        return f"{d['ad_id']} ran in {where} on {when} and spent {fmt_money(d['spend_usd'])}."
    return (f"{d['ad_id']} ran in {where} on {when}. {fmt_money(d['spend_usd'])} spent, "
            f"{fmt_num(d['impressions'])} impressions, {fmt_num(d['clicks'])} clicks.")


def ad_detail(ds: Dataset, ad_id: str) -> str:
    ad = ds.ads.get(ad_id) or {}
    copy = " ".join((ad.get("ad_copy") or "").split())
    if len(copy) > 160:
        copy = copy[:157].rstrip() + "..."
    kind = "Peer ad" if ad.get("ad_source") == "peer" else "Ad"
    brand = ad.get("brand") or ""
    media = ad.get("media_paths") or []
    media_txt = f"; {len(media)} media file(s)" if media else "; text only"
    return f"{kind} {ad_id} ({brand}{media_txt}). Copy: “{copy}” CTA: {ad.get('cta') or 'none'}."


class RefBuilder:
    """Collects evidence refs in a stable order without duplicates."""

    def __init__(self) -> None:
        self.items: list[dict] = []
        self._seen: set[str] = set()

    def add(self, source_id: str | None, detail: str) -> None:
        if not source_id or source_id in self._seen:
            return
        self._seen.add(source_id)
        self.items.append({"source_id": source_id, "detail": detail})

    def has(self, source_id: str) -> bool:
        return source_id in self._seen


def build_refs(ds: Dataset, req: dict, options: list[Option], alloc, extra: list[dict] | None = None) -> list[dict]:
    """Citations for the case, every metric row's reports, the limits that matter, funded deliveries,
    and any extra ids the narrative used (extra = [{"source_id", "detail"}])."""
    rb = RefBuilder()
    rb.add(req["case_id"], case_detail(req))
    funded = alloc.allocated_keys() if alloc is not None else set()
    for opt in options:
        if not rb.has(opt.scope_id):
            rb.add(opt.scope_id, scope_detail(ds, opt.scope_id))
        for _did, row, st in opt.outcome_reports:
            if row is not None:
                rb.add(row["report_id"], outcome_detail(ds, req, opt, row, st))
        for _did, row, st in opt.secondary_reports:
            if row is not None:
                rb.add(row["report_id"], secondary_detail(req, row, st))
        passes = opt.primary_status == V.CONFIRMED and opt.meets_limit
        if opt.key in funded or passes:
            lim = V.limit_in_force(ds, opt.scope_id, opt.ad_id, req["as_of"])
            if lim is not None:
                rb.add(lim["limit_id"], limit_detail(ds, req, lim))
    for opt in options:
        if opt.key in funded:
            for d in opt.deliveries:
                rb.add(d["delivery_id"], delivery_detail(ds, d["delivery_id"], short=True))
    for item in extra or []:
        sid = item.get("source_id")
        if not sid or rb.has(sid):
            continue
        detail = item.get("detail") or default_detail(ds, req, sid)
        rb.add(sid, detail)
    return rb.items


def default_detail(ds: Dataset, req: dict, source_id: str) -> str:
    prefix = source_id.rsplit("_", 1)[0]
    if prefix == "delivery":
        return delivery_detail(ds, source_id)
    if prefix == "ad":
        return ad_detail(ds, source_id)
    if prefix == "scope":
        return scope_detail(ds, source_id)
    if prefix == "ad-limit" and source_id in ds.limits:
        return limit_detail(ds, req, ds.limits[source_id])
    if prefix == "video-segment" and source_id in ds.segments:
        s = ds.segments[source_id]
        return (f"{ms_range(s['segment_start_ms'], s['segment_end_ms'])}: {s['playbacks_at_start']} playbacks at start, "
                f"{s['playbacks_at_end']} at end, {s['cta_clicks']} CTA clicks.")
    if prefix == "ab-test":
        return f"Completed comparison {source_id}."
    if prefix == "outcome-report" and source_id in ds.outcome_reports:
        r = ds.outcome_reports[source_id]
        return f"{words(r['event'])}: {r['count'] if r['count'] is not None else 'pending'} for {r['delivery_id']}."
    if prefix == "secondary-report" and source_id in ds.secondary_reports:
        r = ds.secondary_reports[source_id]
        return f"{metric_words(r['metric'])}: {r['numerator']} of {r['denominator']} for {r['delivery_id']}."
    return "Supporting record."


def ms_to_stamp(ms: int | float) -> str:
    """6500 -> '00:06.5'; 4000 -> '00:04'. Minutes and seconds, trailing .0 dropped."""
    total = float(ms) / 1000.0
    minutes = int(total // 60)
    seconds = total - minutes * 60
    if abs(seconds - round(seconds)) < 1e-9:
        return f"{minutes:02d}:{int(round(seconds)):02d}"
    sec_txt = f"{seconds:04.1f}"
    if seconds < 10:
        sec_txt = "0" + f"{seconds:.1f}"
    return f"{minutes:02d}:{sec_txt}"


def ms_range(start_ms, end_ms) -> str:
    return f"{ms_to_stamp(start_ms)}–{ms_to_stamp(end_ms)}"


def sort_ids(ids) -> list[str]:
    return sorted(set(ids), key=lambda s: (s.rsplit("_", 1)[0], id_num(s)))
