"""One-time pass: describe every image and video in dataset/media with the vision model.

    python code/creative_cache/build.py            # resume-safe: skips files already described
    python code/creative_cache/build.py --durations-only   # only measure video durations (no API)

Writes code/cache/creatives.json: {"files": {media_path: {sha256, kind, duration_s, model,
prompt_version, method, description}}, "meta": {...}} and logs usage to
code/cache/vision_calls.jsonl (reported separately as the one-time vision pass).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import config  # noqa: E402
from data.loader import load_dataset  # noqa: E402
from llm.vision import ProviderCallFailed, QuotaExhausted, VisionClient, describe, video_duration_s  # noqa: E402

USAGE_LOG = config.CACHE_DIR / "vision_calls.jsonl"


def media_paths(ds) -> list[str]:
    seen = []
    for ad in sorted(ds.ads.values(), key=lambda a: a["ad_id"]):
        for p in ad.get("media_paths") or []:
            if p not in seen:
                seen.append(p)
    return seen


def load_cache() -> dict:
    if config.CREATIVE_CACHE_FILE.exists():
        return json.loads(config.CREATIVE_CACHE_FILE.read_text(encoding="utf-8"))
    return {"files": {}, "meta": {}}


def save_cache(cache: dict) -> None:
    config.CREATIVE_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = config.CREATIVE_CACHE_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    tmp.replace(config.CREATIVE_CACHE_FILE)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--durations-only", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--redo", action="append", default=[], help="media path to describe again")
    args = ap.parse_args(argv)

    ds = load_dataset()
    cache = load_cache()
    files = cache.setdefault("files", {})
    paths = media_paths(ds)
    vc = None if args.durations_only else VisionClient()
    done = 0
    for rel in paths:
        path = ds.root / rel
        if not path.exists():
            print(f"missing: {rel}")
            continue
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        entry = files.get(rel) or {}
        kind = "video" if path.suffix.lower() == ".mp4" else "image"
        entry.update({"sha256": sha, "kind": kind})
        if kind == "video":
            entry["duration_s"] = video_duration_s(path)
        files[rel] = entry
        fresh = (entry.get("description") and entry.get("sha256") == sha
                 and entry.get("prompt_version") == config.PROMPT_VERSION and rel not in args.redo)
        if args.durations_only or fresh:
            continue
        if args.limit is not None and done >= args.limit:
            break
        t0 = time.time()
        try:
            desc, usage, method = describe(vc, path)
        except QuotaExhausted:
            print("stopped: the daily request quota is used up; rerun later to resume")
            break
        except ProviderCallFailed as exc:  # its message holds the error type and status only
            print(f"failed: {rel}: {exc}")
            continue
        except Exception as exc:
            print(f"failed: {rel}: {type(exc).__name__}")
            continue
        if kind == "video" and entry.get("duration_s"):
            desc["duration_s_measured"] = entry["duration_s"]
        entry.update({"model": vc.model, "prompt_version": config.PROMPT_VERSION, "method": method,
                      "description": desc, "described_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        save_cache(cache)
        with open(USAGE_LOG, "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": entry["described_at"], "role": f"describe_{kind}", "provider": "gemini",
                                 "model": vc.model, "file": rel, "method": method,
                                 "latency_ms": round((time.time() - t0) * 1000), **usage}) + "\n")
        done += 1
        print(f"[{done}] {rel} ({method})", flush=True)
    cache["meta"] = {"files": len(files), "described": sum(1 for e in files.values() if e.get("description")),
                     "prompt_version": config.PROMPT_VERSION,
                     "updated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    save_cache(cache)
    print(f"cache: {cache['meta']['described']}/{len(paths)} described -> {config.CREATIVE_CACHE_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
