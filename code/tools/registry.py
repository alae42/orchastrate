"""Retrieval tools. The pipeline calls them through ToolContext so every lookup is logged in the
case trace (name, arguments, returned ids, time). The narrative LLM can call the same tools.

Every tool takes the case's as_of cutoff into account: nothing published later is returned.
"""
from __future__ import annotations

import ast
import json
import math
import operator
import time
from typing import Any, Callable

from data import visibility as V
from data.loader import Dataset, id_num
from tools import evidence as E


class ToolContext:
    """Per-case tool runner with a call log for the trace."""

    def __init__(self, ds: Dataset, req: dict, creative_cache: dict | None = None):
        self.ds = ds
        self.req = req
        self.as_of = req["as_of"]
        self.creative_cache = creative_cache or {}
        self.calls: list[dict] = []
        self.cited_ids: set[str] = set()

    def call(self, name: str, **args) -> Any:
        fn: Callable = TOOLS[name]["fn"]
        t0 = time.perf_counter()
        try:
            result = fn(self, **args)
            err = None
        except Exception as exc:  # a bad tool argument must not crash the case
            result, err = {"error": f"{type(exc).__name__}: {exc}"}, str(exc)
        ms = round((time.perf_counter() - t0) * 1000, 2)
        ids = sorted(collect_ids(result), key=lambda s: (s.rsplit("_", 1)[0], id_num(s)))
        self.calls.append({"name": name, "args": args, "result_ids": ids[:200], "ms": ms,
                           **({"error": err} if err else {})})
        return result


def collect_ids(obj) -> set[str]:
    prefixes = ("case_", "scope_", "delivery_", "outcome-report_", "secondary-report_", "ad-limit_",
                "ab-test_", "video-segment_", "ad_", "campaign_")
    found: set[str] = set()
    if isinstance(obj, dict):
        for v in obj.values():
            found |= collect_ids(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            found |= collect_ids(v)
    elif isinstance(obj, str) and obj.startswith(prefixes) and " " not in obj and len(obj) < 40:
        found.add(obj)
    return found


# ---------------------------------------------------------------------------------------------
# tool implementations

def get_brief(ctx: ToolContext, campaign_id: str | None = None) -> dict:
    cid = campaign_id or ctx.req["campaign_id"]
    b = ctx.ds.brief_for(cid)
    if b is None:
        return {"campaign_id": cid, "error": "no brief"}
    return {"campaign_id": cid, "title": b.title, "file": b.path, "text": b.text}


def get_case_scopes(ctx: ToolContext, case_id: str | None = None) -> list[dict]:
    cid = case_id or ctx.req["case_id"]
    out = []
    for s in ctx.ds.scopes_by_case.get(cid, []):
        out.append({k: s[k] for k in ("scope_id", "country", "region", "audience", "platform", "channel",
                                      "device", "os", "language", "age_band", "eligible", "max_spend_usd")})
    return out


def get_delivery(ctx: ToolContext, delivery_id: str) -> dict:
    d = ctx.ds.deliveries.get(delivery_id)
    if d is None:
        return {"delivery_id": delivery_id, "error": "unknown delivery"}
    if not V.visible(d["delivery_date"], ctx.as_of):
        return {"delivery_id": delivery_id, "error": "delivered after the cutoff"}
    scope = ctx.ds.scopes.get(d["scope_id"], {})
    ad = ctx.ds.ads.get(d["ad_id"], {})
    imps = d["impressions"] or 0
    out = {
        "delivery_id": delivery_id, "ad_id": d["ad_id"], "ad_source": ad.get("ad_source"),
        "brand": ad.get("brand"), "scope_id": d["scope_id"], "scope_case_id": scope.get("case_id"),
        "scope_eligible": scope.get("eligible"), "region": scope.get("region"), "country": scope.get("country"),
        "audience": scope.get("audience"), "platform": scope.get("platform"), "channel": scope.get("channel"),
        "device": scope.get("device"), "os": scope.get("os"), "language": scope.get("language"),
        "age_band": scope.get("age_band"), "delivery_date": d["delivery_date"],
        "impressions": d["impressions"], "clicks": d["clicks"], "interactions": d["interactions"],
        "video_starts": d["video_starts"], "spend_usd": d["spend_usd"],
        "ctr_pct": round(100 * d["clicks"] / imps, 2) if imps else None,
        "interaction_rate_pct": round(100 * d["interactions"] / imps, 2) if imps else None,
        "video_start_rate_pct": round(100 * (d["video_starts"] or 0) / imps, 2) if imps and d["video_starts"] else None,
        "outcome_reports": [], "secondary_reports": [],
    }
    by_event: dict[str, list[dict]] = {}
    for r in ctx.ds.outcomes_by_delivery.get(delivery_id, []):
        if V.visible(r["reported_on"], ctx.as_of):
            by_event.setdefault(r["event"], []).append(r)
    operational = []
    for ev, ev_rows in sorted(by_event.items()):
        auth = [r for r in ev_rows if not V.is_operational_outcome(r)]
        r = max(auth or ev_rows, key=lambda x: (x["reported_on"], id_num(x["report_id"])))
        out["outcome_reports"].append({
            "report_id": r["report_id"], "event": ev, "stage": r["stage"], "count": r["count"],
            "status": "pending" if r["count"] is None else "confirmed", "reported_on": r["reported_on"],
            "settles_on": r["settles_on"], "measurement_definition": r["measurement_definition"]})
        if auth:
            for op in ev_rows:
                if V.is_operational_outcome(op):
                    operational.append({"report_id": op["report_id"], "event": ev, "count": op["count"],
                                        "reported_on": op["reported_on"], "measurement_definition": op["measurement_definition"]})
    if operational:
        out["operational_reports"] = operational
    latest2: dict[str, dict] = {}
    for r in ctx.ds.secondary_by_delivery.get(delivery_id, []):
        if not V.visible(r["reported_on"], ctx.as_of):
            continue
        prev = latest2.get(r["metric"])
        if prev is None or (r["reported_on"], id_num(r["report_id"])) > (prev["reported_on"], id_num(prev["report_id"])):
            latest2[r["metric"]] = r
    for m, r in sorted(latest2.items()):
        rate = round(100 * r["numerator"] / r["denominator"], 2) if r["numerator"] is not None and r["denominator"] else None
        out["secondary_reports"].append({
            "report_id": r["report_id"], "metric": m, "numerator": r["numerator"], "denominator": r["denominator"],
            "rate_pct": rate, "window_days": r["window_days"], "status": "pending" if r["numerator"] is None else "confirmed",
            "reported_on": r["reported_on"], "settles_on": r["settles_on"]})
    return out


def get_ad_limits(ctx: ToolContext, scope_id: str, ad_id: str | None = None) -> list[dict]:
    rows = V.limit_rows_for(ctx.ds, scope_id, ad_id)
    out = []
    for r in rows:
        if not V.visible(r["reported_on"], ctx.as_of):
            continue  # published after the cutoff: does not exist yet
        in_force = V.limit_in_force(ctx.ds, r["scope_id"], r["ad_id"], ctx.as_of)
        state = "future" if not V.visible(r["effective_on"], ctx.as_of) else (
            "in_force" if in_force and in_force["limit_id"] == r["limit_id"] else "superseded")
        out.append({"limit_id": r["limit_id"], "scope_id": r["scope_id"], "ad_id": r["ad_id"],
                    "max_spend_usd": r["max_spend_usd"], "remaining_capacity": r["remaining_capacity"],
                    "effective_on": r["effective_on"], "reported_on": r["reported_on"], "state": state,
                    "reason": r["reason"]})
    return out


def get_ab_test(ctx: ToolContext, comparison_id: str) -> dict:
    rows = V.visible_ab_rows(ctx.ds, comparison_id, ctx.as_of)
    if not rows:
        return {"comparison_id": comparison_id, "error": "no comparison visible at the cutoff"}
    req = ctx.req
    arms: dict[str, dict] = {}
    for r in sorted(rows, key=lambda r: (id_num(r["arm_id"]), id_num(r["delivery_id"]))):
        arm = arms.setdefault(r["arm_id"], {"arm_id": r["arm_id"], "deliveries": [], "assignment_method": r["assignment_method"],
                                             "changed_element": r["changed_element"], "held_fixed": r["held_fixed"],
                                             "reported_on": r["reported_on"]})
        d = ctx.ds.deliveries.get(r["delivery_id"], {})
        scope = ctx.ds.scopes.get(d.get("scope_id"), {})
        o_row, o_st = V.latest_outcome(ctx.ds, r["delivery_id"], req["success_event"], ctx.as_of)
        s_row, s_st = V.latest_secondary(ctx.ds, r["delivery_id"], req["secondary_metric"], ctx.as_of)
        arm["deliveries"].append({
            "delivery_id": r["delivery_id"], "ad_id": d.get("ad_id"), "scope_id": d.get("scope_id"),
            "scope_in_case": scope.get("case_id") == req["case_id"], "scope_eligible": scope.get("eligible"),
            "region": scope.get("region"), "audience": scope.get("audience"), "delivery_date": d.get("delivery_date"),
            "spend_usd": d.get("spend_usd"), "impressions": d.get("impressions"), "clicks": d.get("clicks"),
            "outcomes": o_row["count"] if o_row else None, "outcome_status": o_st,
            "outcome_report_id": o_row["report_id"] if o_row else None,
            "secondary_numerator": s_row["numerator"] if s_row else None,
            "secondary_denominator": s_row["denominator"] if s_row else None, "secondary_status": s_st,
            "secondary_report_id": s_row["report_id"] if s_row else None,
            **({"assignment_method": r["assignment_method"]} if r["assignment_method"] != arm["assignment_method"] else {}),
        })
    for arm in arms.values():
        arm.update(_pool(arm["deliveries"], req))
        clean = [x for x in arm["deliveries"] if x["scope_in_case"] and x["scope_eligible"] == 1]
        if len(clean) != len(arm["deliveries"]):
            arm["clean_pool"] = _pool(clean, req)
            arm["clean_pool"]["delivery_ids"] = [x["delivery_id"] for x in clean]
    return {"comparison_id": comparison_id, "arms": list(arms.values())}


def _pool(dels: list[dict], req: dict) -> dict:
    spend = round(sum(float(x["spend_usd"] or 0) for x in dels), 2)
    out_st = "confirmed" if dels and all(x["outcome_status"] == "confirmed" for x in dels) else (
        "pending" if any(x["outcome_status"] == "pending" for x in dels) else "unavailable")
    outcomes = sum(int(x["outcomes"]) for x in dels) if out_st == "confirmed" else None
    sec_st = "confirmed" if dels and all(x["secondary_status"] == "confirmed" for x in dels) else (
        "pending" if any(x["secondary_status"] == "pending" for x in dels) else "unavailable")
    num = sum(int(x["secondary_numerator"]) for x in dels) if sec_st == "confirmed" else None
    den = sum(int(x["secondary_denominator"]) for x in dels) if sec_st == "confirmed" else None
    from tools.metrics import meets
    pooled = {"pooled_spend_usd": spend, "pooled_outcomes": outcomes, "outcome_status": out_st,
              "cost_per_outcome": round(spend / outcomes, 2) if outcomes else None,
              "secondary_numerator": num, "secondary_denominator": den, "secondary_status": sec_st,
              "secondary_rate_pct": round(100 * num / den, 2) if den else None}
    if req.get("objective") == "net_value" and outcomes is not None and req.get("outcome_value_usd") is not None:
        uv = float(req["outcome_value_usd"])
        inc = float(req.get("incentive_cost_usd") or 0)
        pooled["pooled_net_value_usd"] = round(outcomes * (uv - inc) - spend, 2)
    if den:
        pooled["meets_limit"] = meets(num, den, req["secondary_operator"], req["secondary_limit_pct"])
    return pooled


def get_video_segments(ctx: ToolContext, delivery_id: str) -> dict:
    segs = V.visible_segments(ctx.ds, delivery_id, ctx.as_of)
    out = []
    for s in segs:
        start_n = s["playbacks_at_start"] or 0
        out.append({
            "segment_report_id": s["segment_report_id"],
            "window": E.ms_range(s["segment_start_ms"], s["segment_end_ms"]),
            "start_ms": s["segment_start_ms"], "end_ms": s["segment_end_ms"],
            "playbacks_at_start": s["playbacks_at_start"], "playbacks_at_end": s["playbacks_at_end"],
            "cta_clicks": s["cta_clicks"],
            "cta_per_100_starts": round(100 * s["cta_clicks"] / start_n, 2) if start_n else None,
            "retention_pct": round(100 * s["playbacks_at_end"] / start_n, 2) if start_n else None,
            "reported_on": s["reported_on"],
        })
    played_from = min((s["segment_start_ms"] for s in segs), default=None)
    played_to = max((s["segment_end_ms"] for s in segs), default=None)
    return {"delivery_id": delivery_id, "segments": out,
            "played_window": E.ms_range(played_from, played_to) if played_to is not None else None}


def inspect_creative(ctx: ToolContext, ad_id: str) -> dict:
    ad = ctx.ds.ads.get(ad_id)
    if ad is None:
        return {"ad_id": ad_id, "error": "unknown ad"}
    media = []
    for i, path in enumerate(ad.get("media_paths") or []):
        entry = ctx.creative_cache.get(path) or {}
        media.append({"position": i + 1, "path": path, "kind": "video" if path.lower().endswith(".mp4") else "image",
                      "duration_s": entry.get("duration_s"), "description": entry.get("description")})
    return {"ad_id": ad_id, "brand": ad.get("brand"), "campaign_id": ad.get("campaign_id"),
            "ad_source": ad.get("ad_source"), "ad_copy": ad.get("ad_copy"), "cta": ad.get("cta"),
            "copy_script": copy_script(ad.get("ad_copy") or ""), "media": media}


def copy_script(text: str) -> str:
    """Rough script detection for the language check (Latin vs other scripts)."""
    import unicodedata
    counts: dict[str, int] = {}
    for ch in text:
        if ch.isalpha():
            name = unicodedata.name(ch, "")
            script = name.split(" ")[0] if name else "UNKNOWN"
            counts[script] = counts.get(script, 0) + 1
    if not counts:
        return "none"
    top = max(counts, key=counts.get)
    return "Latin" if top == "LATIN" else top.title()


_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow, ast.USub: operator.neg,
        ast.UAdd: operator.pos}
_FUNCS = {"floor": math.floor, "ceil": math.ceil, "round": round, "min": min, "max": max, "abs": abs}


def calc(ctx: ToolContext, expression: str) -> dict:
    """Safe arithmetic: numbers, + - * / // % **, floor/ceil/round/min/max/abs."""
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
            return _OPS[type(node.op)](ev(node.operand))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS:
            return _FUNCS[node.func.id](*[ev(a) for a in node.args])
        raise ValueError("unsupported expression")
    value = ev(ast.parse(expression, mode="eval"))
    return {"expression": expression, "value": round(value, 6) if isinstance(value, float) else value}


TOOLS: dict[str, dict] = {
    "get_brief": {"fn": get_brief, "description": "Campaign brief text (goal, audience, qualifying outcome, budget, deadline).",
                  "params": {"campaign_id": "string, optional"}},
    "get_case_scopes": {"fn": get_case_scopes, "description": "All scopes of the case with eligibility and spend caps.",
                        "params": {"case_id": "string, optional"}},
    "get_delivery": {"fn": get_delivery, "description": "One delivery with engagement and its latest visible outcome and secondary reports (also peer deliveries).",
                     "params": {"delivery_id": "string"}},
    "get_ad_limits": {"fn": get_ad_limits, "description": "Spend limits for a scope (optionally one ad): in force, superseded, or future.",
                      "params": {"scope_id": "string", "ad_id": "string, optional"}},
    "get_ab_test": {"fn": get_ab_test, "description": "A completed comparison: arms, deliveries, pooled and clean-pool metrics.",
                    "params": {"comparison_id": "string"}},
    "get_video_segments": {"fn": get_video_segments, "description": "Video segment playback and CTA clicks for a delivery, with CTA per 100 starts.",
                           "params": {"delivery_id": "string"}},
    "inspect_creative": {"fn": inspect_creative, "description": "Ad copy, CTA, media list with cached image/video descriptions.",
                         "params": {"ad_id": "string"}},
    "calc": {"fn": calc, "description": "Evaluate an arithmetic expression exactly (use instead of mental math).",
             "params": {"expression": "string"}},
}


def openai_tool_specs(names: list[str] | None = None) -> list[dict]:
    specs = []
    for name, meta in TOOLS.items():
        if names and name not in names:
            continue
        props, required = {}, []
        for p, desc in meta["params"].items():
            props[p] = {"type": "string", "description": desc}
            if "optional" not in desc:
                required.append(p)
        specs.append({"type": "function", "function": {
            "name": name, "description": meta["description"],
            "parameters": {"type": "object", "properties": props, "required": required}}})
    return specs


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), default=str)
