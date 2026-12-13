"""Offline ($0) hardening tests for output contract, packager portability/secrets, and evaluator edge cases."""
from __future__ import annotations

import copy
import json

import config
from agent.output import check_csv, write_csv
from agent.pipeline import RunContext, run_case
from data.loader import load_dataset
from evaluation import ablation
from evaluation import main as ev_main
import package_submission as pkg


def _sample_row(case_id: str = "case_01") -> dict:
    return {
        "case_id": case_id,
        "allocations_json": [{"ad_variant_id": "ad_1", "scope": {"scope_id": "scope_1"}, "allocation_usd": 50}],
        "unallocated_budget_usd": 10.0,
        "decision_metrics_json": [{"ad_variant_id": "ad_1"}],
        "creative_recommendations_json": [],
        "comparisons_json": [],
        "evidence_refs_json": [{"source_id": "case_01"}],
        "rationale": "Fund ad_1 in scope_1 with $50.",
    }


def test_output_write_and_check_csv_roundtrip_and_failures(tmp_path):
    path = tmp_path / "out.csv"
    rows = [_sample_row("case_01"), _sample_row("case_02")]
    write_csv(path, rows)
    assert check_csv(path, ["case_01", "case_02"]) == []

    good_bytes = path.read_bytes()
    assert not good_bytes.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" not in good_bytes

    # UTF-8 BOM rejected
    bom_path = tmp_path / "bom.csv"
    bom_path.write_bytes(b"\xef\xbb\xbf" + good_bytes)
    assert any("BOM" in p for p in check_csv(bom_path, ["case_01", "case_02"]))

    # CRLF line endings rejected
    crlf_path = tmp_path / "crlf.csv"
    crlf_path.write_bytes(good_bytes.replace(b"\n", b"\r\n"))
    assert any("CRLF" in p for p in check_csv(crlf_path, ["case_01", "case_02"]))

    # Malformed JSON cell rejected (note CSV quotes internal strings as "")
    bad_json = tmp_path / "bad_json.csv"
    bad_json.write_text(good_bytes.decode("utf-8").replace('[{""ad_variant_id"":""ad_1""}]', "{bad"), encoding="utf-8")
    assert any("not JSON" in p for p in check_csv(bad_json, ["case_01", "case_02"]))

    # Wrong column count rejected
    bad_cols = tmp_path / "bad_cols.csv"
    lines = good_bytes.decode("utf-8").splitlines()
    lines[1] = "case_01,[]"
    bad_cols.write_text("\n".join(lines) + "\n", encoding="utf-8")
    assert any("fields" in p for p in check_csv(bad_cols, ["case_01", "case_02"]))

    # Missing / duplicate case_ids rejected
    dup_path = tmp_path / "dup.csv"
    write_csv(dup_path, [_sample_row("case_01"), _sample_row("case_01")])
    assert any("duplicates 1" in p and "case_02" in p for p in check_csv(dup_path, ["case_01", "case_02"]))


def test_relativize_summary_cross_platform_and_scan_secrets(tmp_path):
    # Repo-relative path converts cleanly
    repo_summary = tmp_path / "repo_sum.json"
    repo_out = config.REPO_ROOT / "output.csv"
    repo_summary.write_text(json.dumps({"output": str(repo_out)}), encoding="utf-8")
    pkg.relativize_summary(repo_summary)
    assert json.loads(repo_summary.read_text(encoding="utf-8"))["output"] == "output.csv"

    # Windows, POSIX, and UNC paths never leak absolute hosts/directories
    for raw_path in (r"C:\other\checkout\output.csv", "/tmp/grader/output.csv", r"\\host\share\run\output.csv"):
        p = tmp_path / "abs_sum.json"
        p.write_text(json.dumps({"output": raw_path}), encoding="utf-8")
        pkg.relativize_summary(p)
        assert json.loads(p.read_text(encoding="utf-8"))["output"] == "output.csv"

    # scan_secrets catches real-shaped credentials constructed at runtime, while ignoring KNOWN_TEST_VALUES
    scan_dir = tmp_path / "scan"
    scan_dir.mkdir()
    safe_file = scan_dir / "notes.txt"
    safe_file.write_text("Test key " + "=".join(["DEEPSEEK_API_KEY", pkg.KNOWN_TEST_VALUES[0]]) + "\n", encoding="utf-8")
    assert pkg.scan_secrets(scan_dir) == []

    fake_sk = "-".join(["sk", "aB3dE6fG9h" * 3])
    fake_gh = "_".join(["ghp", "x9Y8z7W6u5" * 4])
    (scan_dir / "leak.txt").write_text(f"token_a={fake_sk}\ntoken_b={fake_gh}\n", encoding="utf-8")
    hits = pkg.scan_secrets(scan_dir)
    assert len(hits) == 1 and "leak.txt" in hits[0]


def test_bound_passes_strict_operators_and_multiplier():
    req = {"question": "98 of 100 settled, worst case strictly below 5% with at most 2 per unresolved", "secondary_operator": "<", "secondary_limit_pct": 5.0}
    base_spec = {
        "ad_id": "ad_1",
        "scope_id": "scope_1",
        "denominator": 100,
        "adjudicated_events": 2,
        "unresolved": 1,
        "max_events_per_unresolved": 2,
        "rule": "worst_case",
    }
    # Worst case = (2 + 1*2) / 100 = 4% < 5% -> True
    assert ev_main.bound_passes(req, {"spec": {"parsed": {"secondary_bounds": [base_spec]}}}, ("ad_1", "scope_1")) is True

    # 2 unresolved at max 2/ea => (2 + 2*2) / 100 = 6% (strictly < 5% fails; best case 2% passes only if rule == best_case)
    too_high = dict(base_spec, unresolved=2)
    req2 = dict(req, question="100 total, 2 settled, 2 unresolved")
    assert ev_main.bound_passes(req2, {"spec": {"parsed": {"secondary_bounds": [too_high]}}}, ("ad_1", "scope_1")) is False

    # Exact tie on strict > fails, while >= passes
    tie_spec = dict(base_spec, unresolved=1, max_events_per_unresolved=1, adjudicated_events=4, rule="best_case")
    req_gt = {"question": "100 total, 4 events", "secondary_operator": ">", "secondary_limit_pct": 5.0}
    assert ev_main.bound_passes(req_gt, {"spec": {"parsed": {"secondary_bounds": [tie_spec]}}}, ("ad_1", "scope_1")) is False
    req_gte = dict(req_gt, secondary_operator=">=")
    assert ev_main.bound_passes(req_gte, {"spec": {"parsed": {"secondary_bounds": [tie_spec]}}}, ("ad_1", "scope_1")) is True


def test_evaluate_case_flags_post_cutoff_tool_return_and_unknown_gate_ablation():
    ds = load_dataset()
    _row, trace = run_case(RunContext(ds=ds, llm=None, use_llm=False, run_id="test-e3"), "case_01")
    tampered = copy.deepcopy(trace)
    as_of = ds.requests["case_01"]["as_of"]
    future_rid = next(
        rid for rid, rep in ds.secondary_reports.items()
        if rep.get("reported_on") and str(rep["reported_on"]) > as_of
    )
    tampered["tool_calls"].append({"name": "query_performance", "args": {}, "result_ids": [future_rid]})
    res = ev_main.evaluate_case(ds, tampered)
    assert res["verdict"] == "FAIL"
    assert any(f"E3 tool returned {future_rid} published after the cutoff" in h for h in res["hard"])

    # Unknown gate mechanism label in ablation
    assert ablation.mechanism({"gates": [{"compliant": "unknown"}]}) == "creative gate unverifiable (unknown)"


def test_run_resolvers_ignore_replay_scored_dirs(tmp_path, monkeypatch):
    runs = tmp_path / "runs"
    for name in ("20261213T082550Z-scored", "20261213T099999Z-nollm-scored", "20261213T099999Z-replay-scored"):
        d = runs / name
        d.mkdir(parents=True)
        (d / "summary.json").write_text('{"mode": "llm", "cases": 500}', encoding="utf-8")
    monkeypatch.setattr(pkg, "CODE_DIR", tmp_path)
    monkeypatch.setattr(config, "RUNS_DIR", runs)
    assert pkg.final_run_id() == "20261213T082550Z-scored"
    assert ev_main.resolve_run("latest") == "20261213T082550Z-scored"
