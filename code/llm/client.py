"""One LLM interface for every text role: JSON output, validation, repair, retries, caching, usage log.

Text calls use the openai SDK against each provider's OpenAI-compatible endpoint (DeepSeek by
default). Every call is appended to runs/<run_id>/llm_calls.jsonl with token counts and an
estimated cost. API keys are read from the environment and never logged.
"""
from __future__ import annotations

import hashlib
import json
import re
import threading
import time
from pathlib import Path
from typing import Callable

import config

_JSON_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def missing_keys(roles: tuple[str, ...] = ("text",)) -> list[str]:
    missing = []
    role_names = ["spec", "gate", "narrative"] + (["judge"] if "judge" in roles else [])
    for role in role_names:
        p = config.role_provider(role)
        var = config.PROVIDER_KEY_VAR.get(p, f"{p.upper()}_API_KEY")
        if not config.has_key(var) and var not in missing:
            missing.append(var)
        if config.role_model_override(role) is None and config.model_for_provider(p) is None:
            if f"{p.upper()}_MODEL" not in missing:
                missing.append(f"{p.upper()}_MODEL")
    return missing


def parse_json_text(text: str):
    """Parse a JSON object from model text (tolerates code fences and leading prose)."""
    if text is None:
        raise ValueError("empty response")
    t = text.strip()
    if t.startswith("```"):
        t = _JSON_FENCE.sub("", t).strip()
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        start, end = t.find("{"), t.rfind("}")
        if start != -1 and end > start:
            return json.loads(t[start:end + 1])
        raise


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self, run_dir: Path | None = None, fresh: bool = False):
        self.run_dir = Path(run_dir) if run_dir else None
        self.fresh = fresh
        self._clients: dict[str, object] = {}
        self._lock = threading.Lock()
        self._models: dict[str, str] = {}
        config.LLM_CACHE_DIR.mkdir(parents=True, exist_ok=True)

    # ---- provider plumbing --------------------------------------------------------------
    def _client(self, provider: str):
        with self._lock:
            if provider not in self._clients:
                from openai import OpenAI
                key_var = config.PROVIDER_KEY_VAR.get(provider, f"{provider.upper()}_API_KEY")
                key = config.env(key_var)
                if not key:
                    raise LLMError(f"{key_var} is not set")
                self._clients[provider] = OpenAI(api_key=key, base_url=config.base_url_for_provider(provider),
                                                 timeout=120.0, max_retries=0)
            return self._clients[provider]

    def model_for_role(self, role: str) -> tuple[str, str]:
        provider = config.role_provider(role)
        model = (config.role_model_override(role)
                 or config.model_for_provider(provider, "vision" if role.startswith("describe") else "text"))
        if not model:
            raise LLMError(f"No model configured for provider {provider}: set {provider.upper()}_MODEL in .env")
        self._models[role] = f"{provider}:{model}"
        return provider, model

    def models_used(self) -> dict:
        return dict(self._models)

    # ---- logging ---------------------------------------------------------------------------
    def _log(self, record: dict) -> None:
        if not self.run_dir:
            return
        self.run_dir.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False)
        with self._lock:
            with open(self.run_dir / "llm_calls.jsonl", "a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    @staticmethod
    def estimate_cost(provider: str, in_tok: int, cached_tok: int, out_tok: int,
                      model: str | None = None, ts: str | None = None) -> float:
        p = config.prices_for(provider, model, ts)
        fresh_in = max(0, in_tok - cached_tok)
        return round((fresh_in * p["input"] + cached_tok * p.get("cached_input", p["input"]) + out_tok * p["output"]) / 1e6, 8)

    # ---- raw call with retries and cache ---------------------------------------------------
    def _create(self, provider: str, model: str, payload: dict) -> dict:
        from openai import APIConnectionError, APITimeoutError, InternalServerError, RateLimitError
        client = self._client(provider)
        delay = 2.0
        last_exc = None
        attempt = 0
        while attempt < 40:
            attempt += 1
            try:
                resp = client.chat.completions.create(model=model, **payload)
                return resp.model_dump()
            except RateLimitError as exc:
                last_exc = exc
                text = str(exc).lower().replace(" ", "")
                if "perday" in text or "(tpd)" in text or "(rpd)" in text:
                    raise LLMError(f"{provider} daily quota used up") from None
                # per-minute limit: wait as the provider asks, and keep trying (free tiers are slow)
                wait = None
                try:
                    wait = float(exc.response.headers.get("retry-after"))
                except (AttributeError, TypeError, ValueError):
                    pass
                time.sleep(min(max(wait or delay, 1.0), 90.0))
                delay = min(delay * 2, 60)
            except (APIConnectionError, APITimeoutError, InternalServerError) as exc:
                last_exc = exc
                if attempt >= 6:
                    break
                time.sleep(delay)
                delay = min(delay * 2, 60)
        raise LLMError(f"{provider} call failed after retries: {type(last_exc).__name__}")

    def complete(self, role: str, messages: list[dict], *, case_id: str | None = None, json_mode: bool = True,
                 tools: list[dict] | None = None, max_tokens: int = 4000, temperature: float = 0.0) -> tuple[dict, dict]:
        """One chat completion. Returns (message dict, usage record)."""
        provider, model = self.model_for_role(role)
        payload: dict = {"messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if json_mode and not tools:
            payload["response_format"] = {"type": "json_object"}
        if tools:
            payload["tools"] = tools
        tpm = config.tokens_per_minute(provider)
        if tpm:  # keep prompt + max_tokens under the per-minute limit, or the request is refused
            prompt_est = len(json.dumps(messages, ensure_ascii=False)) // 3 + 200
            payload["max_tokens"] = max(1000, min(max_tokens, tpm - prompt_est))
        if provider == "deepseek" and role in config.reasoning_off_roles():
            # DeepSeek's switch for its reasoning models: answer directly, no reasoning tokens.
            payload["extra_body"] = {"thinking": {"type": "disabled"}}
        key_src = json.dumps({"p": provider, "m": model, "v": config.PROMPT_VERSION, **payload},
                             sort_keys=True, ensure_ascii=False, default=str)
        key = hashlib.sha256(key_src.encode("utf-8")).hexdigest()
        cache_file = config.LLM_CACHE_DIR / f"{key}.json"
        t0 = time.perf_counter()
        cache_hit = False
        if not self.fresh and cache_file.exists():
            data = json.loads(cache_file.read_text(encoding="utf-8"))
            cache_hit = True
        else:
            data = self._create(provider, model, payload)
            cache_file.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        latency = round((time.perf_counter() - t0) * 1000)
        usage = data.get("usage") or {}
        in_tok = int(usage.get("prompt_tokens") or 0)
        visible_out = int(usage.get("completion_tokens") or 0)
        # Gemini's OpenAI-compatible endpoint leaves thinking out of completion_tokens but counts it
        # in total_tokens; thinking bills as output, so take whichever count is larger.
        out_tok = max(visible_out, int(usage.get("total_tokens") or 0) - in_tok)
        # DeepSeek counts reasoning inside completion_tokens and reports it separately.
        reasoning = int((usage.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0)
        thinking = max(out_tok - visible_out, reasoning)
        cached = int(usage.get("prompt_cache_hit_tokens") or (usage.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)
        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        record = {"ts": ts, "case_id": case_id, "role": role,
                  "provider": provider, "model": model, "input_tokens": in_tok, "output_tokens": out_tok,
                  "thinking_tokens": thinking, "finish_reason": (data.get("choices") or [{}])[0].get("finish_reason"),
                  "cached_tokens": cached, "latency_ms": latency, "cache_hit": cache_hit,
                  "est_cost_usd": 0.0 if cache_hit else self.estimate_cost(provider, in_tok, cached, out_tok, model, ts)}
        self._log(record)
        choice = (data.get("choices") or [{}])[0]
        msg = choice.get("message") or {}
        msg["_finish_reason"] = choice.get("finish_reason")
        return msg, record

    # ---- JSON with schema validation and one repair round ---------------------------------
    def chat_json(self, role: str, messages: list[dict], *, validator: Callable | None = None,
                  case_id: str | None = None, max_tokens: int = 4000, repairs: int = 1) -> tuple[object, list[dict], str]:
        """Returns (validated object, usage records, raw text). validator(obj) -> obj or raises."""
        usages: list[dict] = []
        msgs = list(messages)
        last_err = None
        raw = ""
        for attempt in range(repairs + 1):
            msg, rec = self.complete(role, msgs, case_id=case_id, json_mode=True, max_tokens=max_tokens)
            usages.append(rec)
            raw = msg.get("content") or ""
            try:
                obj = parse_json_text(raw)
                return (validator(obj) if validator else obj), usages, raw
            except Exception as exc:  # invalid JSON or schema: ask once for a corrected object
                last_err = f"{type(exc).__name__}: {str(exc)[:1500]}"
                msgs = msgs + [{"role": "assistant", "content": raw[:6000]},
                               {"role": "user", "content": "That JSON did not validate: " + last_err +
                                "\nReturn the corrected JSON object only."}]
        raise LLMError(f"invalid JSON after repair: {last_err}")

    # ---- tool loop -----------------------------------------------------------------------
    def chat_tools_json(self, role: str, messages: list[dict], tools: list[dict], run_tool: Callable[[str, dict], object],
                        *, validator: Callable | None = None, case_id: str | None = None, max_rounds: int = 4,
                        max_tokens: int = 4000) -> tuple[object, list[dict], str, list[dict]]:
        """Let the model call tools for up to max_rounds, then return its validated JSON answer."""
        usages: list[dict] = []
        tool_log: list[dict] = []
        msgs = list(messages)
        for _round in range(max_rounds):
            msg, rec = self.complete(role, msgs, case_id=case_id, json_mode=False, tools=tools, max_tokens=max_tokens)
            usages.append(rec)
            calls = msg.get("tool_calls") or []
            if not calls:
                content = msg.get("content") or ""
                try:
                    obj = parse_json_text(content)
                    return (validator(obj) if validator else obj), usages, content, tool_log
                except Exception as exc:
                    msgs = msgs + [{"role": "assistant", "content": content[:6000]},
                                   {"role": "user", "content": f"That was not valid JSON for the schema ({str(exc)[:800]}). "
                                                               "Return the JSON object only."}]
                    break
            assistant = {"role": "assistant", "content": msg.get("content") or "",
                         "tool_calls": [{"id": c["id"], "type": "function",
                                         "function": {"name": c["function"]["name"], "arguments": c["function"]["arguments"]}}
                                        for c in calls]}
            if msg.get("reasoning_content"):
                assistant["reasoning_content"] = msg["reasoning_content"]
            msgs.append(assistant)
            for c in calls:
                name = c["function"]["name"]
                try:
                    args = json.loads(c["function"]["arguments"] or "{}")
                except json.JSONDecodeError:
                    args = {}
                result = run_tool(name, args)
                tool_log.append({"name": name, "args": args})
                msgs.append({"role": "tool", "tool_call_id": c["id"],
                             "content": json.dumps(result, ensure_ascii=False, default=str)[:12000]})
        # final answer without tools, JSON mode
        msgs = msgs + [{"role": "user", "content": "Now return the final JSON object only."}]
        obj, more, raw = self.chat_json(role, msgs, validator=validator, case_id=case_id, max_tokens=max_tokens)
        return obj, usages + more, raw, tool_log
