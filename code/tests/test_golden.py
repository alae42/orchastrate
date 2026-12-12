"""Golden tests against the 37 worked samples (dataset/sample_output.csv)."""
from __future__ import annotations

import csv
import json

import pytest

import config
from data.loader import load_dataset
from tools.metrics import case_options, metric_entry


def _golden_rows() -> dict:
    path = config.DATASET_DIR / "sample_output.csv"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8", newline="") as fh:
        return {r["case_id"]: r for r in csv.DictReader(fh)}


GOLDEN = _golden_rows()
SAMPLE_IDS = list(GOLDEN)

pytestmark = pytest.mark.skipif(not GOLDEN, reason="dataset/sample_output.csv not present")


def _close(a, b) -> bool:
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    return abs(float(a) - float(b)) < 1e-6


def compare_metrics(case_id: str) -> list[str]:
    """Return a list of mismatch descriptions for one sample case (empty = exact match)."""
    ds = load_dataset()
    req = ds.requests[case_id]
    ours = {(m["ad_variant_id"], m["scope"]["scope_id"]): m
            for m in (metric_entry(o, req) for o in case_options(ds, req))}
    gold = {(m["ad_variant_id"], m["scope"]["scope_id"]): m
            for m in json.loads(GOLDEN[case_id]["decision_metrics_json"])}
    errors = []
    if set(ours) != set(gold):
        errors.append(f"option set differs: extra={sorted(set(ours) - set(gold))} "
                      f"missing={sorted(set(gold) - set(ours))}")
    for key in set(ours) & set(gold):
        o, g = ours[key], gold[key]
        for fld in ("spend_usd", "qualifying_outcomes"):
            if fld in g and not _close(o[fld], g[fld]):
                errors.append(f"{key} {fld}: ours={o[fld]} gold={g[fld]}")
        for part, fields in (("primary", ("name", "unit", "status")), ("secondary", ("name", "unit", "status", "operator"))):
            for fld in fields:
                if o[part][fld] != g[part][fld]:
                    errors.append(f"{key} {part}.{fld}: ours={o[part][fld]} gold={g[part][fld]}")
            if not _close(o[part]["value"], g[part]["value"]):
                errors.append(f"{key} {part}.value: ours={o[part]['value']} gold={g[part]['value']}")
        if o["secondary"]["meets_limit"] != g["secondary"]["meets_limit"]:
            errors.append(f"{key} meets_limit: ours={o['secondary']['meets_limit']} gold={g['secondary']['meets_limit']}")
        if not _close(o["secondary"]["limit"], g["secondary"]["limit"]):
            errors.append(f"{key} limit: ours={o['secondary']['limit']} gold={g['secondary']['limit']}")
    return errors


@pytest.mark.parametrize("case_id", SAMPLE_IDS)
def test_metrics_match_golden(case_id):
    assert compare_metrics(case_id) == []


def test_metric_row_count_is_270():
    ds = load_dataset()
    total = sum(len(case_options(ds, ds.requests[c])) for c in SAMPLE_IDS)
    assert total == 270


def compare_allocation(case_id: str) -> list[str]:
    from tools.allocate import allocate
    ds = load_dataset()
    req = ds.requests[case_id]
    res = allocate(ds, req, case_options(ds, req))
    ours = sorted((a["ad_id"], a["scope_id"], a["amount"]) for a in res.allocations)
    gold_rows = json.loads(GOLDEN[case_id]["allocations_json"])
    gold = sorted((a["ad_variant_id"], a["scope"]["scope_id"], a["allocation_usd"]) for a in gold_rows)
    errors = []
    if ours != gold:
        errors.append(f"allocations ours={ours} gold={gold}")
    gold_un = float(GOLDEN[case_id]["unallocated_budget_usd"])
    if abs(float(res.unallocated) - gold_un) > 1e-6:
        errors.append(f"unallocated ours={res.unallocated} gold={gold_un}")
    return errors


@pytest.mark.parametrize("case_id", SAMPLE_IDS)
def test_allocation_matches_golden(case_id):
    assert compare_allocation(case_id) == []
