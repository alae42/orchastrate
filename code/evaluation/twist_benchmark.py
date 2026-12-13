"""Independent hand-verified twist benchmark for the evaluator (never reads trace['spec']).

Trace-based rule checks verify internal consistency against the agent's extracted spec, which means
a --no-llm baseline that ignores request-specific rules can still score 500/500 on deterministic
checks alone. This module grades 28 hand-derived scored twist cases across 10 twist families
directly against their expected allocations, independent of how the agent parsed the request.
"""
from __future__ import annotations

from collections import Counter

# Each entry: case_id -> (twist_family, sorted list of (ad_id, scope_id, allocation_usd))
# Every expected answer was derived from the raw dataset tables, question text, and served media.
TWIST_BENCHMARK: dict[str, tuple[str, list[tuple[str, str, int]]]] = {
    "case_36": ("unit_value", [("ad_09", "scope_1379", 125)]),
    "case_44": ("unit_value", [("ad_50", "scope_1380", 125)]),
    "case_54": ("indivisible_block", [("ad_41", "scope_336", 150)]),
    "case_59": ("reservation", [("ad_101", "scope_340", 135)]),
    "case_61": ("placement_approval", [("ad_64", "scope_1087", 140)]),
    "case_64": ("placement_approval", [("ad_132", "scope_1089", 120)]),
    "case_75": ("creative_limit_rule", [("ad_54", "scope_1102", 130)]),
    "case_82": ("shared_cap", [("ad_135", "scope_1381", 72), ("ad_136", "scope_1382", 38)]),
    "case_103": ("creative_limit_rule", [("ad_55", "scope_1115", 108)]),
    "case_157": ("placement_approval", [("ad_98", "scope_1141", 130)]),
    "case_171": ("placement_approval", [("ad_68", "scope_1151", 145)]),
    "case_242": ("placement_approval", [("ad_97", "scope_1188", 130)]),
    "case_257": ("placement_approval", [("ad_63", "scope_1192", 140)]),
    "case_293": ("fixed_menu", [("ad_12", "scope_292", 60), ("ad_13", "scope_291", 60)]),
    "case_323": ("operational_export", [("ad_05", "scope_490", 120)]),
    "case_429": ("secondary_floor_zero", []),
    "case_433": ("test_slot_exclusivity", [("ad_24", "scope_253", 110)]),
    "case_442": ("fixed_menu", [("ad_12", "scope_294", 58), ("ad_13", "scope_293", 42)]),
    "case_452": ("placement_approval", [("ad_72", "scope_1297", 150)]),
    "case_459": ("creative_limit_rule", [("ad_24", "scope_1306", 110)]),
    "case_470": ("negative_net_reservation", []),
    "case_513": ("creative_limit_zero", []),
    "case_581": ("placement_approval", [("ad_67", "scope_1344", 145)]),
    "case_599": ("placement_approval", [("ad_58", "scope_1358", 135)]),
    "case_638": ("image_crop_rule", [("ad_188", "scope_1453", 150)]),
    "case_639": ("image_crop_rule", []),
    "case_642": ("pending_audit_bound", [("ad_191", "scope_1462", 140)]),
    "case_643": ("pending_audit_bound", [("ad_107", "scope_1464", 140)]),
}


def _alloc_tuple(row: dict) -> list[tuple[str, str, int]]:
    allocs = row.get("allocations_json") or []
    return sorted((a["ad_variant_id"], a["scope"]["scope_id"], int(a["allocation_usd"])) for a in allocs)


def evaluate_twist_benchmark(traces: dict[str, dict]) -> dict:
    """Compare traced allocations against the independent hand-verified twist expectations."""
    total = 0
    matched = 0
    mismatches = []
    by_family_total: Counter[str] = Counter()
    by_family_ok: Counter[str] = Counter()
    for cid, (family, expected) in TWIST_BENCHMARK.items():
        t = traces.get(cid)
        if not t or not t.get("row"):
            continue
        total += 1
        by_family_total[family] += 1
        got = _alloc_tuple(t["row"])
        if got == expected:
            matched += 1
            by_family_ok[family] += 1
        else:
            mismatches.append({"case_id": cid, "family": family, "expected": expected, "got": got})
    return {
        "total": total,
        "matched": matched,
        "mismatches": mismatches,
        "by_family": {f: (by_family_ok[f], by_family_total[f]) for f in sorted(by_family_total)},
    }
