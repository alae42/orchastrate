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
from pathlib import Path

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


def relative_output(path) -> str:
    """The output path as recorded in summary.json: relative to the repository root, never an
    absolute local path (summary.json ships inside code.zip)."""
    p = Path(path)
    try:  # REPO_ROOT is CODE_DIR or its parent, so it also covers paths under code/
        return p.resolve().relative_to(Path(config.REPO_ROOT).resolve()).as_posix()
    except ValueError:
        return p.name


def write_manifest(run_dir, summary: dict, ds) -> None:
    """Write a lightweight reproducibility manifest.json inside the run directory."""
    import hashlib
    import platform
    import subprocess
    git_head = None
    try:
        res = subprocess.run(
            ["git", "-C", str(config.REPO_ROOT), "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, timeout=3, check=False,
        )
        if res.returncode == 0:
            git_head = res.stdout.strip() or None
    except OSError:
        pass
    out_file = config.REPO_ROOT / summary["output"] if summary.get("output") else None
    out_sha = None
    if out_file and out_file.is_file():
        out_sha = hashlib.sha256(out_file.read_bytes()).hexdigest()[:16]
    manifest = {
        "run_id": summary["run_id"],
        "mode": summary["mode"],
        "cases": summary["cases"],
        "created_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "python": platform.python_version(),
        "git_head": git_head,
        "output": summary.get("output"),
        "output_sha256_16": out_sha,
        "dataset_files": sorted(p.name for p in ds.root.iterdir() if p.is_file()),
        "creative_cache_entries": len(load_creative_cache()),
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


def explain_case(case_id: str) -> int:
    """Print a compact 1-screen audit card for one case from its saved trace."""
    tpath = config.TRACES_DIR / f"{case_id}.json"
    if not tpath.exists():
        print(f"No trace found for {case_id} at {tpath}", file=sys.stderr)
        return 2
    t = json.loads(tpath.read_text(encoding="utf-8"))
    req = t.get("request") or {}
    row = t.get("row") or {}
    allocs = row.get("allocations_json") or []
    print(f"=== {case_id} ({req.get('campaign_id')}, as_of={t.get('as_of')}, deadline={t.get('decision_deadline')}) ===")
    print(f"Objective: {req.get('objective')} | Secondary: {req.get('secondary_metric')} {req.get('secondary_operator')} {req.get('secondary_limit_pct')}% | Budget: ${req.get('budget_usd')}")
    q = " ".join(str(req.get("question") or "").split())
    print(f"Question:  {q[:220]}{'...' if len(q) > 220 else ''}")
    print("Options:")
    for o in t.get("options") or []:
        sec = o.get("secondary") or {}
        print(f"  - {o['option']}: spend=${o['spend_usd']}, out={o['outcomes']}, p={o['primary_value']} ({o['primary_status']}), "
              f"sec={sec.get('rate')}% ({sec.get('status')}), funded=${o['funded_usd']}")
    if t.get("gates"):
        print("Gates:     " + "; ".join(f"{g['ad_id']}@{g['scope_id']}={g['compliant']} ({g['source']})" for g in t["gates"]))
    print("Allocated: " + (", ".join(f"{a['ad_variant_id']}@{a['scope']['scope_id']}=${a['allocation_usd']}" for a in allocs) or "$0")
          + f" | Unallocated: ${row.get('unallocated_budget_usd')}")
    print(f"Comps: {len(row.get('comparisons_json') or [])} | Creatives: {len(row.get('creative_recommendations_json') or [])} "
          f"| Refs: {len(row.get('evidence_refs_json') or [])} | Validation errors: {len((t.get('validation') or {}).get('errors') or [])}")
    rat = " ".join(str(row.get("rationale") or "").split())
    print(f"Rationale: {rat[:280]}{'...' if len(rat) > 280 else ''}")
    return 0


def replay_traces(args) -> int:
    """Zero-API deterministic replay from saved traces/*.json through metrics/allocate/validate -> CSV."""
    from agent.pipeline import assemble_row, spec_unit_values, video_durations
    from agent.schemas import RequestSpec
    from agent.spec import sanitize_spec, spec_to_constraints
    from agent.validate import validate_row
    from tools.allocate import Constraints, allocate
    from tools.metrics import apply_secondary_bounds, case_options
    from tools.registry import ToolContext

    ds = load_dataset()
    ids = select_cases(ds, args)
    if not ids:
        print("No matching cases.", file=sys.stderr)
        return 2
    run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"-replay-{args.cases}"
    run_dir = config.RUNS_DIR / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    rc = RunContext(ds=ds, run_id=run_id, use_llm=False, creative_cache=load_creative_cache(), llm=None)

    replayed, mismatches, invalid = [], [], []
    for cid in ids:
        tpath = config.TRACES_DIR / f"{cid}.json"
        if not tpath.exists():
            print(f"Missing trace: {tpath}", file=sys.stderr)
            return 2
        t = json.loads(tpath.read_text(encoding="utf-8"))
        req = ds.requests[cid]
        tc = ToolContext(ds, req, rc.creative_cache)
        parsed = (t.get("spec") or {}).get("parsed")
        spec, cons = None, Constraints()
        unit_values, incentive = {}, None
        if parsed:
            spec, _ = sanitize_spec(ds, req, RequestSpec.model_validate(parsed))
            unit_values, incentive = spec_unit_values(spec, req, ds=ds)
        options = case_options(ds, req, unit_values, incentive)
        if spec is not None and spec.secondary_bounds:
            apply_secondary_bounds(options, spec.secondary_bounds, req)
        if spec is not None:
            cons, _ = spec_to_constraints(rc, req, spec, options, tc)
            # Re-apply saved gate verdicts from the trace so replay uses 0 LLM calls.
            cons.extra_caps.clear()
            for g in t.get("gates") or []:
                key = (g["ad_id"], g["scope_id"])
                if g["compliant"] == "false":
                    cons.extra_caps[key] = (0.0, f"{g['source']} placement rule not met")
                elif g["compliant"] != "true":
                    cons.extra_caps[key] = (0.0, f"{g['source']} placement rule could not be verified")
        alloc = allocate(ds, req, options, cons)
        old_row = t.get("row") or {}
        nar = {
            "rationale": old_row.get("rationale"),
            "comparisons": old_row.get("comparisons_json") or [],
            "creative_recommendations": old_row.get("creative_recommendations_json") or [],
            "extra_evidence": [e for e in (old_row.get("evidence_refs_json") or []) if e.get("source_id")],
        }
        row = assemble_row(ds, req, options, alloc, nar)
        errs = validate_row(ds, req, row, options, alloc, video_durations(rc, req), cons=cons)
        if errs:
            invalid.append((cid, errs))
        if (row["allocations_json"] != old_row.get("allocations_json")
                or abs(float(row["unallocated_budget_usd"]) - float(old_row.get("unallocated_budget_usd", 0))) > 1e-6):
            mismatches.append(cid)
        replayed.append(row)

    out_path = run_dir / "output_replay.csv"
    write_csv(out_path, replayed)
    csv_problems = check_csv(out_path, ids)
    summary = {
        "run_id": run_id, "mode": "replay-traces", "cases": len(ids), "case_ids": ids,
        "output": relative_output(out_path), "csv_problems": csv_problems,
        "invalid_rows": [c for c, _ in invalid], "allocation_mismatches": mismatches,
    }
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    write_manifest(run_dir, summary, ds)
    print(f"replay {run_id}: {len(ids)} cases -> {out_path} | alloc mismatches: {len(mismatches)} | invalid: {len(invalid)} | csv problems: {len(csv_problems)}")
    return 0 if not invalid and not csv_problems and not mismatches else 1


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

    invalid = [c for c in ids if traces[c]["validation"]["row_errors"]]  # every trace comes from run_case
    stage_failed = [c for c in ids if any(not e.startswith("spec_error:") for e in traces[c]["validation"]["stage_errors"])]
    fallbacks = [c for c in ids if traces[c]["validation"]["fallback_used"]]
    usage = {"calls": sum(t["usage"]["calls"] for t in traces.values()),
             "in_tokens": sum(t["usage"]["in_tokens"] for t in traces.values()),
             "out_tokens": sum(t["usage"]["out_tokens"] for t in traces.values())}
    summary = {
        "run_id": run_id, "mode": "llm" if use_llm else "no-llm", "cases": len(ids), "case_ids": ids, "output": relative_output(out_path),
        "csv_problems": csv_problems, "invalid_rows": invalid, "stage_errors": stage_failed, "fallbacks": fallbacks,
        "spec_errors": [c for c in ids if isinstance(traces[c].get("spec"), dict) and traces[c]["spec"].get("error")],
        "narrative_errors": [c for c in ids if isinstance(traces[c].get("narrative"), dict) and traces[c]["narrative"].get("error")],
        "usage": usage, "elapsed_s": round(time.perf_counter() - t0, 1),
        "models": llm.models_used() if llm else {},
    }
    if any(c in ds.sample_ids for c in ids):
        summary["golden"] = golden_report(ds, {c: rows[c] for c in ids if c in ds.sample_ids})
    (run_dir / "summary.json").write_text(json.dumps(summary, indent=1, default=str), encoding="utf-8")
    write_manifest(run_dir, summary, ds)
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
