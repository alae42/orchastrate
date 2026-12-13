"""Independent hand-verified twist benchmark for the evaluator (never reads trace['spec']).

Trace-based rule checks verify internal consistency against the agent's extracted spec, which means
a --no-llm baseline that ignores request-specific rules can still score 500/500 on deterministic
checks alone. This module grades 28 hand-derived scored twist cases across 14 twist families
directly against their expected allocations, independent of how the agent parsed the request.

The expectations are evaluator regression data in twist_benchmark_cases.json. Only this module and
the tests read that file; nothing under agent/ or tools/ imports it, so no answer reaches the pipeline.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

CASES_FILE = Path(__file__).with_name("twist_benchmark_cases.json")


def _load_cases(path: Path = CASES_FILE) -> dict[str, tuple[str, list[tuple[str, str, int]]]]:
    """case_id -> (twist_family, sorted list of (ad_id, scope_id, allocation_usd))."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    return {c["case_id"]: (c["family"], sorted((a, s, int(v)) for a, s, v in c["allocations"]))
            for c in doc["cases"]}


TWIST_BENCHMARK = _load_cases()


def alloc_tuples(row: dict) -> list[tuple[str, str, int]]:
    allocs = row.get("allocations_json") or []
    return sorted((a["ad_variant_id"], a["scope"]["scope_id"], int(a["allocation_usd"])) for a in allocs)


def evaluate_twist_benchmark(traces: dict[str, dict]) -> dict:
    """Compare traced allocations against the independent hand-verified twist expectations."""
    mismatches = []
    by_family_total: Counter[str] = Counter()
    by_family_ok: Counter[str] = Counter()
    for cid, (family, expected) in TWIST_BENCHMARK.items():
        t = traces.get(cid)
        if not t or not t.get("row"):
            continue
        by_family_total[family] += 1
        got = alloc_tuples(t["row"])
        if got == expected:
            by_family_ok[family] += 1
        else:
            mismatches.append({"case_id": cid, "family": family, "expected": expected, "got": got})
    return {
        "total": sum(by_family_total.values()),
        "matched": sum(by_family_ok.values()),
        "mismatches": mismatches,
        "by_family": {f: (by_family_ok[f], by_family_total[f]) for f in sorted(by_family_total)},
    }
