"""Question-sourced creative gates: every fundable ad in the review is checked against a
placement-level rule, and only question-rule payloads carry the version-selection note
(limit-rule payloads stay byte-identical, so their cached verdicts still apply)."""
from __future__ import annotations

import json

import pytest

from agent.gates import QUESTION_RULE_NOTE, gate_candidates, judge_gates
from agent.schemas import RequestSpec
from data.loader import load_dataset
from tools.metrics import case_options


@pytest.fixture(scope="module")
def ds():
    return load_dataset()


def _spec(gates):
    return RequestSpec.model_validate({"creative_gates": gates})


def _keys(cands):
    return sorted((c["ad_id"], c["scope_id"]) for c in cands)


def test_rule_with_wrong_ad_ids_still_covers_every_option(ds):
    req = ds.requests["case_64"]
    opts = case_options(ds, req)
    spec = _spec([{"scope_id": "scope_1089", "ad_ids": ["ad_132", "ad_134"], "source": "question",
                   "requirement": "Shipped creative must use views-without-conversions creative and copy"}])
    cands = gate_candidates(ds, req, opts, spec)
    assert ("ad_131", "scope_1089") in _keys(cands) and ("ad_132", "scope_1089") in _keys(cands)


def test_rule_scoped_to_one_scope_covers_the_other_scope(ds):
    req = ds.requests["case_452"]
    opts = case_options(ds, req)
    spec = _spec([{"scope_id": "scope_1297", "ad_ids": ["ad_71", "ad_72", "ad_73"], "source": "question",
                   "requirement": "Shipped creative must use Parbhani participating parlour wording"}])
    keys = _keys(gate_candidates(ds, req, opts, spec))
    assert ("ad_71", "scope_1296") in keys and ("ad_72", "scope_1297") in keys


def test_rule_aimed_at_one_ad_stays_with_that_ad(ds):
    req = ds.requests["case_426"]
    opts = case_options(ds, req)
    spec = _spec([{"scope_id": "scope_297", "ad_ids": ["ad_21"], "source": "question",
                   "requirement": "Use the actual footage"}])
    keys = _keys(gate_candidates(ds, req, opts, spec))
    assert keys == [("ad_21", "scope_297")]


class _FakeLLM:
    def __init__(self):
        self.payloads = []

    def chat_json(self, role, messages, validator=None, case_id=None, max_tokens=None, **kw):
        text = messages[-1]["content"]
        self.payloads.append(json.loads(text.split("INPUT:\n", 1)[1]))
        ad = self.payloads[-1]["rule"]["ad_id"]
        return validator({"results": [{"ad_id": ad, "compliant": "true"}]}), [], "{}"


class _RC:
    def __init__(self, ds):
        self.ds, self.creative_cache, self.llm = ds, {}, _FakeLLM()


class _TC:
    def __init__(self):
        self.calls = []


def test_only_question_rules_carry_the_version_note(ds):
    req = ds.requests["case_64"]
    rc = _RC(ds)
    cands = [{"scope_id": "scope_1089", "ad_id": "ad_131", "requirement": "x", "source": "question"},
             {"scope_id": "scope_1089", "ad_id": "ad_132", "requirement": "y", "source": "ad-limit_1"}]
    judge_gates(rc, req, cands, _TC())
    q, lim = rc.llm.payloads
    assert q["question_rule_note"] == QUESTION_RULE_NOTE
    assert [a["ad_id"] for a in q["other_ads_in_review"]] == ["ad_132"]
    assert "question_rule_note" not in lim and "other_ads_in_review" not in lim
    assert set(lim) == {"as_of", "rule", "creative"}


class _JointFakeLLM:
    def __init__(self, verdicts):
        self.verdicts, self.payloads = verdicts, []

    def chat_json(self, role, messages, validator=None, case_id=None, max_tokens=None, **kw):
        p = json.loads(messages[-1]["content"].split("INPUT:\n", 1)[1])
        self.payloads.append(p)
        ads = [c["ad_id"] for c in p["candidates"]] if "candidates" in p else [p["rule"]["ad_id"]]
        obj = {"results": [{"ad_id": a, "compliant": self.verdicts.get(a, "true"), "evidence": "e"} for a in ads]}
        return validator(obj), [{"input_tokens": 1, "output_tokens": 1}], json.dumps(obj)


def test_shared_question_rule_is_judged_jointly_in_one_call(ds):
    from agent.gates import JOINT_RULE_NOTE
    req = ds.requests["case_257"]
    rc = _RC(ds)
    rc.llm = _JointFakeLLM({"ad_63": "true", "ad_64": "false"})
    rule = "Shipped creative must use the Battle Royale first-session explainer."
    cands = [{"scope_id": "scope_1192", "ad_id": "ad_63", "requirement": rule, "source": "question"},
             {"scope_id": "scope_1192", "ad_id": "ad_64", "requirement": rule, "source": "question"}]
    out = judge_gates(rc, req, cands, _TC())
    assert len(rc.llm.payloads) == 1
    p = rc.llm.payloads[0]
    assert p["question_rule_note"] == JOINT_RULE_NOTE and [c["ad_id"] for c in p["candidates"]] == ["ad_63", "ad_64"]
    assert [(v["ad_id"], v["compliant"]) for v in out] == [("ad_63", "true"), ("ad_64", "false")]
    assert out[0]["usage"] and out[1]["usage"] == []  # one call, counted once
