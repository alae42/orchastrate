"""One case end to end: retrieve -> (LLM) spec -> metrics -> (LLM) creative gates -> allocate ->
(LLM) narrative -> evidence refs -> validate -> row + trace.

With use_llm=False every LLM step is skipped and the deterministic template is used; the same
path is the fallback whenever an LLM step fails or its output does not validate.
"""
from __future__ import annotations

import time
import traceback
from dataclasses import dataclass, field

from agent.template import template_rationale
from agent.validate import comparison_errors, creative_errors, ref_visible, validate_row
from data import visibility as V
from data.loader import Dataset, id_num
from tools import evidence as E
from tools.allocate import AllocationResult, Constraints, allocate
from tools.metrics import case_options, metric_entry
from tools.registry import ToolContext


@dataclass
class RunContext:
    ds: Dataset
    run_id: str
    use_llm: bool = False
    fresh: bool = False
    creative_cache: dict = field(default_factory=dict)
    llm: object | None = None          # llm.client.LLMClient when use_llm


def assemble_row(ds: Dataset, req: dict, options, alloc: AllocationResult, narrative: dict | None,
                 extra_refs: list[dict] | None = None) -> dict:
    metrics = []
    for o in options:
        entry = metric_entry(o, req)
        fc = alloc.forecasts.get(o.key)
        if fc is not None:
            entry["forecast"] = fc
        metrics.append(entry)
    narrative = narrative or {}
    refs_extra = list(extra_refs or []) + list(narrative.get("extra_evidence") or [])
    return {
        "case_id": req["case_id"],
        "allocations_json": [{"ad_variant_id": a["ad_id"], "scope": {"scope_id": a["scope_id"]},
                              "allocation_usd": a["amount"]} for a in alloc.allocations],
        "unallocated_budget_usd": alloc.unallocated,
        "decision_metrics_json": metrics,
        "creative_recommendations_json": list(narrative.get("creative_recommendations") or []),
        "comparisons_json": list(narrative.get("comparisons") or []),
        "evidence_refs_json": E.build_refs(ds, req, options, alloc, refs_extra),
        "rationale": narrative.get("rationale") or template_rationale(ds, req, options, alloc),
    }


def run_case(rc: RunContext, case_id: str) -> tuple[dict, dict]:
    ds = rc.ds
    req = ds.requests[case_id]
    t0 = time.perf_counter()
    tc = ToolContext(ds, req, rc.creative_cache)
    trace: dict = {
        "case_id": case_id, "run_id": rc.run_id, "as_of": req["as_of"],
        "decision_deadline": req.get("decision_deadline"), "mode": "llm" if rc.use_llm else "no-llm",
        "request": {k: req[k] for k in ("campaign_id", "objective", "success_event", "budget_usd", "secondary_metric",
                                         "secondary_operator", "secondary_limit_pct", "outcome_value_usd",
                                         "incentive_cost_usd", "question")},
        "models": {}, "spec": None, "tool_calls": tc.calls, "options": [], "excluded": [], "gates": [],
        "allocation_steps": [], "narrative": None,
        "validation": {"errors": [], "repairs": 0, "fallback_used": False, "fallback_reason": None},
        "usage": {"calls": 0, "in_tokens": 0, "out_tokens": 0},
    }

    # 1. retrieval (logged tool calls)
    tc.call("get_brief", campaign_id=req["campaign_id"])
    scopes = tc.call("get_case_scopes", case_id=case_id)
    limits = []
    for s in scopes:
        limits.extend(tc.call("get_ad_limits", scope_id=s["scope_id"]))

    # 2. request spec (LLM) -> constraints; empty without the LLM
    spec, cons, cons_notes, unit_values, incentive = None, Constraints(), None, {}, None
    # Stage errors (spec / constraint build failed: the row was made without the client's terms) are
    # kept apart from the row-validation errors and reported next to them at the end.
    stage_errors: list[str] = []
    if rc.use_llm and rc.llm is not None:
        try:
            from agent.spec import extract_spec  # noqa: WPS433 (lazy: needs LLM deps)
            spec, spec_trace = extract_spec(rc, req, tc, scopes, limits=limits)
            trace["spec"] = spec_trace
            unit_values, incentive = spec_unit_values(spec, req, ds=ds)
        except Exception as exc:  # fall back to plain rules for this case and flag it for the evaluator
            trace["spec"] = {"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc(limit=3)}
            stage_errors.append(f"spec_error:{type(exc).__name__}")
            spec = None

    # 3. metrics for every option (pooled, as_of-aware)
    options = case_options(ds, req, unit_values, incentive)
    if spec is not None and spec.secondary_bounds:
        from tools.metrics import apply_secondary_bounds
        trace["secondary_bounds"] = apply_secondary_bounds(options, spec.secondary_bounds, req)
    tc.calls.append({"name": "query_performance", "args": {"case_id": case_id, "as_of": req["as_of"]},
                     "result_ids": sorted({d["delivery_id"] for o in options for d in o.deliveries}), "ms": 0})

    if spec is not None:
        try:
            from agent.spec import spec_to_constraints
            cons, cons_notes = spec_to_constraints(rc, req, spec, options, tc)
            trace["constraints"] = cons_notes
            trace["gates"] = cons_notes.get("gates", [])
        except Exception as exc:
            trace["constraints"] = {"error": f"{type(exc).__name__}: {exc}"}
            stage_errors.append(f"constraints_error:{type(exc).__name__}")
            cons, cons_notes = Constraints(), None

    # 4. allocation (code)
    alloc = allocate(ds, req, options, cons)
    trace["allocation_steps"] = alloc.steps
    trace["options"] = [_option_summary(o, alloc) for o in options]
    trace["excluded"] = [{"option": o.label, "reason": r} for o, r in alloc.excluded]

    # 5. narrative (LLM) with validation, repair and template fallback
    narrative = None
    if rc.use_llm and rc.llm is not None:
        try:
            from agent.narrative import write_narrative
            narrative, nar_trace = write_narrative(rc, req, spec, options, alloc, tc,
                                                   scopes=scopes, limits=limits, cons_notes=cons_notes)
            trace["narrative"] = nar_trace
        except Exception as exc:
            trace["narrative"] = {"error": f"{type(exc).__name__}: {exc}", "traceback": traceback.format_exc(limit=3)}
            narrative = None

    durs = video_durations(rc, req)
    row = assemble_row(ds, req, options, alloc, narrative)
    errors = validate_row(ds, req, row, options, alloc, durs, cons=cons)
    if errors and narrative is not None:
        trace["validation"]["narrative_errors"] = errors
        narrative = _drop_bad_parts(ds, req, narrative, errors, video_durations=durs)
        row = assemble_row(ds, req, options, alloc, narrative)
        errors = validate_row(ds, req, row, options, alloc, durs, cons=cons)
        trace["validation"]["repairs"] += 1
        if errors:
            row = assemble_row(ds, req, options, alloc, None)
            errors = validate_row(ds, req, row, options, alloc, cons=cons)
            trace["validation"]["fallback_used"] = True
            trace["validation"]["fallback_reason"] = "narrative failed validation"
    elif narrative is None and rc.use_llm:
        trace["validation"]["fallback_used"] = True
        trace["validation"]["fallback_reason"] = "narrative unavailable"
    if rc.llm is not None and hasattr(rc.llm, "models_used"):
        trace["models"] = rc.llm.models_used()
    stage_errors = [e for e in stage_errors if e not in errors]
    trace["validation"]["stage_errors"] = stage_errors
    trace["validation"]["row_errors"] = errors
    trace["validation"]["errors"] = stage_errors + errors
    trace["row"] = row
    trace["usage"] = _usage_total(trace)
    trace["elapsed_s"] = round(time.perf_counter() - t0, 3)
    return row, trace


def spec_unit_values(spec, req: dict, ds: Dataset | None = None) -> tuple[dict, float | None]:
    """Contribution value per qualifying outcome when the request column is empty.
    Returns ({ad_id or None: (value_usd, before_incentive)}, incentive_usd)."""
    if spec is None:
        return {}, None
    values: dict = {}
    for uv in getattr(spec, "unit_values", None) or []:
        eff = uv.effective_on
        if eff and eff > req["as_of"]:
            continue
        lim = ds.limits.get(uv.source) if (ds is not None and (uv.source or "").startswith("ad-limit_")) else None
        rank = (eff or "", (lim or {}).get("reported_on") or "", id_num(uv.source) if lim is not None else -1)
        key = uv.ad_id or None
        prev = values.get(key)
        if prev is None or rank >= prev[1]:
            values[key] = (uv.value_usd, rank, bool(uv.before_incentive))
    out = {k: (v[0], v[2]) for k, v in values.items()}
    incentive = getattr(spec, "incentive_per_outcome_usd", None)
    if req.get("incentive_cost_usd") is not None:
        incentive = req["incentive_cost_usd"]
    return out, incentive


def video_durations(rc: RunContext, req: dict) -> dict:
    out = {}
    for ad_id, ad in rc.ds.ads.items():
        if ad.get("campaign_id") != req["campaign_id"]:
            continue
        for p in ad.get("media_paths") or []:
            entry = rc.creative_cache.get(p) or {}
            if entry.get("duration_s"):
                out[ad_id] = entry["duration_s"]
    return out


def _drop_bad_parts(ds, req, narrative: dict, errors: list[str], video_durations: dict | None = None) -> dict:
    """Keep narrative parts that validate; drop the rest (the template fills the rationale)."""
    nar = dict(narrative)
    nar["extra_evidence"] = [e for e in nar.get("extra_evidence") or [] if not ref_visible(ds, req, e.get("source_id"))]
    if any(e.startswith("comparison") or "comparison" in e for e in errors):
        nar["comparisons"] = [c for c in nar.get("comparisons") or [] if _comparison_ok(ds, req, c)]
    if any(e.startswith("creative") or "timestamp" in e for e in errors):
        nar["creative_recommendations"] = [c for c in nar.get("creative_recommendations") or []
                                           if not creative_errors(ds, req, c, video_durations)]
    if any("rationale" in e for e in errors):
        nar["rationale"] = None
    return nar


def _comparison_ok(ds, req, c: dict) -> bool:
    return not comparison_errors(ds, req, c)


def _option_summary(o, alloc: AllocationResult) -> dict:
    caps = alloc.caps.get(o.key)
    return {
        "option": o.label, "deliveries": [d["delivery_id"] for d in o.deliveries], "spend_usd": o.spend,
        "outcomes": o.outcomes, "primary_status": o.primary_status, "primary_value": o.primary_value,
        "secondary": {"num": o.sec_num, "den": o.sec_den, "rate": o.sec_rate, "status": o.sec_status, "meets": o.meets_limit},
        "ad_cap": caps.ad_cap if caps else None, "ad_cap_source": caps.ad_cap_source if caps else None,
        "scope_cap": caps.scope_cap if caps else None, "extra_cap": caps.extra_cap if caps else None,
        "funded_usd": alloc.amount_for(o.key), "fundable": o.key in {x.key for x in alloc.ranked},
    }


def _usage_total(trace: dict) -> dict:
    lists = [
        (trace.get(part) or {}).get("usage") if isinstance(trace.get(part), dict) else None
        for part in ("spec", "narrative")
    ] + [g.get("usage") for g in trace.get("gates") or []]
    items = [item for u in lists for item in (u or [])]
    return {
        "calls": len(items),
        "in_tokens": sum(item.get("input_tokens", 0) for item in items),
        "out_tokens": sum(item.get("output_tokens", 0) for item in items),
    }
