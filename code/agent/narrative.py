"""LLM role C: write rationale, comparisons and creative recommendations from the evidence pack.

The model may call the retrieval tools for extra lookups (up to 4 rounds). Code then enforces
the output rules: comparisons/creative only when the request asks, recorded ids only, test cost
and timing fields injected from tools/feasibility.py, and every cited id validated later.
"""
from __future__ import annotations

import json
import re

from agent.schemas import NarrativeOut
from agent.spec import case_comparisons
from data import visibility as V
from llm.prompts import load_prompt
from tools import evidence as E
from tools import feasibility
from tools import pack as P
from tools.numbers import collect_numbers, untraced, with_roundings
from tools.registry import TOOLS, openai_tool_specs

_ASK_COMPARE = re.compile(r"\b(test|comparison|compare|arm|arms|experiment|A/B|split)\b", re.I)
_ASK_CREATIVE = re.compile(r"\b(creative|opening|edit|copy|cut|caption|headline|brief|idea|timestamp|line|framing|still|image|video|concept)\b", re.I)
_NARRATIVE_TOOLS = ["get_case_scopes", "get_delivery", "get_ab_test", "get_video_segments", "inspect_creative", "get_ad_limits", "calc"]


def _date_numbers(req: dict) -> set[float]:
    acc: set[float] = set()
    for k in ("as_of", "decision_deadline"):
        for part in (req.get(k) or "").split("-"):
            if part.isdigit():
                acc.add(float(int(part)))
    return acc


def wants(spec, req: dict) -> dict:
    if spec is not None:
        o = spec.outputs
        return {"comparisons": bool(o.analyzed_comparison or o.proposed_test or spec.test.requested),
                "analyzed": bool(o.analyzed_comparison), "proposed": bool(o.proposed_test or spec.test.requested),
                "creative": bool(o.creative_recommendation or o.new_creative_brief)}
    q = req["question"]
    return {"comparisons": bool(_ASK_COMPARE.search(q)), "analyzed": bool(re.search(r"completed|finished|both arms|test result", q, re.I)),
            "proposed": bool(re.search(r"propose|next test|follow-up|test later|what to test", q, re.I)),
            "creative": bool(_ASK_CREATIVE.search(q))}


def build_pack(rc, req: dict, spec, options, alloc, tc, scopes: list[dict] | None = None,
               limits: list[dict] | None = None, cons_notes: dict | None = None) -> dict:
    ds = rc.ds
    brief = ds.brief_for(req["campaign_id"])
    comp_ids = case_comparisons(ds, req)
    if spec is not None:
        from data.loader import id_num
        comp_ids = sorted(set(comp_ids) | set(spec.referenced.comparisons), key=id_num)
    comparisons = [tc.call("get_ab_test", comparison_id=c) for c in comp_ids[:6]]

    ref_dels = list(spec.referenced.deliveries) if spec is not None else re.findall(r"delivery_\d+", req["question"])
    referenced = []
    for did in ref_dels[:6]:
        d = tc.call("get_delivery", delivery_id=did)
        d["comparability"] = P.comparability(ds, req, d, options)
        referenced.append(d)

    seg_deliveries = []
    funded = alloc.allocated_keys()
    for o in sorted(options, key=lambda o: (o.key not in funded, o.label)):
        seg_deliveries.extend(d["delivery_id"] for d in o.deliveries)
    for c in comparisons:
        for arm in c.get("arms", []):
            seg_deliveries.extend(x["delivery_id"] for x in arm.get("deliveries", []))
    seg_deliveries.extend(ref_dels)
    segments = {}
    for did in dict.fromkeys(seg_deliveries):
        if ds.segments_by_delivery.get(did) and len(segments) < 6:
            s = tc.call("get_video_segments", delivery_id=did)
            if s.get("segments"):
                segments[did] = s

    creatives = {}
    for ad in P.relevant_ads(ds, req, options, alloc, spec, comparisons)[:12]:
        c = tc.call("inspect_creative", ad_id=ad)
        for m in c.get("media", []):
            if isinstance(m.get("description"), (dict, list)):
                m["description"] = json.dumps(m["description"], ensure_ascii=False)[:3500]
            elif isinstance(m.get("description"), str):
                m["description"] = m["description"][:3500]
        creatives[ad] = c

    tests = feasibility.assess_all(spec.test, float(alloc.unallocated)) if spec is not None and spec.test.options else []
    want = wants(spec, req)
    compact_scopes = [
        {k: s.get(k) for k in ("scope_id", "region", "audience", "platform", "channel", "language", "eligible", "max_spend_usd")
         if s.get(k) is not None}
        for s in (scopes or ds.scopes_by_case.get(req["case_id"], []))
    ]
    compact_limits = [
        {k: l.get(k) for k in ("limit_id", "scope_id", "ad_id", "max_spend_usd", "effective_on", "state", "reason")
         if l.get(k) not in (None, "")}
        for l in (limits or [])
    ]
    compact_gates = [
        {k: g.get(k) for k in ("ad_id", "scope_id", "source", "requirement", "compliant", "evidence", "reference", "visual_check")
         if g.get(k) not in (None, "")}
        for g in ((cons_notes or {}).get("gates") or [])
    ]
    compact_cons = {k: v for k, v in (cons_notes or {}).items() if k in ("groups", "quotes", "menu", "excluded", "warnings") and v}
    pack = {
        "request": {k: req.get(k) for k in ("case_id", "question", "objective", "success_event", "budget_usd", "as_of",
                                            "decision_deadline", "secondary_metric", "secondary_operator",
                                            "secondary_limit_pct", "outcome_value_usd", "incentive_cost_usd")},
        "brief": {"title": brief.title, "text": brief.text[:1500]} if brief else None,
        "wants": want,
        "spec": ({"task_types": spec.task_types, "sub_questions": spec.sub_questions, "extra_outputs": spec.extra_outputs,
                  "notes": spec.notes, "booking_mode": spec.booking.mode} if spec is not None else None),
        "scopes": compact_scopes,
        "limits": compact_limits,
        "gates": compact_gates,
        "constraints": compact_cons,
        "allocation": {"allocations": alloc.allocations, "unallocated_usd": alloc.unallocated, "mode": alloc.mode,
                       "fill_steps": alloc.steps},
        "funded_totals": P.funded_totals(req, options, alloc),
        "options": [P.option_row(ds, req, o, alloc) for o in options],
        "comparisons": comparisons,
        "video_segments": segments,
        "creatives": creatives,
        "referenced_deliveries": referenced,
        "tests": tests,
    }
    return {k: v for k, v in pack.items() if v not in (None, [], {}) or k in ("request", "wants", "allocation", "options")}


def write_narrative(rc, req: dict, spec, options, alloc, tc, scopes: list[dict] | None = None,
                    limits: list[dict] | None = None, cons_notes: dict | None = None) -> tuple[dict, dict]:
    pack = build_pack(rc, req, spec, options, alloc, tc, scopes=scopes, limits=limits, cons_notes=cons_notes)
    messages = [{"role": "system", "content": load_prompt("_system")},
                {"role": "user", "content": load_prompt("write_plan") + "\n\nINPUT:\n" +
                 json.dumps(pack, ensure_ascii=False, separators=(",", ":"), default=str)}]

    tool_results: list = []

    def run_tool(name: str, args: dict):
        if name not in _NARRATIVE_TOOLS:
            return {"error": f"unknown tool {name}"}
        allowed = set(TOOLS[name]["params"])
        result = tc.call(name, **{k: v for k, v in (args or {}).items() if k in allowed})
        tool_results.append(result)
        return result

    obj, usage, raw, tool_log = rc.llm.chat_tools_json(
        "narrative", messages, openai_tool_specs(_NARRATIVE_TOOLS), run_tool,
        validator=NarrativeOut.model_validate, case_id=req["case_id"], max_rounds=4, max_tokens=16000)
    tool_numbers = collect_numbers(tool_results, set())
    accepted = with_roundings(collect_numbers(pack, set()) | tool_numbers | _date_numbers(req) | {0.0, 1.0, 2.0, 100.0})
    check = {"untraced_before": _untraced_numbers(obj, accepted)}
    if check["untraced_before"]:
        # Self-check: every number must come from the evidence. One repair round, kept only if it helps.
        fix = messages + [{"role": "assistant", "content": raw[:8000]},
                          {"role": "user", "content": "These numbers in your answer do not appear in the INPUT pack: "
                           + ", ".join(f"{n:g}" for n in check["untraced_before"])
                           + ". Copy numbers from the pack exactly (or from tool results), or drop the claim. "
                             "Return the full corrected JSON object."}]
        try:
            obj2, usage2, raw2 = rc.llm.chat_json("narrative", fix, validator=NarrativeOut.model_validate,
                                                  case_id=req["case_id"], max_tokens=16000, repairs=0)
            usage = usage + usage2
            check["untraced_after"] = _untraced_numbers(obj2, accepted)
            if len(check["untraced_after"]) < len(check["untraced_before"]):
                obj, raw = obj2, raw2
                check["repaired"] = True
        except Exception as exc:  # keep the first answer; the evaluator still reports the numbers
            check["repair_error"] = type(exc).__name__
    evidence_text = json.dumps([pack, tool_results], ensure_ascii=False, default=str)
    check["example_bleed_before"] = _example_bleed(obj, evidence_text)
    if check["example_bleed_before"]:
        # Self-check: a place name from the prompt's own examples that this case's evidence never
        # mentions was copied from the instructions. One repair round, kept only if it helps.
        fix = messages + [{"role": "assistant", "content": raw[:8000]},
                          {"role": "user", "content": "Your answer uses " + ", ".join(check["example_bleed_before"])
                           + ", which appear nowhere in this case's INPUT pack (they come from the examples in the "
                             "instructions). Name ads and places only the way the pack does (its regions, audiences "
                             "and placements). Return the full corrected JSON object."}]
        try:
            obj2, usage2, raw2 = rc.llm.chat_json("narrative", fix, validator=NarrativeOut.model_validate,
                                                  case_id=req["case_id"], max_tokens=16000, repairs=0)
            usage = usage + usage2
            check["example_bleed_after"] = _example_bleed(obj2, evidence_text)
            if (not check["example_bleed_after"]
                    and len(_untraced_numbers(obj2, accepted)) <= len(_untraced_numbers(obj, accepted))):
                obj, raw = obj2, raw2
                check["bleed_repaired"] = True
        except Exception as exc:  # keep the first answer
            check["bleed_repair_error"] = type(exc).__name__
    check["consistency_issues_before"] = _consistency_issues(obj, pack, alloc)
    if check["consistency_issues_before"]:
        # Self-check: opening sentence names an unfunded ad instead of the funded ad(s), or rationale
        # claims counts/projections are missing when the INPUT pack already provides them.
        fix = messages + [{"role": "assistant", "content": raw[:8000]},
                          {"role": "user", "content": "Fix these factual consistency errors in your answer: "
                           + "; ".join(check["consistency_issues_before"])
                           + ". Keep every number grounded in the INPUT pack and return the full corrected JSON object."}]
        try:
            obj2, usage2, raw2 = rc.llm.chat_json("narrative", fix, validator=NarrativeOut.model_validate,
                                                  case_id=req["case_id"], max_tokens=16000, repairs=0)
            usage = usage + usage2
            check["consistency_issues_after"] = _consistency_issues(obj2, pack, alloc)
            if (len(check["consistency_issues_after"]) < len(check["consistency_issues_before"])
                    and not _example_bleed(obj2, evidence_text)
                    and len(_untraced_numbers(obj2, accepted)) <= len(_untraced_numbers(obj, accepted))):
                obj, raw = obj2, raw2
                check["consistency_repaired"] = True
        except Exception as exc:  # keep the first answer
            check["consistency_repair_error"] = type(exc).__name__
    narrative = finalize(rc.ds, req, spec, obj, pack, alloc)
    return narrative, {"pack_chars": len(messages[1]["content"]), "raw": raw, "parsed": obj.model_dump(),
                       "tool_calls": tool_log, "usage": usage, "wants": pack["wants"], "tests": pack.get("tests") or [],
                       "pack": pack, "tool_numbers": sorted(tool_numbers), "number_check": check}


# Place names used as examples in llm/prompts/write_plan.md ("the Seattle video", "Boston text ad").
# Models sometimes copy them into unrelated cases ("Boston-style ad in Greater London").
# tests/test_narrative_bleed.py keeps this list in step with the prompt.
PROMPT_EXAMPLE_NAMES = ("Seattle", "Boston")


def _example_bleed(out: NarrativeOut, evidence_text: str) -> list[str]:
    """Prompt-example names the answer uses although this case's evidence never mentions them."""
    text = json.dumps(out.model_dump(), ensure_ascii=False)
    return [w for w in PROMPT_EXAMPLE_NAMES
            if re.search(rf"\b{w}\b", text) and not re.search(rf"\b{w}\b", evidence_text)]


_MISSING_OUTCOMES_RE = re.compile(r"no outcome counts were supplied|cannot be quantified because no outcome", re.I)
_MISSING_PROJECTION_RE = re.compile(r"not computable from the visible pack|projection inputs are missing", re.I)
_MISSING_SEC_RE = re.compile(r"no closed [a-z -]+ cohort rows were supplied", re.I)
_INVERTED_DECK_RE = re.compile(
    r"\b(\d+)\s+(?:planning[- ]deck[- ])?credited\s+[a-z ]{1,25}?(?:are|is)\s+(?:only\s+)?\d+(?:\.\d+)?%\s+of\b[^.]{0,50}?\b(\d+)\b",
    re.I,
)


def _consistency_issues(out: NarrativeOut, pack: dict, alloc) -> list[str]:
    """Catch obvious rationale contradictions against the computed allocation or INPUT pack."""
    issues: list[str] = []
    rat = (out.rationale or "").strip()
    funded_ads = sorted({a["ad_id"] for a in getattr(alloc, "allocations", [])})
    if funded_ads and rat:
        first_sent = re.split(r"(?<=[.!?])\s+", rat)[0]
        mentioned = re.findall(r"\bad_\d+\b", first_sent)
        if mentioned and not any(m in funded_ads for m in mentioned):
            issues.append(
                f"the opening sentence names {', '.join(mentioned)} as funded, but allocation funds {', '.join(funded_ads)}"
            )
    opts = pack.get("options") or []
    comps = pack.get("comparisons") or []
    has_outcomes = any(o.get("qualifying_outcomes") is not None for o in opts) or any(
        a.get("pooled_outcomes") is not None for c in comps for a in c.get("arms", [])
    )
    if has_outcomes and _MISSING_OUTCOMES_RE.search(rat):
        issues.append("rationale says no outcome counts were supplied, but confirmed outcome counts are present in options/comparisons")
    if any(o.get("block_forecast") for o in opts) and _MISSING_PROJECTION_RE.search(rat):
        issues.append("rationale says projected outcomes are not computable/missing, but block_forecast is already provided in options")
    if any((o.get("secondary") or {}).get("status") == "confirmed" for o in opts) and _MISSING_SEC_RE.search(rat):
        issues.append("rationale says no closed secondary cohort rows were supplied, but confirmed secondary counts/rates are present in options")
    for m in _INVERTED_DECK_RE.finditer(rat):
        if int(m.group(1)) > int(m.group(2)):
            facts = [o["deck_credit_fact"] for o in opts if o.get("deck_credit_fact")]
            hint = f" Use exact deck_credit_fact: {'; '.join(facts)}" if facts else ""
            issues.append(f"rationale inverts the deck-credit ratio ({m.group(1)} credited vs {m.group(2)} settled).{hint}")
            break
    return issues


def _untraced_numbers(out: NarrativeOut, accepted: set) -> list[float]:
    texts = [out.rationale] + [c.finding or "" for c in out.comparisons] + [r.reason or "" for r in out.creative_recommendations]
    return sorted({n for t in texts for n in untraced(t, accepted)})


def finalize(ds, req: dict, spec, out: NarrativeOut, pack: dict, alloc) -> dict:
    want = pack["wants"]
    tests = pack.get("tests") or []
    comps = []
    extra = [{"source_id": e.source_id, "detail": e.detail} for e in out.extra_evidence]
    if want["comparisons"]:
        for c in out.comparisons:
            if c.status == "analyzed":
                if not want.get("analyzed"):
                    continue
                rows = V.visible_ab_rows(ds, c.comparison_id, req["as_of"]) if c.comparison_id else []
                if not rows:
                    continue
                arm_ids = {r["arm_id"] for r in rows}
                arms = [a for a in c.arms if a in arm_ids] or sorted(arm_ids)
                comps.append({"status": "analyzed", "comparison_id": c.comparison_id, "arms": arms,
                              "varied": list(c.varied), "held_fixed": list(c.held_fixed),
                              "finding": (c.finding or "").strip()})
                extra.append({"source_id": c.comparison_id, "detail": f"Completed comparison {c.comparison_id} ({', '.join(arms)})."})
                for r in rows:
                    extra.append({"source_id": r["delivery_id"], "detail": E.delivery_detail(ds, r["delivery_id"])})
            else:
                if not want.get("proposed"):
                    continue
                item = {"status": "proposed", "comparison_id": None, "arms": list(c.arms), "varied": list(c.varied),
                        "held_fixed": list(c.held_fixed)}
                t = _pick_test(tests, c.test_option)
                if t is not None:
                    item["estimated_cost_usd"] = t.get("estimated_cost_usd")
                    item["available_for_test_usd"] = t.get("available_for_test_usd")
                    item["fits_budget"] = t.get("fits_budget")
                    for k in ("per_arm_affordable_usd", "shortfall_usd", "needed_per_arm", "available_per_arm",
                              "fits_sample", "delivery_days", "start_date", "review_days", "result_date"):
                        if k in t and (k != "shortfall_usd" or not t.get("fits_budget")):
                            item[k] = t[k]
                    if "fits_deadline" in t:
                        item["fits_deadline"] = t["fits_deadline"]
                    item = {k: v for k, v in item.items() if v is not None or k == "comparison_id"}
                item["decision_rule"] = (c.decision_rule or "").strip()
                comps.append(item)
    creatives = []
    if want["creative"]:
        for cr in out.creative_recommendations:
            item = {"ad_variant_id": cr.ad_variant_id, "element": cr.element}
            reference = cr.reference
            seg = ds.segments.get(cr.source_id or "")
            if seg is not None and re.search(r"\d{1,2}:\d{2}", reference or ""):
                # A cited video segment fixes the window: the reference is that segment's own
                # start-end, so the evidence and the timestamp always agree.
                window = E.ms_range(seg["segment_start_ms"], seg["segment_end_ms"])
                if not (reference or "").strip().startswith(window.split("\u2013")[0]):
                    reference = window
            if reference:
                item["reference"] = reference
            item["proposed_change"] = cr.proposed_change
            if cr.reason:
                item["reason"] = cr.reason
            if cr.source_id:
                item["source_id"] = cr.source_id
                extra.append({"source_id": cr.source_id, "detail": None})
            creatives.append(item)
    for e in extra:
        if not e.get("detail"):
            e["detail"] = E.default_detail(ds, req, e["source_id"])
    return {"rationale": (out.rationale or "").strip() or None, "comparisons": comps,
            "creative_recommendations": creatives, "extra_evidence": extra}


def _pick_test(tests: list[dict], name: str | None) -> dict | None:
    if not tests:
        return None
    if name:
        low = name.strip().lower()
        for t in tests:
            if (t.get("name") or "").strip().lower() == low:
                return t
        for t in tests:
            tname = (t.get("name") or "").strip().lower()
            if tname and (tname in low or low in tname):
                return t
    return tests[0]
