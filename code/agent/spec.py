"""LLM role A: request -> RequestSpec, then code-checked translation into allocation constraints.

The LLM extracts rules and terms from the question and the limit reasons; code verifies every
id, amount and date against the data before anything is applied, and ignores terms that are not
in force at as_of.
"""
from __future__ import annotations

import datetime as dt
import json
import re

from agent.schemas import RequestSpec
from data import visibility as V
from data.loader import id_num
from llm.prompts import load_prompt
from tools.allocate import Constraints

_ID_RE = re.compile(r"\b(?:delivery|ad|ab-test|scope|arm)_\d+\b")
_NUM_RE = re.compile(r"\d+(?:,\d{3})*(?:\.\d+)?")
_BOOKING_TEXT = re.compile(r"signed (?:indivisible )?booking|full \$[\d.,]+ booking|block price|reservation|signed quote", re.I)


def _date_ok(s: str | None) -> str | None:
    if not s:
        return None
    try:
        return dt.date.fromisoformat(str(s)[:10]).isoformat()
    except ValueError:
        return None


def _numbers_in(text: str) -> set[float]:
    return {float(m.replace(",", "")) for m in _NUM_RE.findall(text or "")}


def _has_number(nums: set[float], value: float | None) -> bool:
    return value is not None and any(abs(n - float(value)) < 1e-6 for n in nums)


def _in_nums(x, nums: set[float]) -> bool:
    return x is None or _has_number(nums, x)


def _compact(obj):
    if isinstance(obj, dict):
        return {k: _compact(v) for k, v in obj.items() if v not in (None, "", [], {})}
    if isinstance(obj, list):
        return [_compact(v) for v in obj]
    return obj


def case_comparisons(ds, req: dict) -> list[str]:
    """Visible comparison ids touching the case's deliveries or named in the question."""
    ids = set(re.findall(r"ab-test_\d+", req["question"]))
    named_deliveries = set(re.findall(r"delivery_\d+", req["question"]))
    for s in ds.scopes_by_case.get(req["case_id"], []):
        for d in ds.deliveries_by_scope.get(s["scope_id"], []):
            for r in ds.ab_by_delivery.get(d["delivery_id"], []):
                ids.add(r["comparison_id"])
    for did in named_deliveries:
        for r in ds.ab_by_delivery.get(did, []):
            ids.add(r["comparison_id"])
    return sorted([c for c in ids if V.visible_ab_rows(ds, c, req["as_of"])], key=id_num)


def spec_input(ds, req: dict, tc, scopes: list[dict], limits: list[dict] | None = None) -> dict:
    brief = ds.brief_for(req["campaign_id"])
    ads = {a["ad_id"]: a for a in ds.ads_by_campaign.get(req["campaign_id"], [])}
    for s in ds.scopes_by_case.get(req["case_id"], []):
        for d in ds.deliveries_by_scope.get(s["scope_id"], []):
            if d["ad_id"] in ds.ads:
                ads.setdefault(d["ad_id"], ds.ads[d["ad_id"]])
    for aid in re.findall(r"\bad_\d+\b", req["question"]):
        if aid in ds.ads:
            ads.setdefault(aid, ds.ads[aid])
    if limits is None:
        limits = []
        for s in scopes:
            limits.extend(tc.call("get_ad_limits", scope_id=s["scope_id"]))
    comps = []
    for cid in case_comparisons(ds, req):
        rows = V.visible_ab_rows(ds, cid, req["as_of"])
        arms: dict = {}
        for r in rows:
            arms.setdefault(r["arm_id"], []).append(r["delivery_id"])
        comps.append({"comparison_id": cid, "arms": arms, "changed_element": (rows[0].get("changed_element") or "")[:300]})
    return _compact({
        "request": {k: req.get(k) for k in ("case_id", "campaign_id", "as_of", "decision_deadline", "budget_usd",
                                            "objective", "success_event", "outcome_value_usd", "incentive_cost_usd",
                                            "secondary_metric", "secondary_operator", "secondary_limit_pct", "question")},
        "brief": (brief.text[:2500] if brief else None),
        "scopes": [{k: s.get(k) for k in ("scope_id", "region", "audience", "platform", "channel", "language",
                                          "eligible", "max_spend_usd")} for s in scopes],
        "ads": [{"ad_id": a["ad_id"], "source": a.get("ad_source"), "brand": a.get("brand"),
                 "copy": (a.get("ad_copy") or "")[:240], "cta": a.get("cta"),
                 "media": [("video" if p.lower().endswith(".mp4") else "image") for p in a.get("media_paths") or []]}
                for a in sorted(ads.values(), key=lambda a: id_num(a["ad_id"]))],
        "limits": [{k: l.get(k) for k in ("limit_id", "scope_id", "ad_id", "max_spend_usd", "effective_on",
                                          "reported_on", "state", "reason")} for l in limits],
        "comparisons": comps,
    })


def extract_spec(rc, req: dict, tc, scopes: list[dict], limits: list[dict] | None = None) -> tuple[RequestSpec, dict]:
    payload = spec_input(rc.ds, req, tc, scopes, limits=limits)
    messages = [{"role": "system", "content": load_prompt("_system")},
                {"role": "user", "content": load_prompt("spec_extract") + "\n\nINPUT:\n" +
                 json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str)}]
    spec, usage, raw = rc.llm.chat_json("spec", messages, validator=RequestSpec.model_validate,
                                        case_id=req["case_id"], max_tokens=32000)
    spec, notes = sanitize_spec(rc.ds, req, spec)
    missed = unaccounted_amounts(req, spec, scopes=scopes, limits=limits)
    review = {"unaccounted_amounts": [a for a, _ in missed]}
    if missed:
        # Self-check: a dollar amount the client wrote that the spec never uses is often a missed
        # term (a per-arm test price, a fee, a signed quote). Ask once; keep only if it improves coverage.
        listing = "\n".join(f"- ${a:g} (context: \"...{ctx}...\")" for a, ctx in missed)
        follow = messages + [{"role": "assistant", "content": raw[:8000]},
                             {"role": "user", "content": "These dollar amounts in the client's question are not used "
                              "anywhere in your spec:\n" + listing + "\nIf one of them is a term the spec should carry "
                              "(a test price per arm, a fee, a signed quote, a cap, a value per outcome, an incentive), "
                              "return the corrected full spec JSON. If none is, return the same spec unchanged."}]
        try:
            spec2, usage2, raw2 = rc.llm.chat_json("spec", follow, validator=RequestSpec.model_validate,
                                                   case_id=req["case_id"], max_tokens=32000, repairs=0)
            usage = usage + usage2
            spec2, notes2 = sanitize_spec(rc.ds, req, spec2)
            after = [a for a, _ in unaccounted_amounts(req, spec2, scopes=scopes, limits=limits)]
            review["after"] = after
            if len(after) < len(missed):
                spec, raw, notes = spec2, raw2, notes + notes2
                review["adopted"] = True
        except Exception as exc:  # keep the first spec
            review["error"] = type(exc).__name__
    return spec, {"raw": raw, "parsed": spec.model_dump(), "sanity_notes": notes, "usage": usage,
                  "input_chars": len(messages[1]["content"]), "amount_review": review}


_AMOUNT_RE = re.compile(r"(?<!per )\$\s?(\d[\d,]*(?:\.\d+)?)")  # "per $100" is a rate unit, not a term


def unaccounted_amounts(req: dict, spec: RequestSpec, scopes: list[dict] | None = None,
                        limits: list[dict] | None = None) -> list[tuple[float, str]]:
    """Dollar amounts in the question that the spec, request columns, and visible caps do not use."""
    from tools.numbers import collect_numbers
    used = collect_numbers(spec.model_dump(exclude={"sub_questions", "extra_outputs", "notes"}), set())
    for k in ("budget_usd", "outcome_value_usd", "incentive_cost_usd"):
        try:
            used.add(round(float(req.get(k)), 2))
        except (TypeError, ValueError):
            pass
    for s in scopes or []:
        if s.get("max_spend_usd") is not None:
            used.add(round(float(s["max_spend_usd"]), 2))
    for lim in limits or []:
        if lim.get("max_spend_usd") is not None:
            used.add(round(float(lim["max_spend_usd"]), 2))
    q = req["question"]
    out, seen = [], set()
    for m in _AMOUNT_RE.finditer(q):
        a = float(m.group(1).replace(",", ""))
        if round(a, 2) not in used and a not in seen:
            seen.add(a)
            out.append((a, q[max(0, m.start() - 70): m.end() + 50].replace('"', "'")))
    return out


def _source_text(ds, req: dict, source: str | None) -> tuple[str, dict | None]:
    if source and source.startswith("ad-limit_"):
        lim = ds.limits.get(source)
        if lim is not None and V.visible(lim["reported_on"], req["as_of"]):
            return lim.get("reason") or "", lim
        return "", None
    return req["question"], None


def _sanitize_referenced(ds, req: dict, spec: RequestSpec) -> None:
    ref = spec.referenced
    ref.deliveries = [d for d in dict.fromkeys(ref.deliveries)
                      if d in ds.deliveries and V.visible(ds.deliveries[d]["delivery_date"], req["as_of"])]
    for d in re.findall(r"delivery_\d+", req["question"]):
        if d in ds.deliveries and d not in ref.deliveries and V.visible(ds.deliveries[d]["delivery_date"], req["as_of"]):
            ref.deliveries.append(d)
    ref.ads = [a for a in dict.fromkeys(ref.ads) if a in ds.ads]
    ref.comparisons = [c for c in dict.fromkeys(ref.comparisons) if V.visible_ab_rows(ds, c, req["as_of"])]
    ref.scopes = [s for s in dict.fromkeys(ref.scopes) if s in ds.scopes]


def _sanitize_unit_values(ds, req: dict, spec: RequestSpec, notes: list[str]) -> None:
    # unit values: must appear in their source; limit-sourced terms take the limit's own dates
    kept = []
    for uv in spec.unit_values:
        text, lim = _source_text(ds, req, uv.source)
        if uv.value_usd is None or uv.value_usd <= 0:
            notes.append(f"dropped unit value {uv.value_usd}: not positive")
            continue
        if not _has_number(_numbers_in(text), uv.value_usd):
            notes.append(f"dropped unit value {uv.value_usd} ({uv.source}): number not found in its source")
            continue
        if uv.ad_id and uv.ad_id not in ds.ads:
            uv.ad_id = None
        if lim is not None:
            if V.is_superseded_limit(ds, lim, req["as_of"]):
                notes.append(f"dropped superseded unit value {uv.value_usd} ({uv.source})")
                continue
            uv.effective_on = lim["effective_on"]
            uv.ad_id = uv.ad_id or lim["ad_id"]
        else:
            uv.effective_on = _date_ok(uv.effective_on)
        kept.append(uv)
    spec.unit_values = kept


def _sanitize_shared_caps(ds, req: dict, spec: RequestSpec, case_scopes: set[str], notes: list[str]) -> None:
    caps = []
    for sc in spec.shared_caps:
        text, lim = _source_text(ds, req, sc.source)
        if sc.amount_usd is None or sc.amount_usd < 0 or not _has_number(_numbers_in(text), sc.amount_usd):
            notes.append(f"dropped shared cap {sc.amount_usd} ({sc.source}): amount not found in its source")
            continue
        if V.is_superseded_limit(ds, lim, req["as_of"]):
            notes.append(f"dropped superseded shared cap {sc.amount_usd} ({sc.source})")
            continue
        sc.ad_ids = [a for a in sc.ad_ids if a in ds.ads]
        sc.scope_ids = [s for s in sc.scope_ids if s in case_scopes]
        sc.effective_on = lim["effective_on"] if lim is not None else _date_ok(sc.effective_on)
        if not sc.ad_ids and not sc.scope_ids:
            notes.append("dropped shared cap without members")
            continue
        caps.append(sc)
    spec.shared_caps = caps


def _sanitize_exclusions(ds, req: dict, spec: RequestSpec, case_scopes: set[str], notes: list[str]) -> None:
    clean = []
    for e in spec.exclusions:
        if not ((e.ad_id is None or e.ad_id in ds.ads)
                and (e.scope_id is None or e.scope_id in case_scopes) and (e.ad_id or e.scope_id)):
            continue
        if (e.source or "").startswith("ad-limit_"):
            lim = ds.limits.get(e.source)
            if lim is None or not V.visible(lim["reported_on"], req["as_of"]) or not V.visible(lim["effective_on"], req["as_of"]):
                notes.append(f"dropped non-active limit exclusion ({e.source})")
                continue
            if V.is_superseded_limit(ds, lim, req["as_of"]):
                notes.append(f"dropped superseded limit exclusion ({e.source})")
                continue
            if e.ad_id is None and lim.get("ad_id"):
                if float(lim.get("max_spend_usd") or 0) > 0:
                    notes.append(f"dropped limit exclusion ({e.source}): creative gate checks compliance for positive cap")
                    continue
                e.ad_id = lim["ad_id"]
            if e.scope_id is None and lim.get("scope_id"):
                e.scope_id = lim["scope_id"]
        clean.append(e)
    spec.exclusions = clean


def _sanitize_booking(ds, req: dict, spec: RequestSpec, case_scopes: set[str], q_nums: set[float], notes: list[str]) -> None:
    clean_quotes = []
    for q in spec.booking.quotes:
        if not (q.ad_id in ds.ads and q.amount_usd and q.amount_usd > 0
                and (q.scope_id is None or q.scope_id in case_scopes)):
            continue
        if not (q.source or "").startswith("ad-limit_"):
            text, _lim = _source_text(ds, req, q.source)
            if not _has_number(_numbers_in(text), q.amount_usd):
                notes.append(f"dropped quote {q.amount_usd} ({q.source}): amount not found in its source")
                continue
        clean_quotes.append(q)
    spec.booking.quotes = clean_quotes
    if spec.booking.max_bookings is not None and spec.booking.max_bookings < 1:
        spec.booking.max_bookings = None

    # fixed booking menu: every amount and count must be written in the question
    clean_menu = []
    for m in spec.booking.menu:
        bad = None
        for p in m.parts:
            if p.ad_id not in ds.ads or not p.amount_usd or p.amount_usd <= 0:
                bad = "unknown ad or no amount"
            elif p.scope_id not in case_scopes:
                where = sorted({s for s in case_scopes for d in V.visible_deliveries(ds, s, req["as_of"])
                                if d["ad_id"] == p.ad_id})
                if len(where) == 1:
                    p.scope_id = where[0]
                else:
                    bad = f"no single case scope for {p.ad_id}"
            if bad is None and p.projected_outcomes is None:
                bad = "no projected outcomes stated (a signed block is projected by code, not a menu)"
            if bad is None and not all(_in_nums(v, q_nums) for v in (p.amount_usd, p.projected_outcomes,
                                                                     p.projected_secondary_events, p.projected_secondary_base)):
                bad = "an amount or projected count is not in the question"
            if bad:
                break
        if bad or not m.parts:
            notes.append(f"dropped menu option {m.name!r}: {bad or 'no parts'}")
            continue
        clean_menu.append(m)
    names = {m.name for m in clean_menu}
    for m in clean_menu:  # overlap works both ways
        m.excludes = [e for e in dict.fromkeys(m.excludes) if e in names and e != m.name]
    for m in clean_menu:
        for e in m.excludes:
            other = next(o for o in clean_menu if o.name == e)
            if m.name not in other.excludes:
                other.excludes.append(m.name)
    spec.booking.menu = clean_menu
    if not _in_nums(spec.booking.menu_scope_limit_pct, q_nums):
        notes.append(f"dropped per-scope menu limit {spec.booking.menu_scope_limit_pct}: not in the question")
        spec.booking.menu_scope_limit_pct = None
    if spec.booking.mode == "menu" and not clean_menu:
        # fixed bookings without stated projections are signed blocks: book a complete one, projected by code
        notes.append("menu booking without a usable option (no stated projections); treated as signed blocks")
        spec.booking.mode = "indivisible_block"


def _sanitize_secondary_bounds(ds, req: dict, spec: RequestSpec, case_scopes: set[str], q_nums: set[float], notes: list[str]) -> None:
    clean_bounds = []
    for b in spec.secondary_bounds:
        if b.ad_id is None:
            pending_ads = sorted({
                d["ad_id"]
                for s in case_scopes
                for d in V.visible_deliveries(ds, s, req["as_of"])
                if (ds.ads.get(d["ad_id"]) or {}).get("ad_source") == "campaign"
                and V.latest_secondary(ds, d["delivery_id"], req["secondary_metric"], req["as_of"])[1] == V.PENDING
            })
            if len(pending_ads) == 1:
                b.ad_id = pending_ads[0]
        if b.ad_id not in ds.ads:
            notes.append(f"dropped secondary bound for unknown ad {b.ad_id}")
            continue
        if b.scope_id is not None and b.scope_id not in case_scopes:
            b.scope_id = None
        counts_ok = (b.denominator is not None and b.adjudicated_events is not None
                     and _in_nums(b.denominator, q_nums) and _in_nums(b.adjudicated_events, q_nums)
                     and (b.max_events_per_unresolved == 1 or _in_nums(b.max_events_per_unresolved, q_nums)))
        if counts_ok and b.unresolved is not None and not _in_nums(b.unresolved, q_nums):
            # "two are unresolved" is written in words: accept it when it is denominator - adjudicated
            counts_ok = (b.adjudicated is not None and _in_nums(b.adjudicated, q_nums)
                         and abs(float(b.denominator) - float(b.adjudicated) - float(b.unresolved)) < 1e-6)
        if counts_ok and b.unresolved is None:
            counts_ok = b.adjudicated is not None and _in_nums(b.adjudicated, q_nums)
        if not counts_ok:
            notes.append(f"dropped secondary bound for {b.ad_id}: its counts are not all in the question")
            continue
        clean_bounds.append(b)
    spec.secondary_bounds = clean_bounds


def _sanitize_tests(ds, spec: RequestSpec) -> None:
    for opt in spec.test.options:
        opt.start_date = _date_ok(opt.start_date)
        for fld in ("per_arm_media_usd", "one_time_fee_usd", "total_cost_usd", "per_arm_per_day"):
            v = getattr(opt, fld)
            if v is not None and v < 0:
                setattr(opt, fld, None if fld != "one_time_fee_usd" else 0.0)
        if opt.scope_id and opt.scope_id not in ds.scopes:
            opt.scope_id = None
    spec.test.result_needed_by = _date_ok(spec.test.result_needed_by)


def sanitize_spec(ds, req: dict, spec: RequestSpec) -> tuple[RequestSpec, list[str]]:
    notes: list[str] = []
    case_scopes = {s["scope_id"] for s in ds.scopes_by_case.get(req["case_id"], [])}
    q_nums = _numbers_in(req["question"])
    _sanitize_referenced(ds, req, spec)
    _sanitize_unit_values(ds, req, spec, notes)
    _sanitize_shared_caps(ds, req, spec, case_scopes, notes)
    _sanitize_exclusions(ds, req, spec, case_scopes, notes)
    _sanitize_booking(ds, req, spec, case_scopes, q_nums, notes)
    _sanitize_secondary_bounds(ds, req, spec, case_scopes, q_nums, notes)
    _sanitize_tests(ds, spec)
    if spec.incentive_per_outcome_usd is not None and spec.incentive_per_outcome_usd < 0:
        spec.incentive_per_outcome_usd = None
    return spec, notes


def _apply_shared_caps(spec: RequestSpec, options, as_of: str, cons: Constraints, notes: dict) -> None:
    groups: dict = {}
    for sc in spec.shared_caps:
        if sc.effective_on and sc.effective_on > as_of:
            notes["warnings"].append(f"shared cap ${sc.amount_usd:g} effective {sc.effective_on} ignored (after the cutoff)")
            continue
        gkey = (tuple(sorted(sc.ad_ids)), tuple(sorted(sc.scope_ids)))
        prev = groups.get(gkey)
        if prev is None or (sc.effective_on or "") >= (prev.effective_on or ""):
            groups[gkey] = sc
    for (ads, scopes), sc in groups.items():
        members = {o.key for o in options if (not ads or o.ad_id in ads) and (not scopes or o.scope_id in scopes)}
        if not members:
            continue
        name = "+".join(ads or scopes)
        cons.groups.append({"name": name, "members": members, "amount": float(sc.amount_usd), "source": sc.source})
        notes["groups"].append({"name": name, "amount": sc.amount_usd, "effective_on": sc.effective_on,
                                "source": sc.source, "members": sorted(f"{a}@{s}" for a, s in members)})


def _apply_blocks(ds, as_of: str, spec: RequestSpec, options, cons: Constraints, notes: dict) -> None:
    mode = spec.booking.mode
    cons.mode = mode
    cons.max_bookings = spec.booking.max_bookings or 1
    keys_by_ad: dict = {}
    for o in options:
        keys_by_ad.setdefault(o.ad_id, []).append(o.key)
    for q in spec.booking.quotes:
        for key in keys_by_ad.get(q.ad_id, []):
            if q.scope_id and key[1] != q.scope_id:
                continue
            amount, src = float(q.amount_usd), q.source
            cur = V.limit_in_force(ds, key[1], key[0], as_of)
            if src.startswith("ad-limit_"):
                src_row = ds.limits.get(src)
                if cur is None or float(cur["max_spend_usd"]) <= 0:
                    notes["warnings"].append(f"quote {src} for {key[0]}@{key[1]} is not in force; skipped")
                    continue
                if src_row is not None and not V.visible(src_row["effective_on"], as_of) and not _BOOKING_TEXT.search(cur.get("reason") or ""):
                    notes["warnings"].append(f"future quote {src} for {key[0]}@{key[1]} ignored (in-force limit is not a booking quote)")
                    continue
                if cur["limit_id"] != src or abs(float(cur["max_spend_usd"]) - amount) > 0.005:
                    notes["warnings"].append(f"quote for {key[0]}@{key[1]} replaced by in-force {cur['limit_id']} ${cur['max_spend_usd']:g}")
                    amount, src = float(cur["max_spend_usd"]), cur["limit_id"]
            cons.quotes[key] = (amount, src)
    for o in options:
        if o.key in cons.quotes:
            continue
        cur = V.limit_in_force(ds, o.scope_id, o.ad_id, as_of)
        if cur is not None and _BOOKING_TEXT.search(cur.get("reason") or "") and float(cur["max_spend_usd"]) > 0:
            cons.quotes[o.key] = (float(cur["max_spend_usd"]), cur["limit_id"])
    notes["quotes"] = {f"{a}@{s}": {"amount": v[0], "source": v[1]} for (a, s), v in cons.quotes.items()}
    if not cons.quotes:
        notes["warnings"].append(f"booking mode {mode} without any in-force quote; standard fill used")
        cons.mode = "standard"


def _apply_menu(spec: RequestSpec, options, cons: Constraints, notes: dict) -> None:
    option_keys = {o.key for o in options}
    menu = []
    for m in spec.booking.menu:
        parts = [{"key": (p.ad_id, p.scope_id), "amount": float(p.amount_usd), "outcomes": p.projected_outcomes,
                  "sec_events": p.projected_secondary_events, "sec_base": p.projected_secondary_base}
                 for p in m.parts]
        missing = [f"{a}@{s}" for (a, s) in (pt["key"] for pt in parts) if (a, s) not in option_keys]
        if missing:
            notes["warnings"].append(f"menu option {m.name!r} skipped: {', '.join(missing)} is not an option of this case")
            continue
        menu.append({"name": m.name, "parts": parts, "excludes": set(m.excludes), "max_count": m.max_count})
    if not menu:
        notes["warnings"].append("menu booking without a usable option; standard fill used")
        return
    cons.mode, cons.menu = "menu", menu
    cons.menu_combined = bool(spec.booking.menu_combined_secondary)
    cons.menu_scope_limit_pct = spec.booking.menu_scope_limit_pct
    notes["menu"] = [{"name": m["name"], "excludes": sorted(m["excludes"]), "max_count": m["max_count"],
                      "parts": [{"option": f"{pt['key'][0]}@{pt['key'][1]}", **{k: v for k, v in pt.items() if k != "key"}}
                                for pt in m["parts"]]} for m in menu]


def spec_to_constraints(rc, req: dict, spec: RequestSpec, options, tc) -> tuple[Constraints, dict]:
    ds = rc.ds
    as_of = req["as_of"]
    cons = Constraints()
    notes: dict = {"warnings": [], "excluded": [], "groups": [], "quotes": {}, "gates": []}

    for e in spec.exclusions:
        for o in options:
            if (e.ad_id and o.ad_id != e.ad_id) or (e.scope_id and o.scope_id != e.scope_id):
                continue
            cons.excluded[o.key] = f"request rule: {e.reason}"
            notes["excluded"].append({"option": o.label, "reason": e.reason, "source": e.source})

    _apply_shared_caps(spec, options, as_of, cons, notes)

    if spec.booking.mode in ("indivisible_block", "reservation"):
        _apply_blocks(ds, as_of, spec, options, cons, notes)
    elif spec.booking.mode == "menu" and spec.booking.menu:
        _apply_menu(spec, options, cons, notes)

    # creative gates: judge only options that could otherwise be funded (or that a menu option buys)
    from agent.gates import gate_candidates, judge_gates
    from tools.allocate import exclusion_reason, option_caps
    menu_keys = {pt["key"] for m in cons.menu for pt in m["parts"]}
    live = [o for o in options
            if exclusion_reason(o, option_caps(ds, req, o, cons), req, cons) is None or o.key in menu_keys]
    cands = gate_candidates(ds, req, live, spec)
    if cands:
        verdicts = judge_gates(rc, req, cands, tc)
        notes["gates"] = verdicts
        for v in verdicts:
            key = (v["ad_id"], v["scope_id"])
            if v["compliant"] == "false":
                cons.extra_caps[key] = (0.0, f"{v['source']} placement rule not met")
            elif v["compliant"] != "true":
                cons.extra_caps[key] = (0.0, f"{v['source']} placement rule could not be verified")
    return cons, notes
