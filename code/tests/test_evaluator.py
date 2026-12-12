"""The evaluator must catch broken plans (not just pass good ones)."""
import copy
import json

from data.loader import load_dataset
from evaluation.main import evaluate_case


def _trace(case_id="case_01"):
    """Build the trace with the deterministic pipeline (no files or keys needed)."""
    from agent.pipeline import RunContext, run_case
    _row, trace = run_case(RunContext(ds=load_dataset(), run_id="test"), case_id)
    return json.loads(json.dumps(trace, default=str))


def test_good_sample_trace_passes():
    ds = load_dataset()
    assert evaluate_case(ds, _trace())["verdict"] in ("PASS", "WARN")


def test_overspend_and_failing_option_are_caught():
    ds = load_dataset()
    t = copy.deepcopy(_trace())
    # fund the Boston video that misses the uninstall limit, above its scope cap
    t["row"]["allocations_json"].append({"ad_variant_id": "ad_13", "scope": {"scope_id": "scope_110"}, "allocation_usd": 90})
    res = evaluate_case(ds, t)
    assert res["verdict"] == "FAIL"
    joined = " ".join(res["hard"])
    assert "D4" in joined and "D3" in joined


def test_future_citation_is_caught():
    ds = load_dataset()
    t = copy.deepcopy(_trace())
    t["row"]["evidence_refs_json"].append({"source_id": "secondary-report_05", "detail": "published after the cutoff"})
    res = evaluate_case(ds, t)
    assert res["verdict"] == "FAIL" and any("E3" in h for h in res["hard"])


def test_wrong_metric_value_is_caught():
    ds = load_dataset()
    t = copy.deepcopy(_trace())
    t["row"]["decision_metrics_json"][0]["primary"]["value"] = 1.23
    res = evaluate_case(ds, t)
    assert res["verdict"] == "FAIL" and any("R1" in h for h in res["hard"])
