"""`python code/main.py --check`: list each provider's models, then make one tiny JSON call per model
the run would use (every text role's model list, and the first media model).

Prints model ids and token counts only; API keys are never printed.
"""
from __future__ import annotations

import re

import config
from llm.client import parse_json_text, safe_error

_PING = 'Reply with the JSON object {"ok": true} and nothing else.'
_TEXT_ROLES = ("spec", "gate", "narrative", "judge")


def _safe_error(exc: Exception) -> str:
    """Error type and status only (provider messages can echo part of the API key), plus a hint."""
    hint = ""
    if re.search(r"api[_ ]?key|authenticat|unauthori|permission", str(exc), re.I):
        hint = " (the API key was rejected: check the value in .env)"
    return safe_error(exc) + hint


def _list_models(provider: str) -> list[str]:
    if provider == "gemini":
        from google import genai
        client = genai.Client(api_key=config.env("GEMINI_API_KEY"))
        return sorted(m.name.replace("models/", "") for m in client.models.list()
                      if not getattr(m, "supported_actions", None) or "generateContent" in m.supported_actions)
    from openai import OpenAI
    client = OpenAI(api_key=config.env(config.PROVIDER_KEY_VAR[provider]),
                    base_url=config.base_url_for_provider(provider), timeout=30.0)
    return sorted(m.id for m in client.models.list())


def _tiny_call(provider: str, model: str) -> str:
    if provider == "gemini":  # the media path: the same client and request as the media passes
        from llm.vision import VisionClient
        vc = VisionClient(min_interval_s=0, timeout_s=90)
        out, usage = vc._generate([_PING], attempts=1)
        return (f"ok={out.get('ok') is True} tokens in={usage['input_tokens']} out={usage['output_tokens']}"
                + (f" (answered by {vc.model})" if vc.model != model else ""))
    from openai import OpenAI
    client = OpenAI(api_key=config.env(config.PROVIDER_KEY_VAR[provider]),
                    base_url=config.base_url_for_provider(provider), timeout=60.0)
    resp = client.chat.completions.create(model=model, temperature=0, max_tokens=400,  # room for reasoning
                                          response_format={"type": "json_object"},
                                          messages=[{"role": "user", "content": _PING}])
    u = resp.usage
    return f"ok={parse_json_text(resp.choices[0].message.content).get('ok') is True} tokens in={u.prompt_tokens} out={u.completion_tokens}"


def run_check() -> int:
    status = 0
    wanted: dict[tuple[str, str | None], list[str]] = {}
    for role in _TEXT_ROLES:
        for entry in config.role_models(role):
            wanted.setdefault(entry, []).append(role)
    vision = config.vision_models()
    if vision:
        wanted.setdefault(("gemini", vision[0]), []).append("media")
    listed: dict[str, list[str] | None] = {}
    for (provider, model), roles in wanted.items():
        tag = f"[{provider}] {model or '(no model)'} for {', '.join(roles)}"
        key_var = config.PROVIDER_KEY_VAR.get(provider, f"{provider.upper()}_API_KEY")
        if not config.has_key(key_var):
            print(f"{tag}: {key_var} not set")
            status = 1
            continue
        if provider not in listed:
            try:
                listed[provider] = _list_models(provider)
                print(f"[{provider}] {len(listed[provider])} models available: {', '.join(listed[provider])}")
            except Exception as exc:
                listed[provider] = None
                print(f"[{provider}] listing models failed: {_safe_error(exc)}")
        if not model:
            print(f"{tag}: no model set in .env: pick one of the models above")
            status = 1
            continue
        if listed[provider] is not None and model not in listed[provider]:
            print(f"{tag}: warning: not in the listed models")
        try:
            print(f"{tag}: tiny JSON call {_tiny_call(provider, model)}")
        except Exception as exc:
            print(f"{tag}: tiny JSON call failed: {_safe_error(exc)}")
            status = 1
    if len(vision) > 1:
        print(f"[gemini] fallback media models (not called): {', '.join(vision[1:])}")
    return status
