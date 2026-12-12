"""Run many cases, write traces, the output CSV and a run summary."""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import replace

import config
from agent.output import check_csv, write_csv
from agent.pipeline import RunContext, run_case
from data.loader import load_dataset


def select_cases(ds, args) -> list[str]:
    if args.cases == "sample":
        ids = list(ds.sample_ids)
    elif args.cases == "scored":
        ids = list(ds.scored_ids)
    else:
        ids = list(ds.sample_ids) + list(ds.scored_ids)
    if args.case:
        wanted = set(args.case)
        ids = [c for c in ids if c in wanted] or [c for c in args.case if c in ds.requests]
    if args.limit:
        ids = ids[: args.limit]
    return ids


def load_creative_cache() -> dict:
    path = config.CREATIVE_CACHE_FILE
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for p, entry in (data.get("files") or data).items():
        if isinstance(entry, dict):
            desc = entry.get("description") or {}
            out[p] = {"description": desc, "duration_s": entry.get("duration_s") or (desc.get("duration_s") if isinstance(desc, dict) else None)}
    return out


def _safe_run(rc: RunContext, cid: str) -> tuple[dict, dict]:
    try:
        return run_case(rc, cid)
    except Exception as exc:  # never lose a case: rerun deterministically
        err = f"{type(exc).__name__}: {exc}"
        row, trace = run_case(replace(rc, use_llm=False, llm=None), cid)
        trace["validation"]["fallback_used"] = True
        trace["validation"]["fallback_reason"] = f"pipeline error: {err}"
        trace["pipeline_error"] = traceback.format_exc(limit=5)
        return row, trace


def golden_report(ds, rows: dict) -> dict:
    path = ds.root / "sample_output.csv"
    with open(path, encoding="utf-8", newline="") as fh:
        gold = {r["case_id"]: r for r in csv.DictReader(fh)}
    alloc_ok = unalloc_ok = n = 0
    comp_presence_ok = creative_presence_ok = 0
    mismatches = []
    for cid, row in rows.items():
        g = gold.get(cid)
        if not g:
            continue
        n += 1
        ours = sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in row["allocations_json"])
        theirs = sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in json.loads(g["allocations_json"]))
        alloc_ok += ours == theirs
        unalloc_ok += abs(float(row["unallocated_budget_usd"]) - float(g["unallocated_budget_usd"])) < 1e-6
        comp_presence_ok += bool(row["comparisons_json"]) == bool(json.loads(g["comparisons_json"]))
        creative_presence_ok += bool(row["creative_recommendations_json"]) == bool(json.loads(g["creative_recommendations_json"]))
        if ours != theirs:
            mismatches.append(cid)
    return {"cases": n, "allocations_exact": alloc_ok, "unallocated_exact": unalloc_ok,
            "comparisons_presence_match": comp_presence_ok, "creative_presence_match": creative_presence_ok,
            "allocation_mismatches": mismatches}


def run(args) -> int:
    ds = load_dataset()
    ids = select_cases(ds, args)
    if not ids:
        print("No matching cases.", file=sys.stderr)
        return 2
    use_llm = not args.no_llm
    run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + ("-nollm" if not use_llm else "") + f"-{args.cases}"
    run_dir = config.RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    llm = None
    if use_llm:
        from llm.client import LLMClient, missing_keys
        missing = missing_keys()
        if missing:
            print("Missing in .env: " + ", ".join(missing) + ". Add them to the repository-root .env, "
                  "or run with --no-llm for the deterministic safety-net output.", file=sys.stderr)
            return 2
        llm = LLMClient(run_dir=run_dir, fresh=args.fresh)

    rc = RunContext(ds=ds, run_id=run_id, use_llm=use_llm, fresh=args.fresh,
                    creative_cache=load_creative_cache(), llm=llm)
    workers = args.workers or (config.max_workers() if use_llm else 1)
    config.TRACES_DIR.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    rows: dict[str, dict] = {}
    traces: dict[str, dict] = {}
    done = 0
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futures = {ex.submit(_safe_run, rc, cid): cid for cid in ids}
        for fut in as_completed(futures):
            cid = futures[fut]
            row, trace = fut.result()
            rows[cid], traces[cid] = row, trace
            (config.TRACES_DIR / f"{cid}.json").write_text(
                json.dumps(trace, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
            done += 1
            if not args.quiet and (done % 25 == 0 or done == len(ids)):
                print(f"  {done}/{len(ids)} cases", flush=True)

    ordered = [rows[c] for c in ids]
    full_scored = args.cases == "scored" and not args.case and not args.limit
    out_path = config.OUTPUT_CSV if full_scored else run_dir / f"output_{args.cases}.csv"
    write_csv(out_path, ordered)
    csv_problems = check_csv(out_path, ids)
    if full_scored:
        write_csv(run_dir / "output.csv", ordered)  # keep a copy with the run

    invalid = [c for c in ids if traces[c]["validation"]["errors"]]
    fallbacks = [c for c in ids if traces[c]["validation"]["fallback_used"]]
    usage = {"calls": sum(t["usage"]["calls"] for t in traces.values()),
             "in_tokens": sum(t["usage"]["in_tokens"] for t in traces.values()),
             "out_tokens": sum(t["usage"]["out_tokens"] for t in traces.values())}
    summary = {
        "run_id": run_id, "mode": "llm" if use_llm else "no-llm", "cases": len(ids), "case_ids": ids, "output": str(out_path),
        "csv_problems": csv_problems, "invalid_rows": invalid, "fallbacks": fallbacks,
        "spec_errors": [c for c in ids if isinstance(traces[c].get("spec"), dict) and traces[c]["spec"].get("error")],
        "narrative_errors": [c for c in ids if isinstance(traces[c].get("narrative"), dict) and traces[c]["narrative"].get("error")],
        "usage": usage, "elapsed_s": round(time.perf_counter() - t0, 1),
        "models": llm.models_used() if llm else {},
    }
    if any(c in ds.sample_ids for c in ids):
        summary["golden"] = golden_report(ds, {c: rows[c] for c in ids if c in ds.sample_ids})
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    (config.RUNS_DIR / "LATEST").write_text(run_id, encoding="utf-8")

    print(f"run {run_id}: {len(ids)} cases -> {out_path}")
    print(f"  invalid rows: {len(invalid)}  fallbacks: {len(fallbacks)}  csv problems: {len(csv_problems)}"
          f"  spec errors: {len(summary['spec_errors'])}  narrative errors: {len(summary['narrative_errors'])}")
    if "golden" in summary:
        g = summary["golden"]
        print(f"  samples: allocations {g['allocations_exact']}/{g['cases']}, unallocated {g['unallocated_exact']}/{g['cases']}, "
              f"comparisons presence {g['comparisons_presence_match']}/{g['cases']}, creative presence {g['creative_presence_match']}/{g['cases']}")
    if usage["calls"]:
        print(f"  LLM calls {usage['calls']}, tokens in {usage['in_tokens']:,} out {usage['out_tokens']:,}")
    for p in csv_problems[:5]:
        print("  CSV:", p)
    return 0 if not invalid and not csv_problems else 1
