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
    """Key and model variables a run needs: each requested role must have at least one configured
    (provider, model) entry with its API key set (optional fallbacks without keys do not block)."""
    role_names = []
    if "text" in roles:
        role_names.extend(["spec", "gate", "narrative"])
    if "judge" in roles:
        role_names.append("judge")
    missing = []
    for role in role_names:
        role_missing = []
        ready = False
        for provider, model in config.role_models(role):
            key_var = config.PROVIDER_KEY_VAR.get(provider, f"{provider.upper()}_API_KEY")
            if not config.has_key(key_var):
                role_missing.append(key_var)
                continue
            if not model:
                role_missing.append(f"{provider.upper()}_MODEL")
                continue
            ready = True
            break
        if not ready:
            missing.extend(role_missing[:1])
    return list(dict.fromkeys(missing))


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


class QuotaExhausted(LLMError):
    """A provider's daily quota or prepaid balance is used up: retrying today cannot succeed."""


class ProviderCallFailed(LLMError):
    """A call failed after its retries. The message holds the error type and HTTP status only, so it
    is safe to print (provider messages can echo request details)."""


def http_status(exc) -> int | None:
    """HTTP status of an SDK error. openai's `.code` is a string error code, so status_code comes first;
    google-genai keeps the status in `.code`."""
    for v in (getattr(exc, "status_code", None), getattr(exc, "code", None),
              getattr(getattr(exc, "response", None), "status_code", None)):
        if isinstance(v, int):
            return v
    return None


def classify_error(exc) -> str:
    """'exhausted' (daily quota or balance: stop, or move to the next listed model), 'fatal'
    (retrying cannot help) or 'retry' (per-minute limits, 5xx, timeouts, dropped connections).
    Shared by the text client and the vision client."""
    status = http_status(exc)
    text = str(exc).lower().replace(" ", "")
    if status == 402 or (status == 429 and ("perday" in text or "(tpd)" in text or "(rpd)" in text)):
        return "exhausted"
    if status in (400, 401, 403, 404, 413, 422):
        return "fatal"
    return "retry"


def safe_error(exc) -> str:
    """Error type and status only, never the message text."""
    status = http_status(exc)
    return f"{type(exc).__name__}{f' {status}' if status else ''}"


def _retry_after(exc) -> float | None:
    try:
        return float(exc.response.headers.get("retry-after"))
    except (AttributeError, TypeError, ValueError):
        return None


class LLMClient:
    def __init__(self, run_dir: Path | None = None, fresh: bool = False):
        self.run_dir = Path(run_dir) if run_dir else None
        self.fresh = fresh
        self._clients: dict[str, object] = {}
        self._lock = threading.Lock()
        self._models: dict[str, list[str]] = {}
        self._role_pos: dict[str, int] = {}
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
                                                 timeout=240.0, max_retries=0)
            return self._clients[provider]

    def model_for_role(self, role: str) -> tuple[str, str]:
        """The role's current (provider, model): the first entry of <ROLE>_MODEL not yet used up."""
        chain = config.role_models(role)
        with self._lock:
            pos = self._role_pos.get(role, 0)
        if pos >= len(chain):
            raise QuotaExhausted(f"every model listed for {role} is used up")
        provider, model = chain[pos]
        if not model:
            raise LLMError(f"No model configured for provider {provider}: set {provider.upper()}_MODEL in .env")
        with self._lock:
            used = self._models.setdefault(role, [])
            if f"{provider}:{model}" not in used:
                used.append(f"{provider}:{model}")
        return provider, model

    def _advance(self, role: str, provider: str, model: str) -> bool:
        """Move the role past a used-up (provider, model), once even if several threads hit it."""
        chain = config.role_models(role)
        with self._lock:
            pos = self._role_pos.get(role, 0)
            if pos < len(chain) and chain[pos] == (provider, model):
                pos += 1
                self._role_pos[role] = pos
                if pos < len(chain):
                    print(f"  {role}: {provider}:{model} used up; continuing with {chain[pos][0]}:{chain[pos][1]}", flush=True)
            return pos < len(chain)

    def models_used(self) -> dict:
        return {role: ",".join(used) for role, used in self._models.items()}

    # ---- logging ---------------------------------------------------------------------------
    def _log(self, record: dict) -> None:
        if not self.run_dir:
            return
        self.run_dir.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False)
        with self._lock:
            with open(self.run_dir / "llm_calls.jsonl", "a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    # ---- raw call with retries and cache ---------------------------------------------------
    def _create(self, provider: str, model: str, payload: dict) -> dict:
        from openai import APIError, RateLimitError
        client = self._client(provider)
        delay = 2.0
        last_exc = None
        for attempt in range(1, 41):
            try:
                return client.chat.completions.create(model=model, **payload).model_dump()
            except APIError as exc:
                kind = classify_error(exc)
                if kind == "exhausted":
                    raise QuotaExhausted(f"{provider}:{model} quota or balance used up") from None
                if kind == "fatal":
                    raise ProviderCallFailed(f"{provider} call failed: {safe_error(exc)}") from None
                last_exc = exc
                if not isinstance(exc, RateLimitError) and attempt >= 6:
                    break  # an outage: give up after 6 tries; a per-minute limit: keep waiting
                wait = _retry_after(exc) if isinstance(exc, RateLimitError) else None
                time.sleep(min(max(wait or delay, 1.0), 90.0))
                delay = min(delay * 2, 60)
        raise ProviderCallFailed(f"{provider} call failed after retries: {safe_error(last_exc)}")

    def complete(self, role: str, messages: list[dict], *, case_id: str | None = None, json_mode: bool = True,
                 tools: list[dict] | None = None, max_tokens: int = 4000, temperature: float = 0.0) -> tuple[dict, dict]:
        """One chat completion. Returns (message dict, usage record). When the role's model is used
        up (daily quota, balance), the next model listed in <ROLE>_MODEL takes over."""
        while True:
            provider, model = self.model_for_role(role)
            try:
                return self._complete_with(role, provider, model, messages, case_id=case_id, json_mode=json_mode,
                                           tools=tools, max_tokens=max_tokens, temperature=temperature)
            except QuotaExhausted:
                if not self._advance(role, provider, model):
                    raise

    def _complete_with(self, role: str, provider: str, model: str, messages: list[dict], *, case_id, json_mode,
                       tools, max_tokens, temperature) -> tuple[dict, dict]:
        payload: dict = {"messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if json_mode and not tools:
            payload["response_format"] = {"type": "json_object"}
        if tools:
            payload["tools"] = tools
        tpm = config.tokens_per_minute(provider)
        if tpm:  # keep prompt + max_tokens under the per-minute limit, or the request is refused
            prompt_est = sum(len(str(m.get("content") or "")) + 40 for m in messages) // 3 + 200  # conservative
            room = tpm - prompt_est
            if room < 512:  # no useful answer fits: fail clearly instead of sending a refused request
                raise LLMError(f"{provider}: prompt too large for its {tpm} tokens-per-minute limit")
            payload["max_tokens"] = min(max_tokens, room)
        if role in config.reasoning_off_roles() and provider in config.REASONING_OFF_BODY:
            payload["extra_body"] = config.REASONING_OFF_BODY[provider]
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
        created = data.get("created") if cache_hit else None
        if isinstance(created, (int, float)) and created > 0:
            ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(created))
        elif isinstance(created, str) and created:
            ts = created
        else:
            ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        choice = (data.get("choices") or [{}])[0]
        record = {"ts": ts, "case_id": case_id, "role": role,
                  "provider": provider, "model": model, "input_tokens": in_tok, "output_tokens": out_tok,
                  "thinking_tokens": thinking, "finish_reason": choice.get("finish_reason"),
                  "cached_tokens": cached, "latency_ms": latency, "cache_hit": cache_hit,
                  "est_cost_usd": 0.0 if cache_hit else config.estimate_cost(provider, model, ts, in_tok, cached, out_tok)}
        self._log(record)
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
        repairs_left = repairs
        while True:
            msg, rec = self.complete(role, msgs, case_id=case_id, json_mode=True, max_tokens=max_tokens)
            usages.append(rec)
            raw = msg.get("content") or ""
            try:
                obj = parse_json_text(raw)
                return (validator(obj) if validator else obj), usages, raw
            except Exception as exc:
                last_err = f"{type(exc).__name__}: {str(exc)[:1500]}"
                if msg.get("_finish_reason") == "length" and max_tokens < 64000:
                    # Cut off, usually because reasoning used the whole budget: the same request
                    # with twice the room (not a repair round: the JSON was never finished).
                    max_tokens = min(max_tokens * 2, 64000)
                    continue
                if repairs_left <= 0:
                    break
                repairs_left -= 1  # invalid JSON or schema: ask once for a corrected object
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
                    if msg.get("_finish_reason") == "length" and max_tokens < 64000:
                        max_tokens = min(max_tokens * 2, 64000)
                        continue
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
        # final answer without tools, JSON mode (avoid two consecutive user messages)
        if not msgs or msgs[-1].get("role") != "user":
            msgs = msgs + [{"role": "user", "content": "Now return the final JSON object only."}]
        obj, more, raw = self.chat_json(role, msgs, validator=validator, case_id=case_id, max_tokens=max_tokens)
        return obj, usages + more, raw, tool_log
