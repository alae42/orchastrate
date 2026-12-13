"""Evaluator: one verdict per case from its trace, plus a calibration on the 37 worked samples.

    python code/evaluation/main.py --run latest            # scored run -> evaluation/evaluation.md + usage_report.md
    python code/evaluation/main.py --run latest --no-judge # rule checks only (no LLM)

Checks (re-derived from the dataset, independently of the agent code where possible):
  Evidence  - brief and case scopes retrieved, performance queried, every cited id exists and was
              published by as_of, every metric row's reports cited.
  Reasoning - metrics recomputed from the cited records; numbers in findings and rationale traced to
              the evidence; analyzed comparisons use recorded arms; test cost/timing recomputed;
              timestamps inside the video and matching the cited segment.
  Decision  - only eligible campaign options funded, whole dollars, caps and budget respected,
              funded options pass the secondary limit with settled data, greedy order consistent
              with the objective, booking rules (complete blocks, max bookings) respected.
  Judge     - LLM score 1-5: does the text answer the question and stay supported by the facts?
Verdict: FAIL on any hard check; WARN on soft issues; else PASS.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from data.loader import id_num, load_dataset  # noqa: E402
from evaluation.menu_check import unit_economics  # noqa: E402
from tools.numbers import collect_numbers, numbers_in, untraced, with_roundings  # noqa: E402



# ------------------------------------------------------------------------------------------
# independent recomputation helpers

def _visible(date, as_of):
    return date is not None and str(date) <= as_of


def _is_operational(row: dict) -> bool:
    md = (row.get("measurement_definition") or "").lower()
    return "operational dashboard export" in md or "dashboard placeholder" in md


def latest_report(rows, key_field, key, as_of, *, ignore_operational: bool = False):
    rows = [r for r in rows if r[key_field] == key and _visible(r["reported_on"], as_of)]
    if not rows:
        return None
    if ignore_operational:
        auth = [r for r in rows if not _is_operational(r)]
        rows = auth or rows
    return max(rows, key=lambda r: (r["reported_on"], id_num(r["report_id"])))


def recompute_option(ds, req, ad_id, scope_id):
    as_of = req["as_of"]
    dels = [d for d in ds.deliveries_by_scope.get(scope_id, []) if d["ad_id"] == ad_id and _visible(d["delivery_date"], as_of)]
    spend = round(sum(float(d["spend_usd"] or 0) for d in dels), 2)
    outs, sts, num, den, ssts, ids = 0, [], 0, 0, [], []
    for d in dels:
        o = latest_report(ds.outcomes_by_delivery.get(d["delivery_id"], []), "event", req["success_event"], as_of, ignore_operational=True)
        s = latest_report(ds.secondary_by_delivery.get(d["delivery_id"], []), "metric", req["secondary_metric"], as_of)
        if o is None:
            sts.append("unavailable")
        elif o["count"] is None:
            sts.append("pending"); ids.append(o["report_id"])
        else:
            sts.append("confirmed"); outs += o["count"]; ids.append(o["report_id"])
        if s is None:
            ssts.append("unavailable")
        elif s["numerator"] is None:
            ssts.append("pending"); ids.append(s["report_id"])
        elif not s["denominator"]:
            ssts.append("unavailable"); ids.append(s["report_id"])
        else:
            ssts.append("confirmed"); num += s["numerator"]; den += s["denominator"]; ids.append(s["report_id"])
    p_status = "confirmed" if sts and all(x == "confirmed" for x in sts) else ("pending" if "pending" in sts else "unavailable")
    s_status = "confirmed" if ssts and all(x == "confirmed" for x in ssts) and den else ("pending" if "pending" in ssts else "unavailable")
    return {"spend": spend, "outcomes": outs if p_status == "confirmed" else None, "p_status": p_status,
            "num": num if s_status == "confirmed" else None, "den": den if s_status == "confirmed" else None,
            "s_status": s_status, "report_ids": ids, "deliveries": [d["delivery_id"] for d in dels]}


def passes(num, den, op, limit):
    rate = Fraction(100 * num, den)
    lim = Fraction(str(limit))
    return rate >= lim if op.startswith(">") else rate <= lim


def bound_passes(req: dict, trace: dict, key: tuple) -> bool:
    """A pending secondary audit may still pass when the client states its counts and the bound its
    rule names (worst or best case) meets the limit. Recomputed here from the spec's counts, which
    must be written in the question."""
    q_nums = set(numbers_in(req["question"]))
    op, lim = req["secondary_operator"], Fraction(str(req["secondary_limit_pct"]))
    for b in ((trace.get("spec") or {}).get("parsed") or {}).get("secondary_bounds") or []:
        if b.get("ad_id") != key[0] or (b.get("scope_id") and b["scope_id"] != key[1]):
            continue
        den, ev, unres = b.get("denominator"), b.get("adjudicated_events"), b.get("unresolved")
        if unres is None and b.get("adjudicated") is not None and den is not None:
            unres = float(den) - float(b["adjudicated"])
        if den is None or ev is None or unres is None or float(den) <= 0:
            continue
        if not any(abs(n - float(den)) < 1e-9 for n in q_nums) or not any(abs(n - float(ev)) < 1e-9 for n in q_nums):
            continue
        low = Fraction(str(ev))
        high = low + Fraction(str(unres)) * Fraction(str(b.get("max_events_per_unresolved") or 1))
        worst, best = (high, low) if not op.startswith(">") else (low, high)
        n = worst if (b.get("rule") or "worst_case") == "worst_case" else best
        rate = 100 * n / Fraction(str(den))
        ok = {"<=": rate <= lim, "<": rate < lim, ">=": rate >= lim, ">": rate > lim}.get(op, rate <= lim)
        if ok:
            return True
    return False


def in_force_limit(ds, scope_id, ad_id, as_of):
    rows = [r for r in ds.limits_by_scope.get(scope_id, []) if r["ad_id"] == ad_id
            and _visible(r["effective_on"], as_of) and _visible(r["reported_on"], as_of)]
    return max(rows, key=lambda r: (r["effective_on"], r["reported_on"], id_num(r["limit_id"]))) if rows else None


def date_numbers(req) -> set:
    acc = set()
    for k in ("as_of", "decision_deadline"):
        v = req.get(k) or ""
        for part in v.split("-"):
            if part.isdigit():
                acc.add(float(int(part)))
    return acc


def _opt_ratio(o: dict, objective: str) -> float | None:
    spend = float(o.get("spend_usd") or 0)
    outs = o.get("outcomes")
    pv = o.get("primary_value")
    if objective == "cost_per_outcome":
        return (spend / outs) if outs else None
    if objective == "net_value":
        return (-(float(pv) / spend)) if (pv is not None and spend) else None
    if objective == "max_confirmed_outcomes":
        return (-(outs / spend)) if (outs and spend) else None
    return None


def _recompute_tests(trace: dict, unallocated: float) -> list[dict]:
    """Recompute test feasibility directly from raw spec.test fields (independent of narrative.tests)."""
    raw_test = ((trace.get("spec") or {}).get("parsed") or {}).get("test")
    if not raw_test or not raw_test.get("options"):
        return []
    from agent.schemas import TestSpec
    from tools import feasibility
    try:
        return feasibility.assess_all(TestSpec.model_validate(raw_test), unallocated)
    except Exception:
        return []


# R2: a spec sub-question that asks for a new test, and the wording that makes such an ask conditional.
_TEST_ASK_RE = re.compile(r"follow-?up|\bnext (?:test|edit|experiment|change)\b"
                          r"|\b(?:propose|suggest|recommend|design|run)\w*\b[^?.]*\b(?:test|experiment)\b", re.I)
_CONDITION_RE = re.compile(r"\bonly if\b|\bif needed\b|\bunless\b|\bprovided that\b"
                           r"|\bif (?:the|there|it|any|a|an|its|their|we)\b", re.I)


def requested_test_kind(sub_questions) -> str | None:
    """How the spec's sub-questions ask for a proposed test: "required" when at least one asks without a
    condition, "conditional" when every ask depends on a condition the evaluator cannot check (for
    example "only if the cohort settles at zero"), None when no sub-question asks for a test (the
    proposed_test flag alone is not enough to fail a case)."""
    asks = [q for q in sub_questions or [] if isinstance(q, str) and _TEST_ASK_RE.search(q)]
    if not asks:
        return None
    return "conditional" if all(_CONDITION_RE.search(q) for q in asks) else "required"


def _r4_errors(c: dict, tests: list[dict], un: float) -> list[str]:
    """R4 for one proposed comparison: its cost, budget fit and deadline fit against the recomputed tests."""
    priced_tests = [t for t in tests if t.get("estimated_cost_usd") is not None]
    if "estimated_cost_usd" not in c:
        return ["R4 spec has test prices but proposed comparison lacks estimated_cost_usd"] if priced_tests else []
    if not priced_tests:
        return ["R4 proposed test has estimated_cost_usd but spec has no test prices"]
    t = next((t for t in priced_tests if t.get("estimated_cost_usd") == c["estimated_cost_usd"]), None)
    if t is None:
        return ["R4 test cost not reproduced from the request terms"]
    errors = []
    if abs(float(c.get("available_for_test_usd", -1)) - un) > 0.005:
        errors.append("R4 available_for_test_usd differs from the unallocated budget")
    if c.get("fits_budget") != (un + 1e-9 >= float(c["estimated_cost_usd"])):
        errors.append("R4 fits_budget inconsistent")
    if "fits_deadline" in c and "fits_deadline" in t and c["fits_deadline"] != t["fits_deadline"]:
        errors.append("R4 fits_deadline inconsistent with recomputed result_date")
    return errors


# ------------------------------------------------------------------------------------------
# per-case evaluation

def evaluate_case(ds, trace: dict, expected_run_id: str | None = None) -> dict:
    cid = trace["case_id"]
    req = ds.requests[cid]
    as_of = req["as_of"]
    row = trace.get("row") or {}
    hard, soft, steps = [], [], []
    budget = float(req["budget_usd"] or 0)
    if expected_run_id and trace.get("run_id") != expected_run_id:
        soft.append(f"E0 trace run_id {trace.get('run_id')!r} != {expected_run_id!r}")

    # ---- Evidence ------------------------------------------------------------------------
    calls = trace.get("tool_calls") or []
    names = Counter(c["name"] for c in calls)
    if not any(c["name"] == "get_brief" and c["args"].get("campaign_id") == req["campaign_id"] for c in calls):
        hard.append("E1 campaign brief not retrieved")
    if not names.get("get_case_scopes"):
        hard.append("E2 case scopes not retrieved")
    if not names.get("query_performance"):
        hard.append("E2 performance not queried")
    from agent.validate import ref_visible
    cited = [e.get("source_id") for e in row.get("evidence_refs_json", [])]
    for sid in cited:
        problem = ref_visible(ds, req, sid)
        if problem:
            hard.append(f"E3 citation problem: {problem}")
    for c in calls:
        for rid in c.get("result_ids") or []:
            if rid.startswith(("outcome-report_", "secondary-report_")):
                table = ds.outcome_reports if rid.startswith("outcome") else ds.secondary_reports
                if rid in table and not _visible(table[rid]["reported_on"], as_of):
                    hard.append(f"E3 tool returned {rid} published after the cutoff")
    steps.append(f"tools: {dict(names)}")

    # ---- Reasoning: recompute every metric row from the cited records --------------------
    eligible = {s["scope_id"] for s in ds.scopes_by_case.get(cid, []) if s.get("eligible") == 1}
    expected_keys = set()
    for s in eligible:
        for d in ds.deliveries_by_scope.get(s, []):
            if _visible(d["delivery_date"], as_of):
                expected_keys.add((d["ad_id"], s))
    rows = row.get("decision_metrics_json", [])
    got_keys = {(m["ad_variant_id"], m["scope"]["scope_id"]) for m in rows}
    if got_keys != expected_keys:
        hard.append(f"R1 metric rows {len(got_keys)} != eligible options with visible deliveries {len(expected_keys)}")
    recomputed = {}
    metrics_by_key = {}
    for m in rows:
        key = (m["ad_variant_id"], m["scope"]["scope_id"])
        metrics_by_key[key] = m
        rc = recompute_option(ds, req, *key)
        recomputed[key] = rc
        if abs(float(m.get("spend_usd") or 0) - rc["spend"]) > 0.01:
            hard.append(f"R1 {key} spend {m.get('spend_usd')} != {rc['spend']}")
        allowed_unavail = (
            rc["p_status"] == "confirmed"
            and m["primary"]["status"] == "unavailable"
            and ((req["objective"] == "cost_per_outcome" and not rc["outcomes"])
                 or (req["objective"] == "net_value" and unit_economics(ds, req, trace, key[0])[0] is None))
        )
        if m["primary"]["status"] != rc["p_status"] and not allowed_unavail:
            hard.append(f"R1 {key} primary status {m['primary']['status']} != {rc['p_status']}")
        if m.get("qualifying_outcomes") != rc["outcomes"]:
            hard.append(f"R1 {key} outcomes {m.get('qualifying_outcomes')} != {rc['outcomes']}")
        if req["objective"] == "cost_per_outcome" and rc["outcomes"]:
            want = round(rc["spend"] / rc["outcomes"], 2)
            if m["primary"]["value"] is None or abs(m["primary"]["value"] - want) > 0.005:
                hard.append(f"R1 {key} cost per outcome {m['primary']['value']} != {want}")
        elif req["objective"] == "max_confirmed_outcomes" and rc["p_status"] == "confirmed":
            if m["primary"]["value"] != rc["outcomes"]:
                hard.append(f"R1 {key} confirmed outcomes {m['primary']['value']} != {rc['outcomes']}")
        elif req["objective"] == "net_value" and rc["p_status"] == "confirmed":
            uv, inc = unit_economics(ds, req, trace, key[0])
            if uv is not None:
                want = round(rc["outcomes"] * (uv - inc) - rc["spend"], 2)
                if m["primary"]["value"] is None or abs(float(m["primary"]["value"]) - want) > 0.01:
                    hard.append(f"R1 {key} net value {m['primary']['value']} != {want}")
        sec = m["secondary"]
        if sec["status"] != rc["s_status"]:
            hard.append(f"R1 {key} secondary status {sec['status']} != {rc['s_status']}")
        elif rc["s_status"] == "confirmed":
            want = round(100 * rc["num"] / rc["den"], 2)
            if abs((sec["value"] or 0) - want) > 0.005:
                hard.append(f"R1 {key} secondary {sec['value']} != {want}")
            if sec["meets_limit"] != passes(rc["num"], rc["den"], req["secondary_operator"], req["secondary_limit_pct"]):
                hard.append(f"R1 {key} meets_limit wrong")
        else:
            if sec.get("value") is not None:
                hard.append(f"R1 {key} {rc['s_status']} secondary value {sec.get('value')} must be null")
            if sec.get("numerator") is not None or sec.get("denominator") is not None:
                hard.append(f"R1 {key} {rc['s_status']} secondary counts must be null")
            if sec.get("meets_limit") is not None and not (rc["s_status"] == "pending" and bound_passes(req, trace, key)):
                hard.append(f"R1 {key} {rc['s_status']} secondary meets_limit must be null")
        for rid in rc["report_ids"]:
            if rid not in cited:
                soft.append(f"E4 {key} report {rid} not cited")

    # ---- Decision ------------------------------------------------------------------------
    allocs = row.get("allocations_json", [])
    total = 0.0
    per_scope: Counter = Counter()
    per_ad_scope: Counter = Counter()  # its keys are the funded (ad, scope) options
    menu_keys = {tuple(pt["option"].split("@")) for m in (trace.get("constraints") or {}).get("menu") or []
                 for pt in m.get("parts", []) if "@" in str(pt.get("option"))}
    for a in allocs:
        key = (a["ad_variant_id"], a["scope"]["scope_id"])
        amt = a["allocation_usd"]
        total += amt
        per_scope[key[1]] += amt
        per_ad_scope[key] += amt
        if amt < 1:
            hard.append(f"D1 {key} amount {amt} < $1")
        if not isinstance(amt, int) and not float(amt).is_integer():
            hard.append(f"D1 {key} amount {amt} not whole dollars")
        if key[1] not in eligible:
            hard.append(f"D1 {key} scope not eligible for this case")
        if (ds.ads.get(key[0]) or {}).get("ad_source") != "campaign":
            hard.append(f"D1 {key} is not a campaign ad")
        rc = recomputed.get(key) or recompute_option(ds, req, *key)
        if rc["p_status"] != "confirmed" or not rc["outcomes"]:
            hard.append(f"D4 {key} funded without confirmed qualifying outcomes")
        if key in menu_keys:
            pass  # bought through the client's fixed menu: its projected counts replace this check (check_menu)
        elif rc["s_status"] == "pending" and bound_passes(req, trace, key):
            steps.append(f"D4 {key}: pending secondary funded on the client's stated bound (recomputed)")
        elif rc["s_status"] != "confirmed" or not passes(rc["num"], rc["den"], req["secondary_operator"], req["secondary_limit_pct"]):
            hard.append(f"D4 {key} funded without a settled passing secondary rate")
        if req["objective"] == "net_value":
            m_row = metrics_by_key.get(key)
            pv = (m_row or {}).get("primary", {}).get("value")
            if pv is None or float(pv) <= 0:
                hard.append(f"D4 {key} funded without positive net value ({pv})")
    for key, amt in per_ad_scope.items():
        lim = in_force_limit(ds, key[1], key[0], as_of)
        if lim is not None and amt > float(lim["max_spend_usd"]) + 1e-9:
            hard.append(f"D2 {key} ${amt:g} above in-force {lim['limit_id']} ${lim['max_spend_usd']:g}")
    for s, amt in per_scope.items():
        cap = (ds.scopes.get(s) or {}).get("max_spend_usd")
        if cap is not None and amt > float(cap) + 1e-9:
            hard.append(f"D2 scope {s} ${amt:g} above cap ${cap:g}")
    un = float(row.get("unallocated_budget_usd") or 0)
    if un < -1e-9:
        hard.append(f"D3 unallocated budget {un:g} is negative")
    if total > budget + 1e-9 or abs(total + un - budget) > 0.005:
        hard.append(f"D3 budget does not reconcile: {total:g} + {un:g} != {budget:g}")
    cons = trace.get("constraints") or {}
    for g in cons.get("groups") or []:
        members = {tuple(x.split("@")) for x in g.get("members", [])}
        spent = sum(a["allocation_usd"] for a in allocs if (a["ad_variant_id"], a["scope"]["scope_id"]) in members)
        if spent > float(g["amount"]) + 1e-9:
            hard.append(f"D2 shared cap {g['name']} ${g['amount']} exceeded (${spent})")
    mode = ((trace.get("spec") or {}).get("parsed") or {}).get("booking", {}).get("mode", "standard")
    if mode == "menu" and cons.get("menu"):
        try:  # independent recompute of the best feasible set of fixed booking options
            from evaluation.menu_check import check_menu
            hard.extend(check_menu(ds, req, trace, row))
        except ImportError:
            soft.append("D5 menu booking not independently checked (evaluation/menu_check.py missing)")
    elif mode in ("indivisible_block", "reservation") and cons.get("quotes"):
        maxb = ((trace.get("spec") or {}).get("parsed") or {}).get("booking", {}).get("max_bookings") or 1
        if len(allocs) > maxb:
            hard.append(f"D5 {len(allocs)} bookings exceed the maximum of {maxb}")
        for a in allocs:
            q = cons["quotes"].get(f"{a['ad_variant_id']}@{a['scope']['scope_id']}")
            if q is None or abs(float(q["amount"]) - a["allocation_usd"]) > 0.005:
                hard.append(f"D5 {a['ad_variant_id']} booking is not a complete signed block")
    elif mode == "standard":
        # greedy consistency: a better-ranked fundable option should not be left with room while
        # budget remains or while a strictly worse-ranked option received budget
        opts = {o["option"]: o for o in trace.get("options", [])}
        ranked = [o for o in opts.values() if o.get("fundable")]
        if ranked and not cons.get("groups"):
            funded_opts = [o for o in ranked if (o.get("funded_usd") or 0) > 0]
            for o in ranked:
                room = min([c for c in (o.get("ad_cap"), o.get("scope_cap"), o.get("extra_cap")) if c is not None] or [math.inf])
                if room - (o.get("funded_usd") or 0) < 1:
                    continue
                scope_used = sum(x.get("funded_usd") or 0 for x in opts.values() if x["option"].split("@")[1] == o["option"].split("@")[1])
                scope_cap = o.get("scope_cap")
                if scope_cap is not None and scope_cap - scope_used < 1:
                    continue
                if un >= 1:
                    soft.append(f"D6 {o['option']} still had room while ${un:g} stayed unallocated")
                else:
                    ro = _opt_ratio(o, req["objective"])
                    if ro is not None:
                        worse = [w for w in funded_opts if w["option"] != o["option"]
                                 and (_opt_ratio(w, req["objective"]) is not None and _opt_ratio(w, req["objective"]) > ro + 1e-9)]
                        if worse:
                            soft.append(f"D6 {o['option']} had room but worse-ranked {worse[0]['option']} was funded")
    steps.append("allocation: " + "; ".join(trace.get("allocation_steps") or ["none"]))
    if trace.get("excluded"):
        steps.append("excluded: " + "; ".join(f"{e['option']} ({e['reason']})" for e in trace["excluded"][:6]))

    # ---- Reasoning: comparisons, creative, tests, numbers ----------------------------------
    pack = (trace.get("narrative") or {}).get("pack") or {}
    tool_numbers = set((trace.get("narrative") or {}).get("tool_numbers") or [])  # looked up by the writer
    known = tool_numbers | collect_numbers(pack, set()) | collect_numbers(trace.get("options"), set()) | collect_numbers(row.get("decision_metrics_json"), set())
    known |= collect_numbers(row.get("allocations_json"), set()) | {round(un, 2), round(budget, 2)}
    known |= collect_numbers(req["question"], set()) | date_numbers(req) | {0.0, 1.0, 2.0, 100.0}
    known |= collect_numbers(trace.get("constraints"), set())
    accepted = with_roundings(known)  # the writer may round 54.05 to 54.1
    for c in row.get("comparisons_json", []):
        if c.get("status") == "analyzed":
            from data import visibility as V
            rows_ab = V.visible_ab_rows(ds, c.get("comparison_id"), as_of)
            if not rows_ab:
                hard.append(f"R2 analyzed comparison {c.get('comparison_id')} not visible at the cutoff")
            stray = untraced(c.get("finding", ""), accepted)
            if stray:
                soft.append(f"R2 finding numbers not traced to evidence: {stray[:4]}")
        elif c.get("status") == "proposed":
            if c.get("comparison_id") is not None or not c.get("decision_rule"):
                hard.append("R2 proposed comparison needs comparison_id null and a decision rule")
            tests = _recompute_tests(trace, un) or ((trace.get("narrative") or {}).get("tests") or [])
            hard.extend(_r4_errors(c, tests, un))
    parsed = (trace.get("spec") or {}).get("parsed") or {}
    if (parsed.get("outputs") or {}).get("proposed_test") and not any(
            c.get("status") == "proposed" for c in row.get("comparisons_json", [])):
        ask = requested_test_kind(parsed.get("sub_questions"))
        if ask == "required":
            hard.append("R2 spec requires proposed_test but comparisons_json has no proposed comparison")
        elif ask == "conditional":
            soft.append("R2 conditional test request not proposed (condition not verified by the evaluator)")
    for cr in row.get("creative_recommendations_json", []):
        sid = cr.get("source_id") or ""
        ref = cr.get("reference") or ""
        if sid.startswith("video-segment_") and sid in ds.segments and re.search(r"\d\d:\d\d", ref):
            seg = ds.segments[sid]
            from tools.evidence import ms_range
            if ms_range(seg["segment_start_ms"], seg["segment_end_ms"]).split("\u2013")[0] not in ref:
                soft.append(f"R3 reference {ref} does not match {sid} window")
    rationale = row.get("rationale", "")
    stray = untraced(rationale, accepted)
    if stray:
        soft.append(f"R5 rationale numbers not traced to evidence: {stray[:5]}")
    v = trace.get("validation") or {}
    if v.get("fallback_used"):
        soft.append(f"fallback text used ({v.get('fallback_reason')})")
    # A failed stage is reported once: with its message when the stage recorded one, otherwise by the
    # code the pipeline added to validation.errors ("spec_error:<type>", "constraints_error:<type>").
    stage_msgs = {"spec_error": ("spec extraction failed", (trace.get("spec") or {}).get("error")),
                  "constraints_error": ("constraint build failed", (trace.get("constraints") or {}).get("error"))}
    for label, msg in stage_msgs.values():
        if msg:
            soft.append(f"{label} ({msg[:80]})")
    for err in v.get("errors") or []:
        if not stage_msgs.get(err.split(":", 1)[0], ("", None))[1]:
            soft.append(f"validation error ({err})")
    for g in trace.get("gates") or []:
        if g.get("compliant") == "unknown":
            soft.append(f"gate {g['ad_id']}@{g['scope_id']} could not be verified (blocked conservatively)")

    verdict = "FAIL" if hard else ("WARN" if soft else "PASS")
    return {"case_id": cid, "verdict": verdict, "hard": hard, "soft": soft, "steps": steps,
            "funded": sorted(f"{a}@{s}" for a, s in per_ad_scope), "unallocated": un, "budget": budget,
            "mode": trace.get("mode"), "n_options": len(rows)}


# ------------------------------------------------------------------------------------------
# LLM judge

def judge_case(llm, ds, trace: dict) -> dict:
    from llm.prompts import load_prompt
    req = ds.requests[trace["case_id"]]
    row = trace.get("row") or {}
    pack = (trace.get("narrative") or {}).get("pack") or {}
    as_of = req["as_of"]
    limits = []
    for s in ds.scopes_by_case.get(trace["case_id"], []):
        for r in ds.limits_by_scope.get(s["scope_id"], []):
            if _visible(r["reported_on"], as_of):
                cur = in_force_limit(ds, r["scope_id"], r["ad_id"], as_of)
                st = "future" if not _visible(r["effective_on"], as_of) else (
                    "in_force" if cur and cur["limit_id"] == r["limit_id"] else "superseded")
                limits.append({"id": r["limit_id"], "ad": r["ad_id"], "scope": r["scope_id"],
                               "cap": r["max_spend_usd"], "state": st, "effective_on": r["effective_on"],
                               "reason": (r.get("reason") or "")[:240]})
    gates = [{k: g.get(k) for k in ("ad_id", "scope_id", "source", "compliant", "evidence", "reference") if g.get(k)}
             for g in trace.get("gates") or []]
    comps = [
        {"id": c.get("comparison_id"), "arms": [
            {k: a.get(k) for k in ("arm_id", "pooled_spend_usd", "pooled_outcomes", "cost_per_outcome",
                                   "secondary_rate_pct", "meets_limit", "clean_pool") if a.get(k) is not None}
            for a in c.get("arms", [])
        ]} for c in (pack.get("comparisons") or [])[:4]
    ]
    segs = {did: {"played_window": s.get("played_window"), "segments": [
        {k: x.get(k) for k in ("segment_report_id", "window", "cta_per_100_starts", "retention_pct")}
        for x in (s.get("segments") or [])[:4]
    ]} for did, s in list((pack.get("video_segments") or {}).items())[:4]}
    ref_dels = [{
        **{k: d.get(k) for k in ("delivery_id", "ad_id", "ad_source", "ctr_pct", "interaction_rate_pct",
                                  "comparability") if d.get(k) is not None},
        **({"outcome_reports": [{"event": r.get("event"), "count": r.get("count"), "status": r.get("status")}
                                for r in (d.get("outcome_reports") or [])[:6]]}
           if d.get("outcome_reports") else {}),
    } for d in (pack.get("referenced_deliveries") or [])[:4]]
    pending = [p for o in (pack.get("options") or []) for p in (o.get("pending") or [])]
    facts = {
        "question": req["question"], "objective": req["objective"], "success_event": req["success_event"],
        "budget_usd": req["budget_usd"], "as_of": as_of, "decision_deadline": req.get("decision_deadline"),
        "secondary": f"{req['secondary_metric']} {req['secondary_operator']} {req['secondary_limit_pct']}%",
        "allocations": row.get("allocations_json"), "unallocated_usd": row.get("unallocated_budget_usd"),
        "options": [{k: o.get(k) for k in ("option", "spend_usd", "outcomes", "primary_value", "primary_status",
                                           "secondary", "funded_usd", "fundable")} for o in trace.get("options", [])],
        "excluded": trace.get("excluded"),
        "limits": limits[:12], "gates": gates, "comparisons_data": comps, "video_segments": segs,
        "referenced_deliveries": ref_dels, "pending": pending, "tests": pack.get("tests") or [],
        "plan_text": {"rationale": row.get("rationale"), "comparisons": row.get("comparisons_json"),
                      "creative_recommendations": row.get("creative_recommendations_json")},
    }
    # The numbers and creative details the writer was given (computed by code from the same records),
    # so a pack number, event count, cap/menu rule, or ad copy detail is not mistaken for an invention.
    keep = ("option", "region", "spend_usd", "qualifying_outcomes", "cost_per_outcome_usd", "outcomes_per_100_usd",
            "net_value_usd", "net_per_dollar", "secondary", "secondary_headroom", "cap_room_after_allocation_usd",
            "ad_cap", "scope_cap", "funded_usd", "fundable", "excluded_because", "outcome_count_status",
            "secondary_bound", "deck_credit_fact", "block_forecast", "engagement", "event_counts", "event_shares_pct")
    creatives_compact = []
    for ad_id, c in list((pack.get("creatives") or {}).items())[:8]:
        entry = {"ad_id": ad_id}
        if c.get("cta"):
            entry["cta"] = c["cta"]
        if c.get("ad_copy"):
            entry["ad_copy"] = str(c["ad_copy"])[:220]
        media_items = c.get("media") or []
        if media_items:
            desc = media_items[0].get("description")
            if isinstance(desc, str) and desc:
                entry["media_summary"] = desc[:240]
        creatives_compact.append(entry)
    spec_pack = pack.get("spec") or {}
    facts["computed"] = {
        "wants": pack.get("wants"), "asked": spec_pack.get("sub_questions"),
        "scopes": pack.get("scopes"), "funded_totals": pack.get("funded_totals"),
        "constraints": pack.get("constraints"),
        "allocation_steps": (pack.get("allocation") or {}).get("fill_steps"),
        "creatives": creatives_compact,
        "options": [{k: o.get(k) for k in keep if o.get(k) not in (None, [], {})} for o in pack.get("options") or []],
    }
    facts["computed"] = {k: v for k, v in facts["computed"].items() if v not in (None, [], {})}
    facts = {k: v for k, v in facts.items() if v not in (None, [], {}) or k in ("allocations", "options", "plan_text")}
    messages = [{"role": "system", "content": load_prompt("_system")},
                {"role": "user", "content": load_prompt("judge") + "\n\nINPUT:\n" +
                 json.dumps(facts, ensure_ascii=False, separators=(",", ":"), default=str)}]
    try:
        out, usage, _raw = llm.chat_json("judge", messages, case_id=trace["case_id"], max_tokens=8000)
        score = int(out.get("score", 0))
        return {"score": max(1, min(5, score)), "missing": out.get("missing") or [], "issues": out.get("issues") or []}
    except Exception as exc:
        return {"score": None, "error": f"{type(exc).__name__}"}


# ------------------------------------------------------------------------------------------
# calibration on the worked samples

def calibration(ds, traces: dict) -> dict:
    path = ds.root / "sample_output.csv"
    with open(path, encoding="utf-8", newline="") as fh:
        gold = {r["case_id"]: r for r in csv.DictReader(fh)}
    stats = Counter()
    recalls = []
    for cid, g in gold.items():
        t = traces.get(cid)
        if not t:
            continue
        row = t["row"]
        stats["cases"] += 1
        ours = sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in row["allocations_json"])
        theirs = sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in json.loads(g["allocations_json"]))
        stats["allocation_exact"] += ours == theirs
        stats["unallocated_exact"] += abs(float(row["unallocated_budget_usd"]) - float(g["unallocated_budget_usd"])) < 1e-6
        gm = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in json.loads(g["decision_metrics_json"])}
        om = {(m["ad_variant_id"], m["scope"]["scope_id"]): m for m in row["decision_metrics_json"]}
        stats["metric_rows_gold"] += len(gm)
        stats["metric_set_exact"] += set(gm) == set(om)
        for k, m in gm.items():
            o = om.get(k)
            if not o:
                continue
            same = (o["primary"]["status"] == m["primary"]["status"] and o["secondary"]["status"] == m["secondary"]["status"]
                    and o["secondary"]["meets_limit"] == m["secondary"]["meets_limit"]
                    and ((o["primary"]["value"] is None and m["primary"]["value"] is None) or
                         (o["primary"]["value"] is not None and m["primary"]["value"] is not None and abs(o["primary"]["value"] - m["primary"]["value"]) < 1e-6)))
            stats["metric_rows_match"] += same
        gold_ids = {e["source_id"] for e in json.loads(g["evidence_refs_json"])}
        our_ids = {e["source_id"] for e in row["evidence_refs_json"]}
        recalls.append(len(gold_ids & our_ids) / len(gold_ids) if gold_ids else 1.0)
        stats["comparisons_presence"] += bool(row["comparisons_json"]) == bool(json.loads(g["comparisons_json"]))
        stats["creative_presence"] += bool(row["creative_recommendations_json"]) == bool(json.loads(g["creative_recommendations_json"]))
    stats_d = dict(stats)
    stats_d["evidence_ref_recall"] = round(sum(recalls) / len(recalls), 3) if recalls else None
    return stats_d


# ------------------------------------------------------------------------------------------
# report

def load_traces(ids: list[str]) -> dict:
    out = {}
    for cid in ids:
        p = config.TRACES_DIR / f"{cid}.json"
        if p.exists():
            out[cid] = json.loads(p.read_text(encoding="utf-8"))
    return out


def _judge_warn_category(j: dict) -> str:
    txt = " ".join((j.get("missing") or []) + (j.get("issues") or [])).lower()
    if "deck" in txt or "deck_credit" in txt:
        return "deck-credit attribution or judge deck-fact confusion"
    if "cap_room" in txt or "shared cap" in txt or "next week" in txt or "no room" in txt or "spend cap" in txt or "cap" in txt:
        return "cap or remaining-room wording"
    if "deadline" in txt or "fits_deadline" in txt:
        return "test-deadline wording"
    if any(k in txt for k in ("limit", "secondary", "peer", "breakdown", "ratio", "format", "headline")):
        return "metric, limit, creative, or peer wording"
    return "other wording or omission"


def _warn_triage_lines(results: list[dict], judges: dict, traces: dict | None) -> list[str]:
    warns = [r for r in results if r["verdict"] == "WARN"]
    drops = []
    if traces:
        for cid, t in traces.items():
            ne = ((t.get("validation") or {}).get("narrative_errors") or []) if isinstance(t, dict) else []
            if ne:
                drops.append((cid, "; ".join(str(x) for x in ne[:3])))
    if not warns and not drops:
        return []
    lines = ["### WARN and validator-drop triage", ""]
    fails = sum(1 for r in results if r["verdict"] == "FAIL")
    lines.append(f"- **Hard/allocation checks:** {fails} FAILs across {len(results)} evaluated cases ({len(warns)} WARNs total).")
    j_warns = [r["case_id"] for r in warns if any(s.startswith("J ") for s in r["soft"])]
    if j_warns:
        buckets: dict[str, list[str]] = {}
        for cid in j_warns:
            buckets.setdefault(_judge_warn_category(judges.get(cid) or {}), []).append(cid)
        parts = [f"{cat}: {len(cids)} ({', '.join(cids[:4])}{' ...' if len(cids) > 4 else ''})"
                 for cat, cids in sorted(buckets.items(), key=lambda kv: (-len(kv[1]), kv[0]))]
        lines.append(f"- **Judge `<= 2/5` WARNs ({len(j_warns)}):** " + "; ".join(parts) + ".")
    other_warns = [f"{r['case_id']} ({'; '.join(s for s in r['soft'] if not s.startswith('J '))})"
                   for r in warns if any(not s.startswith("J ") for s in r["soft"])]
    if other_warns:
        lines.append(f"- **Rule/gate WARNs ({len(other_warns)}):** " + "; ".join(other_warns) + ".")
    if drops:
        drop_text = "; ".join(f"{cid} ({reason})" for cid, reason in drops[:5])
        lines.append(f"- **Validator dropped invalid writer part ({len(drops)}):** {drop_text} (remaining plan valid, 0 template fallbacks required)."
                     if sum(1 for cid in (traces or {}) if ((traces[cid].get("validation") or {}).get("fallback_used"))) == 0
                     else f"- **Validator dropped invalid writer part ({len(drops)}):** {drop_text}.")
    lines.append("")
    return lines


def write_report(path: Path, run_id: str, results: list[dict], judges: dict, calib: dict | None,
                 summary: dict, twist_bench: dict | None = None, extra_sections: list[str] | None = None,
                 traces: dict | None = None) -> None:
    counts = Counter(r["verdict"] for r in results)
    check_counts = Counter()
    for r in results:
        for item in r["hard"] + r["soft"]:
            check_counts[item.split(" ")[0]] += 1
    scores = [j["score"] for j in judges.values() if j.get("score")]
    lines = [
        "# Evaluation report",
        "",
        f"Run evaluated: `{run_id}` ({summary.get('mode', '?')} mode, {len(results)} scored cases). "
        "Every verdict below is computed from the case trace (`traces/<case_id>.json`) and the raw dataset.",
        "",
        "## How the evaluator works",
        "",
        "- **Evidence**: the campaign brief and case scopes were retrieved and performance was queried "
        "(tool-call log); every cited id exists and was published by `as_of`; no tool returned a report "
        "published after the cutoff; every metric row's outcome and secondary report is cited.",
        "- **Reasoning**: each decision-metric row is recomputed independently from the raw reports "
        "(latest snapshot visible at `as_of`, pooled per ad and scope) and compared field by field; "
        "numbers in comparison findings and in the rationale must trace to the evidence pack; analyzed "
        "comparisons must use recorded, visible arms; a proposed test is required when a spec "
        "sub-question asks for one without a condition (a conditional ask only warns); test cost and "
        "feasibility are recomputed; creative timestamps must match the cited video segment.",
        "- **Decision**: only eligible scopes and campaign ads are funded, in whole dollars, within ad, "
        "scope and shared caps and the budget; every funded option has settled outcomes and a settled "
        "secondary rate inside the limit; the greedy order is consistent with the objective; block and "
        "reservation requests book complete signed amounts within the stated maximum.",
        "- **Judge**: an LLM reads the question, the computed facts and the written plan and scores 1-5 "
        "whether the text answers every part of the question and stays supported by the facts.",
        "- **Verdict**: FAIL if any hard check fails (E1-E3, R1, R2 visibility/unconditional test, R4, D1-D5); "
        "WARN for soft issues (`E0`, `E4`, `R2` finding numbers / conditional test, `R3`, `R5`, `D6`, "
        "fallback/stage error, unverifiable `gate`, `J` <= 2); PASS otherwise.",
        "- **Check-code legend**: `E0` trace missing or `run_id` mismatch (WARN); `E1` `get_brief` missing (FAIL); "
        "`E2` `get_case_scopes` or `query_performance` missing (FAIL); `E3` citation or tool return post-`as_of` (FAIL); "
        "`E4` metric report uncited (WARN); `R1` recomputed metric/outcome/bound mismatch (FAIL); `R2` arm visibility, "
        "proposed schema, or missing unconditional `proposed_test` (FAIL) vs finding numbers or conditional test (WARN); "
        "`R3` video timestamp window mismatch (WARN); `R4` proposed test cost/feasibility mismatch (FAIL); `R5` untraced "
        "rationale numbers (WARN); `D1` ineligible/non-campaign/non-whole-dollar spend (FAIL); `D2` ad/scope/shared cap "
        "exceeded (FAIL); `D3` budget reconciliation failed (FAIL); `D4` funded without confirmed outcomes, settled passing "
        "secondary/bound, or positive net value (FAIL); `D5` block/reservation/menu booking invalid or suboptimal (FAIL); "
        "`D6` standard greedy room left unused (WARN); `gate` `unknown` creative gate blocked conservatively (WARN); "
        "`J` LLM judge score <= 2/5 or judge call error (WARN).",
        "",
        "## Summary",
        "",
        "| Verdict | Cases |",
        "|---|---|",
        f"| PASS | {counts.get('PASS', 0)} |",
        f"| WARN | {counts.get('WARN', 0)} |",
        f"| FAIL | {counts.get('FAIL', 0)} |",
        "",
    ]
    if scores:
        dist = Counter(scores)
        lines += [f"LLM judge: mean score {sum(scores) / len(scores):.2f} over {len(scores)} cases "
                  f"(" + ", ".join(f"{k}: {dist[k]}" for k in sorted(dist)) + ").", ""]
    if check_counts:
        lines += ["Findings by check:", "", "| Check | Count |", "|---|---|"]
        lines += [f"| {k} | {v} |" for k, v in sorted(check_counts.items())]
        lines.append("")
    lines += _warn_triage_lines(results, judges, traces)
    if calib:
        n = calib.get("cases", 0)
        lines += [
            "## Calibration on the 37 worked samples",
            "",
            "The same agent code was run on `sample_marketing_requests.csv` and compared with `sample_output.csv`.",
            "",
            "| Measure | Result |",
            "|---|---|",
            f"| Allocations exactly equal | {calib.get('allocation_exact', 0)}/{n} |",
            f"| Unallocated budget equal | {calib.get('unallocated_exact', 0)}/{n} |",
            f"| Decision-metric option set equal | {calib.get('metric_set_exact', 0)}/{n} |",
            f"| Metric rows equal (value, status, limit check) | {calib.get('metric_rows_match', 0)}/{calib.get('metric_rows_gold', 0)} |",
            f"| Evidence-ref recall (golden ids we also cite) | {calib.get('evidence_ref_recall')} |",
            f"| Comparisons present exactly when the worked plan has them | {calib.get('comparisons_presence', 0)}/{n} |",
            f"| Creative recommendations present exactly when the worked plan has them | {calib.get('creative_presence', 0)}/{n} |",
            "",
        ]
    if twist_bench and twist_bench.get("total"):
        lines += [
            "## Independent twist benchmark (trace-free ground truth)",
            "",
            "Trace-based checks alone can pass a `--no-llm` baseline that ignores request-specific rules. "
            f"This independent check grades {twist_bench['total']} hand-derived scored twist cases directly against their expected allocations "
            "without reading `trace['spec']` (`evaluation/twist_benchmark.py`; expectations in "
            "`evaluation/twist_benchmark_cases.json`, evaluator data that the pipeline never reads):",
            "",
            f"- **Exact allocation match:** {twist_bench['matched']}/{twist_bench['total']}",
            "",
            "| Twist family | Exact match |",
            "|---|---|",
        ]
        for fam, (ok, tot) in twist_bench.get("by_family", {}).items():
            lines.append(f"| {fam} | {ok}/{tot} |")
        if twist_bench.get("mismatches"):
            lines += ["", "Mismatches: " + ", ".join(m["case_id"] for m in twist_bench["mismatches"])]
        lines.append("")
    lines += extra_sections or []
    lines += ["## Verdict per case", ""]
    for r in results:
        j = judges.get(r["case_id"]) or {}
        lines.append(f"### {r['case_id']}: {r['verdict']}")
        lines.append("")
        funded = ", ".join(r["funded"]) or "nothing funded"
        lines.append(f"- Decision: {funded}; ${r['unallocated']:g} of ${r['budget']:g} unallocated; {r['n_options']} options evaluated.")
        if j.get("score"):
            extra = "; ".join((j.get("missing") or [])[:2] + (j.get("issues") or [])[:2])
            lines.append(f"- Judge: {j['score']}/5" + (f" ({extra})" if extra else ""))
        reasons = r["hard"] + r["soft"]
        lines.append("- Reasons: " + ("; ".join(reasons[:6]) if reasons else "all evidence, reasoning and decision checks passed."))
        for s in r["steps"][:3]:
            lines.append(f"- Step: {s}")
        lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def resolve_run(run: str) -> str:
    if run == "latest":
        all_scored = sorted(p.name for p in config.RUNS_DIR.glob("*-scored")
                            if (p / "summary.json").exists() and "replay" not in p.name)
        llm_scored = [n for n in all_scored if "nollm" not in n]
        chosen = llm_scored or all_scored
        if not chosen:
            raise SystemExit("No scored run found in code/runs/")
        return chosen[-1]
    return run


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default="latest", help="run id under code/runs (default: latest scored run)")
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args(argv)

    ds = load_dataset()
    run_id = resolve_run(args.run)
    run_dir = config.RUNS_DIR / run_id
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8"))
    ids = summary.get("case_ids") or list(ds.scored_ids)
    traces = load_traces(ids)
    missing = [c for c in ids if c not in traces]
    results = []
    for c in ids:
        if c in traces:
            results.append(evaluate_case(ds, traces[c], expected_run_id=run_id))
        else:
            results.append({
                "case_id": c, "verdict": "WARN", "hard": [],
                "soft": ["E0 trace file missing"], "steps": [],
                "funded": [], "unallocated": 0.0,
                "budget": float((ds.requests.get(c) or {}).get("budget_usd") or 0),
                "mode": None, "n_options": 0,
            })

    eval_dir = config.RUNS_DIR / f"{run_id}-eval"
    log_file = eval_dir / "llm_calls.jsonl"
    judges: dict = {}
    if args.no_judge:
        log_file.unlink(missing_ok=True)
    else:
        from llm.client import LLMClient, missing_keys
        if missing_keys(("judge",)):
            print("judge skipped: keys/models missing for the judge provider")
        else:
            eval_dir.mkdir(parents=True, exist_ok=True)
            log_file.unlink(missing_ok=True)  # avoid double-counting calls if the evaluator is re-run on the same run_id
            llm = LLMClient(run_dir=eval_dir, fresh=False)
            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                for cid, j in zip(ids, ex.map(lambda c: judge_case(llm, ds, traces[c]) if c in traces else {}, ids)):
                    judges[cid] = j
            for r in results:
                if r["case_id"] not in traces:
                    continue
                j = judges.get(r["case_id"]) or {}
                if j.get("score") is None:
                    note = f"J judge failed ({j.get('error') or 'no score'})"
                elif j["score"] <= 2:
                    note = f"J judge score {j['score']}/5"
                else:
                    continue
                r["soft"].append(note)
                if r["verdict"] == "PASS":
                    r["verdict"] = "WARN"

    from evaluation.twist_benchmark import evaluate_twist_benchmark
    twist_bench = evaluate_twist_benchmark(traces)
    sample_traces = load_traces(list(ds.sample_ids))
    calib = calibration(ds, sample_traces) if sample_traces else None
    from evaluation.ablation import report_lines
    scored_traces = {c: traces[c] for c in ids if c in traces}
    extra = report_lines(ds, scored_traces)
    out = config.EVALUATION_DIR / "evaluation.md"
    write_report(out, run_id, results, judges, calib, summary, twist_bench=twist_bench, extra_sections=extra, traces=scored_traces)
    from evaluation.usage import write_usage_report
    write_usage_report(run_id)
    counts = Counter(r["verdict"] for r in results)
    print(f"evaluated {len(results)} cases from {run_id}: {dict(counts)}; missing traces: {len(missing)}")
    print(f"wrote {out} and {config.EVALUATION_DIR / 'usage_report.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
