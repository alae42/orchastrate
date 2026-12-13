"""Creative gates: placement rules that say what an ad must show or say (from in-force limit
reasons or the question). Code finds the rules; the LLM judges each ad against its creative
description; a 'false' or 'unknown' verdict blocks that (ad, scope) today (cap 0)."""
from __future__ import annotations

import functools
import hashlib
import json
import re

import config
from data import visibility as V
from data.loader import id_num
from tools import evidence as E

RULE_CHECKS_FILE = config.CACHE_DIR / "rule_checks.json"


def rule_check_key(ad_id: str, requirement: str, window: str) -> str:
    """Key of one targeted media check (creative_cache/rule_checks.py) for an ad, a rule and the
    part of the video that played ("" when the whole creative counts)."""
    return hashlib.sha256(json.dumps([ad_id, requirement, window]).encode("utf-8")).hexdigest()[:16]


@functools.lru_cache(maxsize=1)
def rule_checks() -> dict:
    try:
        return json.loads(RULE_CHECKS_FILE.read_text(encoding="utf-8")).get("checks", {})
    except (OSError, ValueError):
        return {}


def visual_check(ds, req: dict, cand: dict) -> dict | None:
    """The cached answer of a vision model that saw this ad's media and was asked this rule."""
    window = ""
    if cand.get("played_window_only"):
        window = (played_window(ds, req, cand["scope_id"], cand["ad_id"]) or {}).get("window") or ""
    hit = rule_checks().get(rule_check_key(cand["ad_id"], cand["requirement"], window))
    if not hit:
        return None
    return {k: hit.get(k) for k in ("compliant", "evidence", "reference", "played_window", "crop", "model") if hit.get(k)}

_BOILER = [re.compile(p, re.I) for p in (
    r"^Placement approval for this variant and segment\.?$",
    r"^Current signed spend clearance for this placement\.?$",
    r"^Current approved ceiling for this delivery line\.?$",
    r"^Signed trafficking handoff for both trial variants in this placement\.?$",
    r"^The approved package uses the delivered ad and its associated asset, caption, and CTA\.?$",
    r"^Approved local backup capacity\.?$",
    r"^Availability is local and cannot be transferred\.?$",
    r"^Signed placement clearance for the current rollout\.?$",
    r"^Revised placement clearance after the next inventory check\.?$",
    r"^Provisional clearance before the placement review\.?$",
    r"^Earlier provisional (allocation limit|booking quote)\.?$",
    r"^Next allocation window after the current booking closes\.?$",
    r"^The signed quote supersedes it\.?$",
    r"^Cross-check this unit against the same placement sign-off\.?$",
    r"^Signed account finance terms for this full \$[\d.,]+ booking\.?$",
    r"^Contribution is \$[\d.,]+ per qualifying order.*$",
    r"^Next-cycle finance revision.*$",
    r"^Not approved for the current booking\.?$",
    r"^Use these terms for this reservation only\.?$",
    r"^Signed indivisible booking for the next flight.*$",
    r"^This is the full block price, not a per-arm test fee\.?$",
    r"^Capacity is already included in the quote\.?$",
    r"^No partial placement\.?$",
    r"^Updated operations approval for .*$",
    r"^(Boston|[A-Z][a-z]+) operations cleared up to \$[\d.,]+ .*$",
    r"^The available stock supports only \$[\d.,]+ .*$",
    r"^The dealer (on this route has no remaining|can support).*$",
    r"^Check the media as served\.?$",
    r"^A preview master is available for production reference\.?$",
    r"^Apply the limit to the footage that actually played in this placement\.?$",
    r"^Preliminary slot spec superseded by the signed handoff\.?$",
    r"^Next booking proposal\.?$",
    r"^Different slot requirements after this report becomes visible\.?$",
    r".*\b(test slot|media floor|readout setup|setup is \$|Each arm must book|days after delivery|result date|day zero)\b.*",
)]
_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z“\"])")


def requirement_text(reason: str | None) -> tuple[str, dict]:
    """Strip boilerplate sentences; return the remaining requirement text and flags."""
    flags = {"played_window_only": False, "check_served_media": False, "preview_master": False}
    if not reason:
        return "", flags
    keep = []
    for s in _SPLIT.split(reason.strip()):
        s2 = s.strip()
        if not s2:
            continue
        if re.search(r"footage that actually played", s2, re.I):
            flags["played_window_only"] = True
        if re.search(r"media as served", s2, re.I):
            flags["check_served_media"] = True
        if re.search(r"preview master", s2, re.I):
            flags["preview_master"] = True
        if any(p.match(s2) for p in _BOILER):
            continue
        keep.append(s2)
    return " ".join(keep), flags


def gate_candidates(ds, req: dict, options, spec=None) -> list[dict]:
    """One candidate per (scope, ad) whose in-force limit states a creative requirement,
    plus gates the request spec lists from the question."""
    out = []
    seen = set()
    for o in options:
        lim = V.limit_in_force(ds, o.scope_id, o.ad_id, req["as_of"])
        if lim is None:
            continue
        text, flags = requirement_text(lim.get("reason"))
        if not text:
            continue
        key = (o.scope_id, o.ad_id)
        if key in seen:
            continue
        seen.add(key)
        out.append({"scope_id": o.scope_id, "ad_id": o.ad_id, "requirement": text, "source": lim["limit_id"], **flags})
    for g in (getattr(spec, "creative_gates", None) or []):
        src = g.source or "question"
        if src.startswith("ad-limit_"):
            lim = ds.limits.get(src)
            if lim is None or not V.visible(lim["reported_on"], req["as_of"]) or not V.visible(lim["effective_on"], req["as_of"]):
                continue  # future or unknown limit: not a rule today
            cur = V.limit_in_force(ds, lim["scope_id"], lim["ad_id"], req["as_of"])
            if cur is None or cur["limit_id"] != src:
                continue  # superseded
        ads = g.ad_ids or sorted({o.ad_id for o in options if not g.scope_id or o.scope_id == g.scope_id})
        for ad in ads:
            for o in options:
                if o.ad_id != ad or (g.scope_id and o.scope_id != g.scope_id):
                    continue
                key = (o.scope_id, o.ad_id)
                if key in seen:
                    continue
                seen.add(key)
                out.append({"scope_id": o.scope_id, "ad_id": ad, "requirement": g.requirement, "source": src,
                            "played_window_only": bool(g.played_window_only), "check_served_media": True,
                            "preview_master": False})
    # A question rule the spec attached to several ads (or to none, meaning all) is a rule for the
    # placement under review: every ad that could be funded must meet it, including one the spec
    # left out by naming a wrong ad id or only one scope. Rules aimed at one ad stay with that ad.
    placement_rules = [g for g in (getattr(spec, "creative_gates", None) or [])
                       if not (g.source or "question").startswith("ad-limit_") and len(g.ad_ids or []) != 1]
    if placement_rules:
        g = placement_rules[0]
        for o in options:
            key = (o.scope_id, o.ad_id)
            if key in seen:
                continue
            seen.add(key)
            out.append({"scope_id": o.scope_id, "ad_id": o.ad_id, "requirement": g.requirement, "source": "question",
                        "played_window_only": bool(g.played_window_only), "check_served_media": True,
                        "preview_master": False})
    return out


# Added to question-rule payloads only, so the cached limit-rule gate calls keep their exact prompt.
QUESTION_RULE_NOTE = (
    "This rule comes from the client's question and applies to every ad that could be funded in this "
    "review. If it names which creative version must ship (for example 'the shipped creative must use "
    "the <named> explainer / video / creative / wording'), it selects one version: answer true when this "
    "ad's own copy, media description and media file name are that named version, and false when this ad "
    "is a different version (see other_ads_in_review), even if the named version's artwork does not "
    "literally illustrate every word of the label.")

# For a question rule judged with every candidate it applies to (one call, see judge_gates).
JOINT_RULE_NOTE = (
    "This rule comes from the client's question and applies to every candidate below; they compete for "
    "the same placement review. If it names which creative version must ship (for example 'the shipped "
    "creative must use the <named> explainer / video / creative / wording'), it selects that version. "
    "Identify the named version by its most specific name words (a product, set or theme name) matched "
    "against each candidate's copy, media description and media file name; descriptive words in the label "
    "(explainer, unboxing, gift-focused, play-focused, browsing, video) describe that version and do not "
    "disqualify it. Answer true for the candidate that is the named version and false for the others. A "
    "static image with the named copy can be the named explainer; do not fail every candidate because no "
    "artwork illustrates every word of the label. Otherwise judge each candidate on the rule itself. "
    "Return one result per candidate ad_id.")


def played_window(ds, req: dict, scope_id: str, ad_id: str) -> dict | None:
    """The part of the video that played in this placement: from the earliest visible segment start
    to the latest segment end of this ad's deliveries in the scope. Some deliveries served a clip
    from the middle of the video (e.g. 00:31.7-00:35.8), so the window does not always start at 0."""
    starts, ends, seg_ids = [], [], []
    for d in ds.deliveries_by_scope.get(scope_id, []):
        if d["ad_id"] != ad_id or not V.visible(d["delivery_date"], req["as_of"]):
            continue
        for s in V.visible_segments(ds, d["delivery_id"], req["as_of"]):
            starts.append(s["segment_start_ms"])
            ends.append(s["segment_end_ms"])
            seg_ids.append(s["segment_report_id"])
    if not ends:
        return None
    return {"window": E.ms_range(min(starts), max(ends)), "start_s": min(starts) / 1000.0,
            "end_s": max(ends) / 1000.0, "segment_ids": seg_ids}


def creative_facts(ds, req: dict, ad_id: str, creative_cache: dict, scope_id: str | None = None) -> dict:
    from tools.registry import copy_script
    ad = ds.ads.get(ad_id) or {}
    media = []
    for i, p in enumerate(ad.get("media_paths") or []):
        entry = creative_cache.get(p) or {}
        media.append({"position": i + 1, "file": p, "kind": "video" if p.lower().endswith(".mp4") else "image",
                      "is_preview_master": "preview" in p.lower(), "duration_s": entry.get("duration_s"),
                      "description": entry.get("description") or "NOT AVAILABLE"})
    scope = ds.scopes.get(scope_id) or {}
    facts = {"ad_id": ad_id, "brand": ad.get("brand"), "ad_copy": ad.get("ad_copy"), "cta": ad.get("cta"),
             "copy_script": copy_script(ad.get("ad_copy") or ""), "media": media}
    if scope:
        facts["placement"] = {"scope_id": scope_id, "region": scope.get("region"), "language": scope.get("language"),
                              "platform": scope.get("platform"), "channel": scope.get("channel"), "device": scope.get("device")}
        pw = played_window(ds, req, scope_id, ad_id)
        if pw:
            facts["played_window"] = pw
    return facts


def judge_gates(rc, req: dict, candidates: list[dict], tc) -> list[dict]:
    """LLM role B. Returns one verdict dict per candidate (with usage).

    A question rule that several candidates must meet is judged in one call with all of them, since
    a rule naming which version ships is a comparison; every other rule is judged one ad at a time
    (limit rules keep their exact payload, so cached verdicts stay valid)."""
    from agent.schemas import GateOut
    from llm.prompts import load_prompt

    def is_question(c):
        return not str(c.get("source") or "").startswith("ad-limit_")

    def ask(payload, case_id):
        messages = [{"role": "system", "content": load_prompt("_system")},
                    {"role": "user", "content": load_prompt("creative_gate") + "\n\nINPUT:\n" +
                     json.dumps(payload, ensure_ascii=False, default=str)}]
        return rc.llm.chat_json("gate", messages, validator=GateOut.model_validate, case_id=case_id, max_tokens=8000)

    by_rule: dict = {}
    for i, c in enumerate(candidates):
        if is_question(c):
            by_rule.setdefault(c["requirement"], []).append(i)
    joint = {i for idxs in by_rule.values() if len(idxs) > 1 for i in idxs}
    in_review = sorted({c["ad_id"] for c in candidates}, key=id_num)
    results: dict[int, dict] = {}
    for i, cand in enumerate(candidates):
        if i in joint:
            continue
        facts = creative_facts(rc.ds, req, cand["ad_id"], rc.creative_cache, cand["scope_id"])
        tc.calls.append({"name": "inspect_creative", "args": {"ad_id": cand["ad_id"]},
                         "result_ids": [cand["ad_id"]], "ms": 0})
        payload = {"as_of": req["as_of"], "rule": cand, "creative": facts}
        if is_question(cand):
            payload["question_rule_note"] = QUESTION_RULE_NOTE
            payload["other_ads_in_review"] = [
                {"ad_id": a, "ad_copy": (rc.ds.ads.get(a) or {}).get("ad_copy"), "cta": (rc.ds.ads.get(a) or {}).get("cta"),
                 "media_files": list((rc.ds.ads.get(a) or {}).get("media_paths") or [])}
                for a in in_review if a != cand["ad_id"]]
        seen = visual_check(rc.ds, req, cand)
        if seen:
            payload["visual_check"] = seen
        verdict = {"scope_id": cand["scope_id"], "ad_id": cand["ad_id"], "source": cand["source"],
                   "requirement": cand["requirement"], "compliant": "unknown", "evidence": "", "reference": "", "usage": []}
        if seen:
            verdict["visual_check"] = seen
        try:
            out, usage, raw = ask(payload, req["case_id"])
            verdict["usage"] = usage
            for r in out.results:
                if r.ad_id == cand["ad_id"]:
                    verdict.update({"compliant": r.verdict(), "evidence": r.evidence, "reference": r.reference})
                    break
        except Exception as exc:
            verdict["error"] = f"{type(exc).__name__}: {exc}"
        results[i] = verdict
    for requirement, idxs in by_rule.items():
        if len(idxs) < 2:
            continue
        group = [candidates[i] for i in idxs]
        entries = []
        for c in group:
            tc.calls.append({"name": "inspect_creative", "args": {"ad_id": c["ad_id"]}, "result_ids": [c["ad_id"]], "ms": 0})
            entries.append({"ad_id": c["ad_id"], "scope_id": c["scope_id"],
                            "creative": creative_facts(rc.ds, req, c["ad_id"], rc.creative_cache, c["scope_id"])})
        payload = {"as_of": req["as_of"],
                   "rule": {"requirement": requirement, "source": "question",
                            "played_window_only": any(c.get("played_window_only") for c in group)},
                   "question_rule_note": JOINT_RULE_NOTE, "candidates": entries}
        verdicts = {i: {"scope_id": candidates[i]["scope_id"], "ad_id": candidates[i]["ad_id"], "source": candidates[i]["source"],
                        "requirement": requirement, "compliant": "unknown", "evidence": "", "reference": "", "usage": [],
                        "judged_with": [c["ad_id"] for c in group]} for i in idxs}
        try:
            out, usage, raw = ask(payload, req["case_id"])
            verdicts[idxs[0]]["usage"] = usage  # one call: count its usage once
            by_ad = {r.ad_id: r for r in out.results}
            for i in idxs:
                r = by_ad.get(candidates[i]["ad_id"])
                if r is not None:
                    verdicts[i].update({"compliant": r.verdict(), "evidence": r.evidence, "reference": r.reference})
        except Exception as exc:
            for i in idxs:
                verdicts[i]["error"] = f"{type(exc).__name__}: {exc}"
        results.update(verdicts)
    return [results[i] for i in range(len(candidates))]
