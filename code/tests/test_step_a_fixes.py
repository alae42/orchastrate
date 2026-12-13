"""Unit tests for Step A code, packager, schema, feasibility, spec, and narrative fixes."""
from __future__ import annotations

import json
from types import SimpleNamespace


def test_config_detect_repo_root_checkout_and_flat(tmp_path):
    import config

    checkout = tmp_path / "repo"
    (checkout / "dataset").mkdir(parents=True)
    (checkout / "code").mkdir()
    assert config._detect_repo_root(checkout / "code") == checkout

    flat = tmp_path / "flat_extract"
    (flat / "dataset").mkdir(parents=True)
    assert config._detect_repo_root(flat) == flat


def test_package_submission_guards_and_antigravity_staging(tmp_path, monkeypatch):
    import package_submission as ps

    # missing_scored_traces detects missing scored case_id even when 500+ other files exist
    tdir = tmp_path / "traces"
    tdir.mkdir()
    for i in range(1, 38):
        (tdir / f"sample_{i}.json").write_text("{}", encoding="utf-8")
    (tdir / "case_1.json").write_text("{}", encoding="utf-8")
    assert ps.missing_scored_traces(tdir, ["case_1", "case_2"]) == ["case_2"]

    # relativize_summary strips absolute local path
    sfile = tmp_path / "summary.json"
    sfile.write_text(json.dumps({"output": str(ps.REPO / "output.csv")}), encoding="utf-8")
    ps.relativize_summary(sfile)
    assert json.loads(sfile.read_text(encoding="utf-8"))["output"] == "output.csv"

    # stage_antigravity copies only top-level transcript logs (skips chunks/, scratch/, steps/, playbook)
    conv = tmp_path / "brain" / "conv-1"
    (conv / ".system_generated" / "logs" / "chunks").mkdir(parents=True)
    (conv / ".system_generated" / "steps" / "1").mkdir(parents=True)
    (conv / "scratch").mkdir(parents=True)
    (conv / ".system_generated" / "logs" / "transcript.jsonl").write_text("{}\n", encoding="utf-8")
    (conv / ".system_generated" / "logs" / "chunks" / "chunk_1.jsonl").write_text("{}\n", encoding="utf-8")
    (conv / ".system_generated" / "steps" / "1" / "output.txt").write_text("dump", encoding="utf-8")
    (conv / "scratch" / "note.md").write_text("scratch", encoding="utf-8")
    (conv / "interview_playbook.md").write_text("secret?", encoding="utf-8")

    monkeypatch.setattr(ps, "antigravity_dirs", lambda ids: [conv])
    trace_root = tmp_path / "agent-trace"
    copied = ps.stage_antigravity(["conv-1"], trace_root)

    assert copied == 1
    assert (trace_root / "antigravity" / "conv-1" / ".system_generated" / "logs" / "transcript.jsonl").exists()
    assert not (trace_root / "antigravity" / "conv-1" / ".system_generated" / "logs" / "chunks" / "chunk_1.jsonl").exists()
    assert not (trace_root / "antigravity" / "conv-1" / "scratch" / "note.md").exists()
    assert not (trace_root / "antigravity" / "conv-1" / "interview_playbook.md").exists()
    assert not (trace_root / "antigravity" / "conv-1" / ".system_generated" / "steps" / "1" / "output.txt").exists()

    # Expanded secret patterns catch GitHub tokens and AWS keys
    assert ps._text_has_secret("token=ghp_" + "A" * 32) is not None
    assert ps._text_has_secret("aws=AKIA" + "1234567890ABCDEF") is not None

    # validate_log_txt checks BOM/CRLF/SESSION START/4 labels
    good_log = tmp_path / "good_log.txt"
    good_log.write_bytes(
        b"## [2026-12-13T00:00:00Z] SESSION START\n\ntool=test\n\n"
        b"## [2026-12-13T00:01:00Z] Turn 1\n\nUser Prompt:\nhi\n\n"
        b"Agent Response Summary:\ndone\n\nActions:\n- x\n\nContext:\ntool=test\n"
    )
    assert ps.validate_log_txt(good_log) == []
    bad_log = tmp_path / "bad_log.txt"
    bad_log.write_bytes(b"## [2026-12-13T00:01:00Z] Turn 1\r\nUser Prompt:\nhi\r\n")
    assert len(ps.validate_log_txt(bad_log)) >= 3


def test_validate_allows_menu_option_not_in_ranked():
    from agent.validate import validate_row
    from data.loader import load_dataset
    from tools.allocate import AllocationResult, Constraints, OptionCaps
    from tools.metrics import case_options, metric_entry

    ds = load_dataset()
    req = ds.requests["case_293"]
    options = case_options(ds, req)
    opt = options[0]
    alloc = AllocationResult(
        budget=float(req["budget_usd"]),
        mode="menu",
        ranked=[],  # historically failing / not in ranked
        caps={opt.key: OptionCaps(ad_cap=100.0, scope_cap=100.0)},
        allocations=[{"ad_id": opt.ad_id, "scope_id": opt.scope_id, "amount": 50}],
        unallocated=float(req["budget_usd"]) - 50,
    )
    cons = Constraints(mode="menu", menu=[{"name": "M1", "parts": [{"key": opt.key, "amount": 50}]}])
    row = {
        "case_id": req["case_id"],
        "allocations_json": [{"ad_variant_id": opt.ad_id, "scope": {"scope_id": opt.scope_id}, "allocation_usd": 50}],
        "unallocated_budget_usd": float(req["budget_usd"]) - 50,
        "decision_metrics_json": [metric_entry(o, req) for o in options],
        "creative_recommendations_json": [],
        "comparisons_json": [],
        "evidence_refs_json": [],
        "rationale": "Menu booking rationale.",
    }
    assert validate_row(ds, req, row, options, alloc, cons=cons) == []


def test_pipeline_preserves_spec_error(monkeypatch):
    from agent import pipeline
    from data.loader import load_dataset

    ds = load_dataset()
    rc = pipeline.RunContext(ds=ds, run_id="test-spec-err", use_llm=True, llm=SimpleNamespace(models_used=lambda: {}))

    import agent.spec as spec_mod
    import agent.narrative as nar_mod

    def boom(*a, **kw):
        raise RuntimeError("boom")

    monkeypatch.setattr(spec_mod, "extract_spec", boom)
    monkeypatch.setattr(nar_mod, "write_narrative", lambda *a, **kw: (None, {"error": "skip"}))

    _row, trace = pipeline.run_case(rc, "case_36")
    assert "spec_error:RuntimeError" in trace["validation"]["errors"]
    assert "spec_error:RuntimeError" in trace["validation"]["stage_errors"]


def test_test_option_coercion_and_feasibility_sanitizers():
    from agent.schemas import TestOption, TestSpec
    from tools.feasibility import assess

    # case_598: available_per_arm=32.5 must not drop the whole TestOption
    ts = TestSpec.model_validate({
        "requested": True,
        "options": [{
            "name": "Mumbai slot", "arms": 2, "per_arm_media_usd": 20.0,
            "one_time_fee_usd": 16.0, "total_cost_usd": 56.0,
            "needed_per_arm": 20.0, "available_per_arm": 32.5,
        }],
    })
    assert len(ts.options) == 1
    opt = ts.options[0]
    assert opt.available_per_arm is None
    res = assess(opt, 65.0)
    assert res["estimated_cost_usd"] == 56
    assert res["fits_budget"] is True
    assert "needed_per_arm" not in res  # stripped because it mirrored per_arm_media_usd with no recipient counts

    # case_459: flat-price slot where one_time_fee_usd mirrors total_cost_usd
    slot = TestOption(name="Standard", arms=2, total_cost_usd=28.0, one_time_fee_usd=28.0,
                      needed_per_arm=24, available_per_arm=30, per_arm_per_day=12.0)
    res_slot = assess(slot, 30.0)
    assert res_slot["per_arm_affordable_usd"] == 15
    assert "one_time_fee_usd" not in res_slot


def test_spec_exclusion_and_bound_inheritance_and_pending_metric_null():
    from agent.schemas import Exclusion, RequestSpec, SecondaryBound
    from agent.spec import sanitize_spec
    from data.loader import load_dataset
    from tools.metrics import apply_secondary_bounds, case_options, metric_entry

    ds = load_dataset()
    # case_513: ad-limit_656 has positive cap ($135) for ad_101; ad_id=None creative-rule exclusion
    # must NOT be pinned unconditionally onto ad_101 (creative gates evaluate it instead).
    req513 = ds.requests["case_513"]
    spec513 = RequestSpec(exclusions=[Exclusion(ad_id=None, scope_id="scope_1323", reason="excluded", source="ad-limit_656")])
    clean513, notes513 = sanitize_spec(ds, req513, spec513)
    assert clean513.exclusions == []
    assert any("creative gate checks compliance" in n for n in notes513)

    # case_35: ad-limit_07 is a $0 limit for ad_75; Exclusion with ad_id=None inherits it.
    req35 = ds.requests["case_35"]
    spec35 = RequestSpec(exclusions=[Exclusion(ad_id=None, scope_id="scope_126", reason="cap $0", source="ad-limit_07")])
    clean35, _ = sanitize_spec(ds, req35, spec35)
    assert clean35.exclusions[0].ad_id == "ad_75"

    # case_642: pending secondary with sec_bound keeps secondary.value as None
    req642 = ds.requests["case_642"]
    opts = case_options(ds, req642)
    b = SecondaryBound(ad_id="ad_191", denominator=100, adjudicated=98, adjudicated_events=0, unresolved=2, rule="worst_case")
    apply_secondary_bounds(opts, [b], req642)
    pending_opt = next(o for o in opts if o.ad_id == "ad_191")
    entry = metric_entry(pending_opt, req642)
    assert entry["secondary"]["status"] == "pending"
    assert entry["secondary"]["value"] is None
    assert entry["secondary"]["worst_case_pct"] == 2.0


def test_funnel_counts_excludes_operational_outcomes():
    from data.loader import load_dataset
    from tools.metrics import case_options
    from tools.pack import funnel_counts

    ds = load_dataset()
    for cid in ("case_164", "case_323"):
        req = ds.requests[cid]
        for o in case_options(ds, req):
            fc = funnel_counts(ds, req, o)
            if isinstance(o.outcomes, int):
                assert fc.get(req["success_event"]) == o.outcomes


def test_narrative_consistency_checks_and_finalize():
    from agent.narrative import _consistency_issues, finalize
    from agent.schemas import ComparisonOut, CreativeRec, NarrativeOut
    from data.loader import load_dataset

    alloc = SimpleNamespace(allocations=[{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 100}])
    pack = {
        "wants": {"comparisons": True, "analyzed": False, "proposed": True, "creative": False},
        "scopes": [{"scope_id": "scope_1", "region": "Northeast", "max_spend_usd": 100}],
        "allocation": {"allocations": [{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 100}]},
        "options": [{"deck_credit_fact": "ad_2: 88 of 154"}],
        "tests": [],
    }
    bad = NarrativeOut(
        rationale="We fund ad_1 in the pack; Northeast still has $100 of cap room left.",
        comparisons=[],
    )
    issues = _consistency_issues(bad, pack, alloc)
    assert len(issues) == 4  # in-the-pack, missing proposed, missing deck, exhausted cap room

    # finalize strips superseded ad-limit_767 creative rec in case_249
    ds = load_dataset()
    req = ds.requests["case_249"]
    out = NarrativeOut(
        rationale="Ok.",
        creative_recommendations=[
            CreativeRec(ad_variant_id="ad_192", element="old", proposed_change="drop", source_id="ad-limit_767"),
            CreativeRec(ad_variant_id="ad_192", element="new", proposed_change="keep", source_id="ad-limit_771"),
        ],
    )
    fin = finalize(ds, req, None, out, {"wants": {"comparisons": False, "creative": True}, "tests": []}, alloc)
    assert [c["source_id"] for c in fin["creative_recommendations"]] == ["ad-limit_771"]

    # finalize appends pooled delivery_ids when multi-delivery A/B finding omits them
    req2 = ds.requests["case_36"]
    # Find a visible ab_test with >2 rows
    multi_cid = next(
        cid for cid in ds.ab_by_comparison
        if len({r["delivery_id"] for r in ds.ab_by_comparison[cid]}) > len({r["arm_id"] for r in ds.ab_by_comparison[cid]})
    )
    rows = ds.ab_by_comparison[multi_cid]
    as_of = max(r["reported_on"] for r in rows)
    fake_req = dict(req2, as_of=as_of)
    out2 = NarrativeOut(
        rationale="Ok.",
        comparisons=[ComparisonOut(status="analyzed", comparison_id=multi_cid,
                                   arms=sorted({r["arm_id"] for r in rows}), finding="Arm A wins.")],
    )
    fin2 = finalize(ds, fake_req, None, out2, {"wants": {"comparisons": True, "analyzed": True, "proposed": False, "creative": False}}, alloc)
    assert "Experiment deliveries:" in fin2["comparisons"][0]["finding"]


def test_funnel_counts_operational_fallback():
    from tools.metrics import Option
    from tools.pack import funnel_counts

    opt = Option(case_id="c1", ad_id="ad_1", scope_id="scope_1", spend=10.0, outcomes=5, primary_status="confirmed",
                 primary_value=2.0, sec_num=0, sec_den=10, sec_rate=0.0, sec_status="confirmed", meets_limit=True,
                 deliveries=[{"delivery_id": "d1"}])
    fake_ds = SimpleNamespace(outcomes_by_delivery={
        "d1": [
            {"report_id": "r1", "event": "order", "reported_on": "2026-01-01", "count": 5, "measurement_definition": "signed reconciliation"},
            {"report_id": "r2", "event": "order", "reported_on": "2026-01-02", "count": 99, "measurement_definition": "operational dashboard export"},
            {"report_id": "r3", "event": "dashboard_display", "reported_on": "2026-01-02", "count": 0, "measurement_definition": "dashboard placeholder"},
        ]
    })
    fc = funnel_counts(fake_ds, {"as_of": "2026-01-05"}, opt)
    assert fc["order"] == 5  # authoritative wins over operational export
    assert fc["dashboard_display"] == 0  # fallback when no authoritative row exists


def test_narrative_targeted_consistency_guards():
    from agent.narrative import _consistency_issues
    from agent.schemas import NarrativeOut

    alloc = SimpleNamespace(allocations=[{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 150}])

    # case_134 / case_210: unasked or unfulfilled-conditional test does not force proposed comparison
    for q in (
        "What can we claim and where could we repeat it?",
        "Recommend a follow-up creative test only if the current cohort has a settled count of zero.",
    ):
        pack = {
            "request": {"question": q},
            "wants": {"proposed": True},
            "allocation": {"allocations": [{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 150}], "unallocated_usd": 0},
            "options": [{"qualifying_outcomes": None}],
        }
        assert _consistency_issues(NarrativeOut(rationale="We fund ad_1."), pack, alloc) == []

    # _DECK_MENTION_RE accepts "the deck's 105..." (case_261) but catches omission ("credited" alone, case_546)
    pack_deck = {"options": [{"deck_credit_fact": "ad_2: 75 of 105"}], "allocation": {"allocations": [], "unallocated_usd": 0}}
    assert _consistency_issues(NarrativeOut(rationale="The deck's 105 credited outcomes include 75 settled."), pack_deck, alloc) == []
    assert len(_consistency_issues(NarrativeOut(rationale="An outcome is credited once settled."), pack_deck, alloc)) == 1

    # case_94: Parbhani unexhausted $150 cap room must NOT false-fire when Nashik $150 is exhausted
    pack_94 = {
        "scopes": [
            {"scope_id": "scope_1", "region": "Nashik", "max_spend_usd": 150},
            {"scope_id": "scope_2", "region": "Parbhani", "max_spend_usd": 150},
        ],
        "allocation": {"allocations": [{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 150}], "unallocated_usd": 0},
    }
    assert _consistency_issues(NarrativeOut(rationale="We fund ad_1. Parbhani still has $150 of cap room."), pack_94, alloc) == []

    # case_89: unallocated=0 contradiction; image-only "video" vs "video-free"
    pack_img = {
        "allocation": {"allocations": [{"ad_id": "ad_1", "scope_id": "scope_1", "amount": 150}], "unallocated_usd": 0},
        "creatives": {"ad_1": {"media": [{"path": "media/brand/hero.jpg"}]}},
    }
    assert len(_consistency_issues(NarrativeOut(rationale="We fund ad_1, so $150 stays unallocated."), pack_img, alloc)) == 1
    assert len(_consistency_issues(NarrativeOut(rationale="We fund the ad_1 video ad."), pack_img, alloc)) == 1
    assert _consistency_issues(NarrativeOut(rationale="We fund the ad_1 video-free ad."), pack_img, alloc) == []


def test_validate_menu_whitelist_checks_budget_and_shared_helpers():
    from agent.pipeline import _comparison_ok
    from agent.validate import comparison_errors, creative_errors, validate_row
    from data.loader import load_dataset
    from tools.allocate import AllocationResult, Constraints, OptionCaps
    from tools.metrics import case_options, metric_entry

    ds = load_dataset()
    req = ds.requests["case_293"]
    options = case_options(ds, req)
    opt = options[0]
    alloc = AllocationResult(
        budget=float(req["budget_usd"]), mode="menu", ranked=[],
        caps={opt.key: OptionCaps(ad_cap=100.0, scope_cap=100.0)},
        allocations=[{"ad_id": opt.ad_id, "scope_id": opt.scope_id, "amount": 150}],
        unallocated=float(req["budget_usd"]) - 150,
    )
    # Menu item exceeds per-key cap $100 -> rejected by _menu_option_usable -> validate_row rejects allocation
    cons = Constraints(mode="menu", menu=[{"name": "M1", "parts": [{"key": opt.key, "amount": 150}]}])
    row = {
        "case_id": req["case_id"],
        "allocations_json": [{"ad_variant_id": opt.ad_id, "scope": {"scope_id": opt.scope_id}, "allocation_usd": 150}],
        "unallocated_budget_usd": float(req["budget_usd"]) - 150,
        "decision_metrics_json": [metric_entry(o, req) for o in options],
        "creative_recommendations_json": [], "comparisons_json": [], "evidence_refs_json": [], "rationale": "Ok.",
    }
    errs = validate_row(ds, req, row, options, alloc, cons=cons)
    assert any("not a fundable option" in e for e in errs)
    assert not _comparison_ok(ds, req, {"status": "proposed", "comparison_id": "ab-test_1", "arms": [], "varied": [], "held_fixed": [], "decision_rule": "x"})
    assert comparison_errors(ds, req, {"status": "bad", "arms": [], "varied": [], "held_fixed": []})
    assert creative_errors(ds, req, {"ad_variant_id": "ad_99999", "element": "", "proposed_change": ""})


def test_main_replay_explain_manifest_and_verify(tmp_path, monkeypatch):
    import config
    import main as cli
    import package_submission as ps
    from agent.runner import write_manifest
    from data.loader import load_dataset

    # --explain on saved trace (if present) and missing trace
    if (config.TRACES_DIR / "case_36.json").exists():
        assert cli.main(["--explain", "case_36"]) == 0
    assert cli.main(["--explain", "case_nonexistent_999"]) == 2

    # --replay-traces on both standard (case_36) and gated (case_75) traces into temp runs dir
    if (config.TRACES_DIR / "case_36.json").exists() and (config.TRACES_DIR / "case_75.json").exists():
        runs_tmp = tmp_path / "runs"
        monkeypatch.setattr(config, "RUNS_DIR", runs_tmp)
        assert cli.main(["--replay-traces", "--cases", "scored", "--case", "case_36", "--case", "case_75", "--quiet"]) == 0
        manifests = list(runs_tmp.glob("*-replay-scored/manifest.json"))
        assert len(manifests) == 1
        m = json.loads(manifests[0].read_text(encoding="utf-8"))
        assert m["mode"] == "replay-traces" and m["cases"] == 2

    # write_manifest works standalone
    ds = load_dataset()
    mdir = tmp_path / "run1"
    mdir.mkdir()
    write_manifest(mdir, {"run_id": "run1", "mode": "no-llm", "cases": 1, "output": "missing.csv"}, ds)
    assert (mdir / "manifest.json").is_file()

    # package_submission.verify catches missing files cleanly on a temp repo
    monkeypatch.setattr(ps, "REPO", tmp_path)
    monkeypatch.setattr(config, "OUTPUT_CSV", tmp_path / "output.csv")
    assert ps.verify_submission() == 1


def test_compact_gates_strips_only_contradicting_visual_check(monkeypatch):
    from agent.narrative import build_pack
    from agent.pipeline import RunContext
    from agent.runner import load_creative_cache
    from data.loader import load_dataset
    from tools.allocate import AllocationResult
    from tools.metrics import case_options
    from tools.registry import ToolContext

    ds = load_dataset()
    req = ds.requests["case_75"]
    opts = case_options(ds, req)
    alloc = AllocationResult(budget=float(req["budget_usd"]), mode="standard")
    rc = RunContext(ds=ds, run_id="test", creative_cache=load_creative_cache())
    tc = ToolContext(ds, req, rc.creative_cache)
    cons_notes = {"gates": [
        {"ad_id": "ad_54", "scope_id": "scope_1102", "source": "ad-limit_638", "compliant": "true",
         "visual_check": {"compliant": "false", "reason": "stale"}},
        {"ad_id": "ad_55", "scope_id": "scope_1102", "source": "ad-limit_639", "compliant": "true",
         "visual_check": {"compliant": "true", "reason": "ok"}},
    ]}
    pack = build_pack(rc, req, None, opts, alloc, tc, cons_notes=cons_notes)
    g54 = next(g for g in pack["gates"] if g["ad_id"] == "ad_54")
    g55 = next(g for g in pack["gates"] if g["ad_id"] == "ad_55")
    assert "visual_check" not in g54
    assert g55["visual_check"]["compliant"] == "true"
