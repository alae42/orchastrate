"""Deterministic rationale text: used by --no-llm and whenever an LLM narrative fails validation."""
from __future__ import annotations

from data import visibility as V
from tools import evidence as E
from tools.allocate import AllocationResult, rank_key
from tools.metrics import Option


def primary_phrase(opt: Option, req: dict) -> str:
    event = E.words(req["success_event"])
    if opt.primary_value is None:
        return f"{opt.primary_status} {event} result"
    if req["objective"] == "cost_per_outcome":
        return f"{E.fmt_money(opt.primary_value)} per {event}"
    if req["objective"] == "net_value":
        return f"{E.fmt_money(opt.primary_value)} observed net value"
    return f"{opt.primary_value} confirmed {event}"


def secondary_phrase(opt: Option, req: dict) -> str:
    name = E.words(req["secondary_metric"])
    if opt.sec_status == V.CONFIRMED:
        return f"{name} {E.fmt_pct(opt.sec_rate)} ({opt.sec_num} of {opt.sec_den})"
    return f"{name} {opt.sec_status}"


def _pending_due(opt: Option) -> str | None:
    dates = [row.get("settles_on") for _d, row, st in opt.secondary_reports + opt.outcome_reports
             if row is not None and st == V.PENDING and row.get("settles_on")]
    return max(dates) if dates else None


def template_rationale(ds, req: dict, options: list[Option], alloc: AllocationResult) -> str:
    by_key = {o.key: o for o in options}
    sentences: list[str] = []
    limit_txt = f"{req['secondary_operator']} {E.fmt_pct(req['secondary_limit_pct'])}"

    funded = [(a, by_key.get((a["ad_id"], a["scope_id"]))) for a in alloc.allocations]
    if funded:
        parts = []
        for a, opt in funded:
            if opt is None:
                parts.append(f"{a['ad_id']} in {E.region_phrase(ds, a['scope_id'])} with {E.fmt_money(a['amount'])}")
                continue
            parts.append(f"{a['ad_id']} in {E.region_phrase(ds, a['scope_id'])} with {E.fmt_money(a['amount'])} "
                         f"({primary_phrase(opt, req)}; {secondary_phrase(opt, req)})")
        sentences.append("Fund " + "; ".join(parts) + f", inside the {E.words(req['secondary_metric'])} limit of {limit_txt}.")
    elif float(req["budget_usd"] or 0) <= 0:
        sentences.append("There is no budget to place today, so no booking is made.")
    else:
        sentences.append(f"Hold the {E.fmt_money(req['budget_usd'])}: no eligible campaign option has a confirmed "
                         f"{E.words(req['success_event'])} result with {E.words(req['secondary_metric'])} inside "
                         f"{limit_txt} at the {E.fmt_date(req['as_of'])} cutoff.")

    # notable exclusions: options that look better on the objective but cannot be funded
    best_funded = min((rank_key(o, req["objective"]) for _a, o in funded if o is not None), default=None)
    notable = []
    for opt, reason in alloc.excluded:
        if opt.primary_value is None and opt.primary_status != V.PENDING:
            continue
        if best_funded is not None and opt.outcomes and rank_key(opt, req["objective"]) >= best_funded:
            continue
        notable.append((opt, reason))
    for opt, reason in notable[:2]:
        due = _pending_due(opt)
        where = f"{opt.ad_id} in {E.region_phrase(ds, opt.scope_id)}"
        if opt.sec_status == V.PENDING or opt.primary_status == V.PENDING:
            late = ""
            if due and req.get("decision_deadline") and due > req["decision_deadline"]:
                late = f", after the {E.fmt_date(req['decision_deadline'])} decision deadline"
            when = f" until {E.fmt_date(due)}{late}" if due else ""
            sentences.append(f"{where} ({primary_phrase(opt, req)}) stays pending{when}, so it cannot be booked today.")
        else:
            sentences.append(f"{where} ({primary_phrase(opt, req)}) is excluded: {reason}.")

    unalloc = float(alloc.unallocated or 0)
    if unalloc > 0 and funded:
        binds = sorted({alloc.binding.get((a['ad_id'], a['scope_id']), 'cap') for a, _o in funded})
        sentences.append(f"{E.fmt_money(unalloc)} stays unallocated because the funded placements reach their "
                         f"{', '.join(binds)} and no other option qualifies at the cutoff.")
    elif unalloc > 0:
        pend = [o for o in options if (o.sec_status == V.PENDING or o.primary_status == V.PENDING) and o.ad_source == "campaign"]
        if pend:
            o = pend[0]
            due = _pending_due(o)
            sentences.append(f"Revisit {o.ad_id} in {E.region_phrase(ds, o.scope_id)} when its pending report lands"
                             f"{' on ' + E.fmt_date(due) if due else ''}, if it clears the limit.")
    return " ".join(sentences)
