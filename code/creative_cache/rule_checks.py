"""One-time targeted media checks for the creative rules in force (Gemini or DeepSeek vision, media only).

The generic description in cache/creatives.json is written once without knowing the rules. A
rule such as "must visibly show a light upper and a contrasting Swoosh" is better answered by a
model that sees the pixels and is asked that exact question. This pass collects every in-force
limit whose reason states a creative requirement (the same candidates the agent's gates use),
groups them by ad, and asks the vision model once per ad. Answers are cached in
cache/rule_checks.json and given to the gate judge next to the description.

    python code/creative_cache/rule_checks.py            # resume-safe
    python code/creative_cache/rule_checks.py --limit 5
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from agent.gates import RULE_CHECKS_FILE, gate_candidates, played_window, rule_check_key  # noqa: E402
from data.loader import load_dataset  # noqa: E402
from llm.prompts import load_prompt  # noqa: E402
from llm.vision import ProviderCallFailed, QuotaExhausted, VisionClient  # noqa: E402
from tools.metrics import case_options  # noqa: E402

# Bump when the question asked changes, so every cached answer is asked again the same way.
# 2: the ad's copy, CTA button and placement language are given next to the media.
RULE_CHECK_VERSION = 2
USAGE_LOG = config.CACHE_DIR / "vision_calls.jsonl"


_CROP = re.compile(r"\b(top|bottom|upper|lower|left|right)(?:most)? (\d{1,3})\s?% of (?:its|the) (height|width)\b", re.I)


def crop_spec(requirement: str) -> str:
    """The part of an image the rule says is shown, as "top 76%" ("" when the whole image counts).
    Like the played window of a video: the check must see what viewers would see."""
    m = _CROP.search(requirement or "")
    if not m:
        return ""
    side = {"upper": "top", "lower": "bottom"}.get(m.group(1).lower(), m.group(1).lower())
    return f"{side} {int(m.group(2))}%"


def crop_image(path: Path, spec: str) -> bytes:
    import cv2
    side, pct = spec.split()
    k = int(pct.rstrip("%")) / 100
    img = cv2.imread(str(path))
    h, w = img.shape[:2]
    keep_h, keep_w = max(1, round(h * k)), max(1, round(w * k))
    img = {"top": img[:keep_h, :], "bottom": img[h - keep_h:, :],
           "left": img[:, :keep_w], "right": img[:, w - keep_w:]}[side]
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 92])
    return buf.tobytes()


def window_text(w: dict | None) -> str:
    return (w or {}).get("window") or ""


def collect(ds) -> dict:
    """{ad_id: {rule_key: {"requirement", "played_window"}}} over every request."""
    per_ad: dict = {}
    for req in ds.requests.values():
        options = case_options(ds, req, {}, 0)
        for g in gate_candidates(ds, req, options):
            w = played_window(ds, req, g["scope_id"], g["ad_id"]) if g.get("played_window_only") else None
            wt = window_text(w)
            per_ad.setdefault(g["ad_id"], {})[rule_check_key(g["ad_id"], g["requirement"], wt)] = {
                "requirement": g["requirement"], "played_window": wt, "crop": crop_spec(g["requirement"]),
                "window_s": [w["start_s"], w["end_s"]] if wt else None}
    return per_ad


def load_checks() -> dict:
    if RULE_CHECKS_FILE.exists():
        return json.loads(RULE_CHECKS_FILE.read_text(encoding="utf-8"))
    return {"checks": {}, "meta": {}}


def save_checks(data: dict) -> None:
    tmp = RULE_CHECKS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(RULE_CHECKS_FILE)


def _build_rule_prompt(ad: dict, paths: list[Path], crop: str, window: str,
                       todo: dict, has_crop: bool, has_windows: bool) -> str:
    rules = [{"rule_id": k, "text": v["requirement"], **({"played_window": v["played_window"]} if v["played_window"] else {})}
             for k, v in todo.items()]
    return (load_prompt("check_rule")
            + (f"\n\nThe images were cropped in code to the {crop} the rule says is shown; judge only what "
               "is visible." if has_crop else "")
            + (f"\n\nFor the video you see only frames from the window that played ({window}), every 0.5 s, "
               "labelled with their time: nothing outside them was shown in this placement." if has_windows else "")
            + "\n\nTHE AD (text served with the media, not part of it): " + json.dumps(
                {"copy": ad.get("ad_copy"), "cta_button": ad.get("cta"), "headline": ad.get("headline")},
                ensure_ascii=False)
            + "\n\nMEDIA FILES (in order): " + ", ".join(p.name for p in paths)
            + "\n\nRULES:\n" + json.dumps(rules, ensure_ascii=False))


def _log_rule_usage(provider: str, model: str, ad_id: str,
                    method: str, ts: str, elapsed_ms: int, usage: dict) -> None:
    cost = config.estimate_cost(provider, model, ts, usage.get("input_tokens", 0),
                                usage.get("cached_tokens", 0), usage.get("output_tokens", 0))
    with open(USAGE_LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": ts, "role": "rule_check", "provider": provider, "model": model, "file": ad_id,
                             "method": method, "latency_ms": elapsed_ms, **usage, "est_cost_usd": cost}) + "\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="at most this many ads (vision calls)")
    args = ap.parse_args(argv)
    ds = load_dataset()
    data = load_checks()
    checks = data.setdefault("checks", {})
    per_ad = collect(ds)
    provider, model = config.role_models("rule_check")[0]
    if provider == "gemini":  # Gemini models come from GEMINI_VISION_MODEL (a fallback list)
        vc, checker = VisionClient(), "gemini"
    else:
        from llm.media_openai import OpenAIMediaClient
        vc, checker = OpenAIMediaClient(provider, model), f"{provider}:{model}"
    print(f"rule checker: {checker}", flush=True)
    done = 0
    for ad_id in sorted(per_ad, key=lambda a: int(a.split("_")[1])):
        todo_all = {k: v for k, v in per_ad[ad_id].items()
                    if k not in checks or checks[k].get("crop", "") != v["crop"]
                    or checks[k].get("checker", "gemini") != checker  # another checker: redo all
                    or checks[k].get("rule_check_version", 1) != RULE_CHECK_VERSION
                    or (v["played_window"] and checks[k].get("method") != "window_frames")}
        paths = [ds.root / p for p in ds.ads[ad_id].get("media_paths") or []]
        paths = [p for p in paths if p.exists()]
        if not todo_all or not paths:
            continue
        for crop, window in sorted({(v["crop"], v["played_window"]) for v in todo_all.values()}):
            if args.limit is not None and done >= args.limit:
                break
            todo = {k: v for k, v in todo_all.items() if v["crop"] == crop and v["played_window"] == window}
            images = {p: crop_image(p, crop) for p in paths if crop and p.suffix.lower() != ".mp4"}
            win_s = next(iter(todo.values()))["window_s"]
            windows = {p: tuple(win_s) for p in paths if win_s and p.suffix.lower() == ".mp4"}
            prompt = _build_rule_prompt(ds.ads[ad_id], paths, crop, window, todo, bool(images), bool(windows))
            t0 = time.time()
            try:
                out, usage, method = vc.ask_media(paths, prompt, image_bytes=images, video_windows=windows or None)
            except QuotaExhausted:
                print("stopped: the daily request quota is used up for every listed model; rerun later to resume")
                save_checks(data)
                return 0
            except ProviderCallFailed as exc:  # its message holds the error type and status only
                print(f"failed: {ad_id}: {exc}")
                continue
            except Exception as exc:
                print(f"failed: {ad_id}: {type(exc).__name__}")
                continue
            ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            answered = {str(r.get("rule_id")): r for r in (out.get("results") or []) if isinstance(r, dict)}
            for k, v in todo.items():
                r = answered.get(k) or {}
                verdict = str(r.get("compliant", "unknown")).lower()
                checks[k] = {"ad_id": ad_id, **v, "compliant": verdict if verdict in ("true", "false", "unknown") else "unknown",
                             "evidence": str(r.get("evidence", ""))[:600], "reference": str(r.get("reference", ""))[:120],
                             "model": vc.model, "checker": checker, "rule_check_version": RULE_CHECK_VERSION, "method": method, "cropped": bool(images), "checked_at": ts,
                             "prompt_version": config.PROMPT_VERSION}
            save_checks(data)
            _log_rule_usage(provider, vc.model, ad_id, method, ts, round((time.time() - t0) * 1000), usage)
            done += 1
            print(f"[{done}] {ad_id}: {len(todo)} rule(s){f' on the {crop} crop' if crop else ''} ({method}, {vc.model})", flush=True)
    live = {k for a in per_ad for k in per_ad[a]}
    for k in [k for k in checks if k not in live]:  # entries for windows or rules no longer current
        del checks[k]
    data["meta"] = {"checks": len(checks), "ads": len(per_ad),
                    "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    save_checks(data)
    total = sum(len(v) for v in per_ad.values())
    print(f"rule checks: {sum(1 for a in per_ad for k in per_ad[a] if k in checks)}/{total} cached -> {RULE_CHECKS_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
