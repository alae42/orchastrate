"""`python code/main.py --check`: list models per configured provider and make one tiny JSON call.

Prints model ids and token counts only; API keys are never printed.
"""
from __future__ import annotations

import json
import re

import config


def _safe_error(exc: Exception) -> str:
    """Error type and status only: provider messages can echo part of the API key."""
    code = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    text = str(exc)
    hint = ""
    if re.search(r"api[_ ]?key|authenticat|unauthori|permission", text, re.I):
        hint = " (the API key was rejected: check the value in .env)"
    return f"{type(exc).__name__}{f' {code}' if code else ''}{hint}"


def _list_openai_compatible(provider: str) -> list[str]:
    from openai import OpenAI
    key = config.env(config.PROVIDER_KEY_VAR[provider])
    client = OpenAI(api_key=key, base_url=config.base_url_for_provider(provider), timeout=30.0)
    return sorted(m.id for m in client.models.list())


def _list_gemini() -> list[str]:
    from google import genai
    client = genai.Client(api_key=config.env("GEMINI_API_KEY"))
    out = []
    for m in client.models.list():
        actions = getattr(m, "supported_actions", None) or []
        if not actions or "generateContent" in actions:
            out.append(m.name.replace("models/", ""))
    return sorted(out)


def _tiny_call(provider: str, model: str) -> str:
    from openai import OpenAI
    key = config.env(config.PROVIDER_KEY_VAR[provider])
    client = OpenAI(api_key=key, base_url=config.base_url_for_provider(provider), timeout=60.0)
    resp = client.chat.completions.create(
        model=model, temperature=0, max_tokens=50,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": 'Reply with the JSON object {"ok": true} and nothing else.'}])
    content = resp.choices[0].message.content
    ok = json.loads(content).get("ok") is True
    u = resp.usage
    return f"ok={ok} tokens in={u.prompt_tokens} out={u.completion_tokens}"


def run_check() -> int:
    status = 0
    for provider in ("deepseek", "gemini"):
        key_var = config.PROVIDER_KEY_VAR[provider]
        if not config.has_key(key_var):
            print(f"[{provider}] {key_var} not set: skipped")
            continue
        try:
            models = _list_gemini() if provider == "gemini" else _list_openai_compatible(provider)
            print(f"[{provider}] {len(models)} models available:")
            for m in models:
                print(f"    {m}")
        except Exception as exc:
            print(f"[{provider}] listing models failed: {_safe_error(exc)}")
            status = 1
            continue
        kind = "vision" if provider == "gemini" else "text"
        model = config.model_for_provider(provider, kind)
        var = "GEMINI_VISION_MODEL" if provider == "gemini" else f"{provider.upper()}_MODEL"
        if not model:
            print(f"[{provider}] {var} is not set in .env: pick one of the models above.")
            status = 1
            continue
        if model not in models:
            print(f"[{provider}] warning: {var}={model} is not in the listed models")
        try:
            print(f"[{provider}] tiny JSON call with {model}: {_tiny_call(provider, model)}")
        except Exception as exc:
            print(f"[{provider}] tiny JSON call with {model} failed: {_safe_error(exc)}")
            status = 1
    return status
