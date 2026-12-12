"""Vision client: model fallback when a free-tier daily quota runs out, without any API call."""
import types as pytypes

import pytest

from llm import vision


class FakeAPIError(Exception):
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


class FakeModels:
    def __init__(self, exhausted):
        self.exhausted = set(exhausted)
        self.calls = []

    def generate_content(self, model, contents, config):
        self.calls.append(model)
        if model in self.exhausted:
            raise FakeAPIError(429, "Quota exceeded: GenerateRequestsPerDayPerProjectPerModel-FreeTier")
        usage = pytypes.SimpleNamespace(prompt_token_count=10, candidates_token_count=5, thoughts_token_count=7)
        return pytypes.SimpleNamespace(text='{"summary": "ok"}', usage_metadata=usage)


def make_client(models, exhausted):
    vc = object.__new__(vision.VisionClient)
    vc.client = pytypes.SimpleNamespace(models=FakeModels(exhausted))
    vc.models = list(models)
    vc.model = vc.models[0]
    vc.exhausted = []
    vc.min_interval_s = 0.0
    vc._last = 0.0
    return vc


def test_moves_to_next_model_when_daily_quota_is_used_up():
    vc = make_client(["model-a", "model-b"], exhausted={"model-a"})
    desc, usage = vc._generate(["prompt"])
    assert desc == {"summary": "ok"}
    assert vc.model == "model-b"
    assert vc.client.models.calls == ["model-a", "model-b"]
    assert usage["output_tokens"] == 12 and usage["thinking_tokens"] == 7  # thinking bills as output


def test_stops_when_every_model_is_used_up():
    vc = make_client(["model-a", "model-b"], exhausted={"model-a", "model-b"})
    with pytest.raises(vision.QuotaExhausted):
        vc._generate(["prompt"])
    assert vc.client.models.calls == ["model-a", "model-b"]


def test_error_kinds():
    assert vision._error_kind(FakeAPIError(429, "GenerateRequestsPerDayPerProjectPerModel")) == "daily_quota"
    assert vision._error_kind(FakeAPIError(429, "GenerateRequestsPerMinutePerProjectPerModel")) == "retry"
    assert vision._error_kind(FakeAPIError(503, "high demand")) == "retry"
    assert vision._error_kind(FakeAPIError(400, "invalid argument")) == "fatal"
