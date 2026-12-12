"""One-time targeted media checks for the creative rules in force (Gemini, media only).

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

USAGE_LOG = config.CACHE_DIR / "vision_calls.jsonl"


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
                "requirement": g["requirement"], "played_window": wt}
    return per_ad


def load_checks() -> dict:
    if RULE_CHECKS_FILE.exists():
        return json.loads(RULE_CHECKS_FILE.read_text(encoding="utf-8"))
    return {"checks": {}, "meta": {}}


def save_checks(data: dict) -> None:
    tmp = RULE_CHECKS_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(RULE_CHECKS_FILE)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="at most this many ads (vision calls)")
    args = ap.parse_args(argv)
    ds = load_dataset()
    data = load_checks()
    checks = data.setdefault("checks", {})
    per_ad = collect(ds)
    vc = VisionClient()
    done = 0
    for ad_id in sorted(per_ad, key=lambda a: int(a.split("_")[1])):
        todo = {k: v for k, v in per_ad[ad_id].items() if k not in checks}
        if not todo:
            continue
        if args.limit is not None and done >= args.limit:
            break
        paths = [ds.root / p for p in ds.ads[ad_id].get("media_paths") or []]
        paths = [p for p in paths if p.exists()]
        if not paths:
            continue
        rules = [{"rule_id": k, "text": v["requirement"], **({"played_window": v["played_window"]} if v["played_window"] else {})}
                 for k, v in todo.items()]
        prompt = (load_prompt("check_rule") + "\n\nMEDIA FILES (in order): " + ", ".join(p.name for p in paths)
                  + "\n\nRULES:\n" + json.dumps(rules, ensure_ascii=False))
        t0 = time.time()
        try:
            out, usage, method = vc.ask_media(paths, prompt)
        except QuotaExhausted:
            print("stopped: the daily request quota is used up for every listed model; rerun later to resume")
            break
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
                         "model": vc.model, "method": method, "checked_at": ts, "prompt_version": config.PROMPT_VERSION}
        save_checks(data)
        with open(USAGE_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": ts, "role": "rule_check", "provider": "gemini", "model": vc.model, "file": ad_id,
                                 "method": method, "latency_ms": round((time.time() - t0) * 1000), **usage}) + "\n")
        done += 1
        print(f"[{done}] {ad_id}: {len(todo)} rule(s) ({method}, {vc.model})", flush=True)
    data["meta"] = {"checks": len(checks), "ads": len(per_ad),
                    "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    save_checks(data)
    total = sum(len(v) for v in per_ad.values())
    print(f"rule checks: {sum(1 for a in per_ad for k in per_ad[a] if k in checks)}/{total} cached -> {RULE_CHECKS_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
