"""Shared error classification and the vision client's model fallback, without any API call."""
import types as pytypes

import pytest

from llm import client, vision


class FakeGenaiError(Exception):
    """google-genai style: the HTTP status is in `.code` (an int)."""

    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


class FakeOpenAIError(Exception):
    """openai style: `.code` is a string error code, the HTTP status is in `.status_code`."""

    def __init__(self, status, text):
        super().__init__(text)
        self.status_code = status
        self.code = "rate_limit_exceeded"


class FakeModels:
    def __init__(self, failing):
        self.failing = dict(failing)  # model -> error to raise
        self.calls = []

    def generate_content(self, model, contents, config):
        self.calls.append(model)
        if model in self.failing:
            raise self.failing[model]
        usage = pytypes.SimpleNamespace(prompt_token_count=10, candidates_token_count=5, thoughts_token_count=7)
        return pytypes.SimpleNamespace(text='{"summary": "ok"}', usage_metadata=usage)


def make_client(models, failing):
    vc = object.__new__(vision.VisionClient)
    vc.client = pytypes.SimpleNamespace(models=FakeModels(failing))
    vc.models = list(models)
    vc.pos = 0
    vc.min_interval_s = 0.0
    vc._last = 0.0
    return vc


DAILY = FakeGenaiError(429, "Quota exceeded: GenerateRequestsPerDayPerProjectPerModel-FreeTier")


def test_moves_to_next_model_when_daily_quota_is_used_up():
    vc = make_client(["model-a", "model-b"], {"model-a": DAILY})
    desc, usage = vc._generate(["prompt"])
    assert desc == {"summary": "ok"}
    assert vc.model == "model-b"
    assert vc.client.models.calls == ["model-a", "model-b"]
    assert usage["output_tokens"] == 12 and usage["thinking_tokens"] == 7  # thinking bills as output


def test_stops_when_every_model_is_used_up():
    vc = make_client(["model-a", "model-b"], {"model-a": DAILY, "model-b": DAILY})
    with pytest.raises(client.QuotaExhausted):
        vc._generate(["prompt"])
    assert vc.client.models.calls == ["model-a", "model-b"]


def test_skips_a_model_that_is_overloaded_on_every_retry(monkeypatch):
    monkeypatch.setattr(vision.time, "sleep", lambda s: None)
    vc = make_client(["busy", "model-b"], {"busy": FakeGenaiError(503, "high demand")})
    desc, _ = vc._generate(["prompt"], attempts=2)
    assert desc == {"summary": "ok"}
    assert vc.client.models.calls == ["busy", "busy", "model-b"]


def test_error_classes_read_the_http_status_of_both_sdks():
    assert client.classify_error(DAILY) == "exhausted"
    assert client.classify_error(FakeGenaiError(429, "GenerateRequestsPerMinutePerProjectPerModel")) == "retry"
    assert client.classify_error(FakeGenaiError(503, "high demand")) == "retry"
    assert client.classify_error(FakeGenaiError(400, "invalid argument")) == "fatal"
    # openai: .code is a string, so the status must come from status_code
    assert client.classify_error(FakeOpenAIError(429, "Limit 200000, Used 199000: tokens per day (TPD)")) == "exhausted"
    assert client.classify_error(FakeOpenAIError(429, "tokens per minute (TPM)")) == "retry"
    assert client.classify_error(FakeOpenAIError(402, "Insufficient Balance")) == "exhausted"
    assert client.safe_error(FakeOpenAIError(401, "bad key sk-123")) == "FakeOpenAIError 401"


def test_text_role_falls_back_to_the_next_listed_model(monkeypatch, tmp_path):
    import config
    monkeypatch.setattr(config, "role_models", lambda role: [("groq", "free-model"), ("deepseek", "paid-model")])
    monkeypatch.setattr(config, "LLM_CACHE_DIR", tmp_path)
    llm = client.LLMClient(run_dir=None, fresh=True)
    calls = []

    def fake_create(provider, model, payload):
        calls.append(model)
        if model == "free-model":
            raise client.QuotaExhausted("daily cap")
        return {"choices": [{"message": {"content": '{"ok": true}'}, "finish_reason": "stop"}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8}}

    monkeypatch.setattr(llm, "_create", fake_create)
    obj, usage, _raw = llm.chat_json("spec", [{"role": "user", "content": "x"}])
    assert obj == {"ok": True} and calls == ["free-model", "paid-model"]
    llm.chat_json("spec", [{"role": "user", "content": "y"}])
    assert calls[-1] == "paid-model"  # sticky: the used-up model is not tried again
    assert llm.models_used() == {"spec": "groq:free-model,deepseek:paid-model"}


def test_cut_off_answer_is_retried_with_more_room(monkeypatch, tmp_path):
    import config
    monkeypatch.setattr(config, "role_models", lambda role: [("deepseek", "m")])
    monkeypatch.setattr(config, "LLM_CACHE_DIR", tmp_path)
    llm = client.LLMClient(run_dir=None, fresh=True)
    seen = []

    def fake_create(provider, model, payload):
        seen.append(payload["max_tokens"])
        if len(seen) == 1:  # reasoning used the whole budget: empty answer, cut off
            return {"choices": [{"message": {"content": ""}, "finish_reason": "length"}], "usage": {}}
        return {"choices": [{"message": {"content": '{"ok": true}'}, "finish_reason": "stop"}], "usage": {}}

    monkeypatch.setattr(llm, "_create", fake_create)
    obj, usages, _raw = llm.chat_json("spec", [{"role": "user", "content": "x"}], max_tokens=1000, repairs=0)
    assert obj == {"ok": True} and seen == [1000, 2000] and len(usages) == 2
