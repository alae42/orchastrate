"""Offline ($0) evidence sections for evaluation.md.

1. Ablation: the deterministic pipeline rerun in memory without any LLM, compared with the evaluated
   run's allocations. Each difference is labelled with the LLM-derived mechanism that caused it.
2. Guardrail telemetry: how often each self-check and fallback fired across the evaluated traces.
3. Parity: every output.csv cell compared with the same trace row serialized by the CSV writer.
4. Conciseness: rationale length and whether the first sentence names a funded ad, against the 37
   worked samples.

No model is called and no file is written: the no-LLM rows come from run_case in memory, and every
other number is read from the traces, output.csv and dataset/sample_output.csv.
"""
from __future__ import annotations

import csv
import re
import statistics
from concurrent.futures import ThreadPoolExecutor

import config
from evaluation.twist_benchmark import alloc_tuples


def _cons(t: dict) -> dict:
    c = t.get("constraints")
    return c if isinstance(c, dict) else {}


def _parsed(t: dict) -> dict:
    return (t.get("spec") or {}).get("parsed") or {}


# The first mechanism that applies names a case whose allocation differs from the no-LLM baseline.
MECHANISMS = (
    ("fixed menu", lambda t: bool(_cons(t).get("menu"))),
    ("booking quote (block or reservation)", lambda t: bool(_cons(t).get("quotes"))),
    ("creative gate failed", lambda t: any(g.get("compliant") == "false" for g in t.get("gates") or [])),
    ("creative gate unverifiable (unknown)", lambda t: any(g.get("compliant") == "unknown" for g in t.get("gates") or [])),
    ("request exclusion", lambda t: bool(_cons(t).get("excluded"))),
    ("shared cap", lambda t: bool(_cons(t).get("groups"))),
    ("pending-secondary bound", lambda t: bool(t.get("secondary_bounds"))),
    ("value per outcome from the text", lambda t: bool(_parsed(t).get("unit_values"))
     and (t.get("request") or {}).get("outcome_value_usd") is None),
)


def mechanism(trace: dict) -> str:
    return next((name for name, applies in MECHANISMS if applies(trace)), "other")


def nollm_rows(ds, case_ids: list[str], workers: int = 8) -> dict[str, dict | None]:
    """Rows of the deterministic pipeline without any LLM, made in memory (nothing is written)."""
    from agent.pipeline import RunContext, run_case
    from agent.runner import load_creative_cache
    rc = RunContext(ds=ds, run_id="ablation-no-llm", use_llm=False, llm=None, creative_cache=load_creative_cache())

    def one(cid: str) -> dict | None:
        try:
            return run_case(rc, cid)[0]
        except Exception:  # reported as "baseline failed"
            return None

    with ThreadPoolExecutor(max_workers=workers) as ex:
        return dict(zip(case_ids, ex.map(one, case_ids)))


def ablation(ds, traces: dict[str, dict]) -> dict:
    ids = [c for c in traces if traces[c].get("row")]
    base = nollm_rows(ds, ids)
    by_mech: dict[str, list[str]] = {}
    failed = [c for c in ids if base[c] is None]
    for c in ids:
        if base[c] is not None and alloc_tuples(base[c]) != alloc_tuples(traces[c]["row"]):
            by_mech.setdefault(mechanism(traces[c]), []).append(c)
    return {"cases": len(ids), "differ": sum(len(v) for v in by_mech.values()), "by_mechanism": by_mech,
            "baseline_failed": failed}


def guardrails(traces: dict[str, dict]) -> list[tuple[str, int, int | None]]:
    """(guardrail, cases where it fired, cases where its fix was kept or None)."""
    def count(pred) -> int:
        return sum(1 for t in traces.values() if pred(t))

    def review(t):
        return (t.get("spec") or {}).get("amount_review") or {}

    def check(t):
        return (t.get("narrative") or {}).get("number_check") or {}

    return [
        ("Spec self-check: a dollar amount in the question that the spec did not use",
         count(lambda t: review(t).get("unaccounted_amounts")), count(lambda t: review(t).get("adopted"))),
        ("Writer self-check: numbers not traced to the evidence",
         count(lambda t: check(t).get("untraced_before")), count(lambda t: check(t).get("repaired"))),
        ("Writer self-check: place names copied from the prompt's examples",
         count(lambda t: check(t).get("example_bleed_before")), count(lambda t: check(t).get("bleed_repaired"))),
        ("Writer self-check: facts that contradict the computed allocation",
         count(lambda t: check(t).get("consistency_issues_before")), count(lambda t: check(t).get("consistency_repaired"))),
        ("Validator dropped invalid writer parts", count(lambda t: (t.get("validation") or {}).get("narrative_errors")), None),
        ("Template fallback for the whole narrative", count(lambda t: (t.get("validation") or {}).get("fallback_used")), None),
        ("Creative gate blocked an option", count(lambda t: any(g.get("compliant") == "false" for g in t.get("gates") or [])), None),
        ("Creative gate could not verify a rule (option blocked)",
         count(lambda t: any(g.get("compliant") == "unknown" for g in t.get("gates") or [])), None),
    ]


def parity(traces: dict[str, dict], csv_path=None) -> dict:
    """Every output.csv cell against the trace row serialized by the pipeline's own CSV writer."""
    from agent.output import to_cells
    path = csv_path or config.OUTPUT_CSV
    if not path.exists():
        return {"missing_file": True}
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    header, body = rows[0], rows[1:]
    by_id = {r[0]: r for r in body}
    mismatches, compared = [], 0
    for cid, r in by_id.items():
        t = traces.get(cid)
        if not t or not t.get("row"):
            continue
        for col, got, want in zip(header, r, to_cells(t["row"])):
            compared += 1
            if got != want:
                mismatches.append(f"{cid}.{col}")
    return {"missing_file": False, "rows": len(body), "with_trace": sum(1 for c in by_id if c in traces),
            "cells": compared, "mismatches": mismatches, "header_ok": tuple(header) == tuple(config.OUTPUT_HEADER),
            "traces_without_row": sorted(c for c in traces if c not in by_id)}


_FIRST_SENTENCE = re.compile(r"^(.*?[.!?])(?:\s|$)", re.S)


def _concise_stats(rows: list[dict]) -> dict:
    words = [len(str(r.get("rationale") or "").split()) for r in rows]
    chars = [len(str(r.get("rationale") or "")) for r in rows]
    funded = [r for r in rows if r.get("allocations_json")]
    lead = 0
    for r in funded:
        text = str(r.get("rationale") or "")
        m = _FIRST_SENTENCE.match(text)
        first = m.group(1) if m else text
        if any(a.get("ad_variant_id") and a["ad_variant_id"] in first for a in r["allocations_json"]):
            lead += 1
    return {"n": len(rows), "words_median": statistics.median(words) if words else 0,
            "words_mean": statistics.fmean(words) if words else 0,
            "chars_median": statistics.median(chars) if chars else 0,
            "chars_mean": statistics.fmean(chars) if chars else 0,
            "funded": len(funded), "lead": lead}


def conciseness(ds, traces: dict[str, dict]) -> tuple[dict, dict | None]:
    import json
    ours = _concise_stats([t["row"] for t in traces.values() if t.get("row")])
    path = ds.root / "sample_output.csv"
    if not path.exists():
        return ours, None
    with open(path, encoding="utf-8", newline="") as fh:
        samples = [dict(r, allocations_json=json.loads(r["allocations_json"] or "[]")) for r in csv.DictReader(fh)]
    return ours, _concise_stats(samples)


def report_lines(ds, traces: dict[str, dict]) -> list[str]:
    """The four sections, as markdown lines for evaluation.md."""
    lines = ["## Ablation: what the LLM stages changed (no-LLM baseline rerun in memory, $0)", ""]
    ab = ablation(ds, traces)
    lines += [f"The deterministic pipeline was rerun without any LLM for the {ab['cases']} evaluated cases and "
              f"compared with this run. {ab['cases'] - ab['differ'] - len(ab['baseline_failed'])} allocations are "
              f"identical; {ab['differ']} differ. Each difference is labelled with the first LLM-derived mechanism "
              "in its trace (menu, quote, gate, exclusion, shared cap, bound, value from the text):", "",
              "| Mechanism | Cases | Examples |", "|---|---|---|"]
    for name, cases in sorted(ab["by_mechanism"].items(), key=lambda kv: (-len(kv[1]), kv[0])):
        lines.append(f"| {name} | {len(cases)} | {', '.join(cases[:6])}{' ...' if len(cases) > 6 else ''} |")
    if ab["baseline_failed"]:
        lines += ["", f"Baseline failed for: {', '.join(ab['baseline_failed'])}"]
    lines += ["", "## Guardrail telemetry", "",
              f"How often each self-check, validator step and fallback fired across the {len(traces)} traces:", "",
              "| Guardrail | Fired (cases) | Fix kept (cases) |", "|---|---|---|"]
    for name, fired, kept in guardrails(traces):
        lines.append(f"| {name} | {fired} | {'-' if kept is None else kept} |")
    par = parity(traces)
    lines += ["", "## Parity: output.csv against the traces", ""]
    if par["missing_file"]:
        lines.append("output.csv was not found, so the parity check was skipped.")
    else:
        lines += [f"- Header matches the output contract: {'yes' if par['header_ok'] else 'NO'}",
                  f"- Rows in output.csv: {par['rows']}; rows with a trace: {par['with_trace']}",
                  f"- Cells compared (each trace row serialized by the pipeline's CSV writer): {par['cells']}; "
                  f"mismatches: {len(par['mismatches'])}" + (f" ({', '.join(par['mismatches'][:10])})" if par["mismatches"] else ""),
                  f"- Evaluated traces with no output.csv row: {len(par['traces_without_row'])}"]
    ours, samples = conciseness(ds, traces)
    lines += ["", "## Rationale length and lead", "",
              "| Rationales | Count | Median words | Mean words | Median chars | Mean chars | First sentence names a funded ad |",
              "|---|---|---|---|---|---|---|"]
    for label, s in (("This run", ours), ("Worked samples (dataset/sample_output.csv)", samples)):
        if s:
            lead = f"{s['lead']}/{s['funded']} ({100 * s['lead'] / s['funded']:.0f}%)" if s["funded"] else "-"
            lines.append(f"| {label} | {s['n']} | {s['words_median']:g} | {s['words_mean']:.1f} | "
                         f"{s['chars_median']:g} | {s['chars_mean']:.0f} | {lead} |")
    lines.append("")
    return lines
