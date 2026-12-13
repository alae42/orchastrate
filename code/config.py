"""Paths, environment loading, model ids per role and the price table.

Model ids are never hardcoded: they come from the repository-root .env file
(see code/.env.example). `python code/main.py --check` lists what the keys can use.
"""
from __future__ import annotations

import os
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent


def _detect_repo_root(code_dir: Path) -> Path:
    """Repository checkout: code/ sits next to dataset/. Flat code.zip extract: the code files and
    dataset/ share one folder, so dataset/ is inside the code folder itself."""
    return code_dir if (code_dir / "dataset").is_dir() else code_dir.parent


REPO_ROOT = _detect_repo_root(CODE_DIR)
DATASET_DIR = Path(os.environ.get("DATASET_DIR", REPO_ROOT / "dataset"))
TRACES_DIR = CODE_DIR / "traces"
RUNS_DIR = CODE_DIR / "runs"
CACHE_DIR = CODE_DIR / "cache"
LLM_CACHE_DIR = CACHE_DIR / "llm"
CREATIVE_CACHE_FILE = CACHE_DIR / "creatives.json"
PROMPTS_DIR = CODE_DIR / "llm" / "prompts"
OUTPUT_CSV = REPO_ROOT / "output.csv"
EVALUATION_DIR = CODE_DIR / "evaluation"

PROMPT_VERSION = "v1"

OUTPUT_HEADER = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]

_ENV_LOADED = False


def env_candidates() -> list[Path]:
    """Where .env is looked for, in order: the repository root, then the code folder."""
    out = [REPO_ROOT / ".env"]
    if CODE_DIR / ".env" not in out:
        out.append(CODE_DIR / ".env")
    return out


def load_env() -> None:
    """Load the repository-root .env once. Existing environment variables win."""
    global _ENV_LOADED
    if _ENV_LOADED:
        return
    try:
        from dotenv import load_dotenv
    except ImportError:  # python-dotenv missing: rely on the process environment
        _ENV_LOADED = True
        return
    for env_file in env_candidates():
        if env_file.exists():
            load_dotenv(env_file, override=False)
            break
    _ENV_LOADED = True


def env(name: str, default: str | None = None) -> str | None:
    load_env()
    value = os.environ.get(name)
    if value is None or value.strip() == "":
        return default
    return value.strip()


def has_key(name: str) -> bool:
    """True when the variable is set and non-empty. Never returns or prints the value."""
    return env(name) is not None


PROVIDER_DEFAULT_BASE_URL = {
    "deepseek": "https://api.deepseek.com",
    "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
    "groq": "https://api.groq.com/openai/v1",
}
PROVIDER_KEY_VAR = {"deepseek": "DEEPSEEK_API_KEY", "gemini": "GEMINI_API_KEY", "groq": "GROQ_API_KEY"}


def text_provider() -> str:
    return (env("LLM_TEXT_PROVIDER", "deepseek") or "deepseek").lower()


def vision_provider() -> str:
    return (env("LLM_VISION_PROVIDER", "gemini") or "gemini").lower()


def model_list(value: str | None) -> list[str]:
    return [m.strip() for m in (value or "").split(",") if m.strip()]


def vision_models() -> list[str]:
    """GEMINI_VISION_MODEL may list several models, tried in order. On the free tier each model
    has its own small daily request quota, so the one-time pass moves on when one runs out."""
    return model_list(env("GEMINI_VISION_MODEL") or env("GEMINI_TEXT_MODEL"))


def model_for_provider(provider: str, kind: str = "text") -> str | None:
    if provider == "deepseek":
        return env("DEEPSEEK_MODEL")
    if provider == "gemini":
        vision = vision_models()
        if kind == "vision":
            return vision[0] if vision else None
        return env("GEMINI_TEXT_MODEL") or (vision[0] if vision else None)
    return env(f"{provider.upper()}_MODEL")


def reasoning_off_roles() -> set[str]:
    """Roles (spec, gate, narrative, judge) that call the text model with reasoning switched off.
    Reasoning tokens are most of the output cost; keep it where careful reading pays off."""
    return set(model_list((env("REASONING_OFF_ROLES") or "").lower()))


# How each provider switches reasoning off for the roles in REASONING_OFF_ROLES; a provider not
# listed here keeps its default.
REASONING_OFF_BODY = {"deepseek": {"thinking": {"type": "disabled"}}}


def role_models(role: str) -> list[tuple[str, str | None]]:
    """(provider, model) entries for a role, tried in order when one is used up (daily quota or
    balance). <ROLE>_MODEL (SPEC_MODEL, GATE_MODEL, NARRATIVE_MODEL, JUDGE_MODEL) lists entries as
    "provider:model" or as a bare model id of the role's provider; without it the role uses its
    provider's model."""
    provider = role_provider(role)
    entries = []
    for item in model_list(env(f"{role.upper()}_MODEL")):
        prefix, sep, rest = item.partition(":")
        entries.append((prefix.lower(), rest) if sep and prefix.lower() in PROVIDER_KEY_VAR else (provider, item))
    kind = "vision" if role.startswith("describe") else "text"
    return entries or [(provider, model_for_provider(provider, kind))]


def tokens_per_minute(provider: str) -> int | None:
    """<PROVIDER>_TPM: the provider's tokens-per-minute limit. Groq's free tier counts prompt plus
    max_tokens against it and rejects larger requests, so the client caps max_tokens to fit."""
    try:
        return int(env(f"{provider.upper()}_TPM") or 0) or None
    except ValueError:
        return None


def base_url_for_provider(provider: str) -> str | None:
    return env(f"{provider.upper()}_BASE_URL", PROVIDER_DEFAULT_BASE_URL.get(provider))


def role_provider(role: str) -> str:
    """<ROLE>_PROVIDER in .env (SPEC_PROVIDER, JUDGE_PROVIDER, ...) sends one role to another provider."""
    override = env(f"{role.upper()}_PROVIDER")
    if override:
        return override.lower()
    if role in ("vision", "describe_image", "describe_video", "rule_check"):
        return vision_provider()
    return text_provider()


def max_workers() -> int:
    try:
        return max(1, int(env("MAX_WORKERS", "6") or 6))
    except ValueError:
        return 6


# USD per 1M tokens, used only for the cost estimate. The dated table lives in
# llm/prices.json (data, with its sources); .env still chooses the models.
PRICES_FILE = CODE_DIR / "llm" / "prices.json"
_ZERO_PRICES = {"input": 0.0, "cached_input": 0.0, "output": 0.0}


def _load_price_table() -> dict:
    import json
    try:
        return json.loads(PRICES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


PRICE_TABLE = _load_price_table()
PRICES_CHECKED_ON = PRICE_TABLE.get("checked_on", "not checked")


def _is_peak(rules: dict, ts: str) -> bool:
    """True when the UTC timestamp falls in one of the provider's weekday peak windows."""
    from datetime import datetime
    try:
        t = datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return True
    if t.weekday() not in rules.get("peak_weekdays", []):
        return False
    hm = t.strftime("%H:%M")
    return any(start <= hm < end for start, end in rules.get("peak_utc", []))


def prices_for(provider: str, model: str | None = None, ts: str | None = None) -> dict:
    """Prices for one call: the model's row, else the provider default, then .env overrides,
    then the off-peak discount when the provider has one and `ts` is outside its peak windows."""
    rules = (PRICE_TABLE.get("providers") or {}).get(provider, {})
    base = dict((PRICE_TABLE.get("models") or {}).get(model or "") or rules.get("default") or _ZERO_PRICES)
    prefix = provider.upper()
    for key, var in (("input", "INPUT"), ("cached_input", "CACHED_INPUT"), ("output", "OUTPUT")):
        raw = env(f"{prefix}_PRICE_{var}_PER_M")
        if raw is not None:
            try:
                base[key] = float(raw)
            except ValueError:
                pass
    factor = rules.get("offpeak_factor")
    if factor and ts and not _is_peak(rules, ts):
        base = {k: round(v * factor, 6) for k, v in base.items()}
    return base


def estimate_cost(provider: str, model: str | None, ts: str | None, in_tok: int, cached_tok: int, out_tok: int) -> float:
    """USD for one call at the rate in force at its timestamp; cached input at the cached rate."""
    p = prices_for(provider, model, ts)
    fresh_in = max(0, in_tok - cached_tok)
    return round((fresh_in * p["input"] + cached_tok * p.get("cached_input", p["input"]) + out_tok * p["output"]) / 1e6, 8)


def offpeak_rules() -> dict:
    """{provider: (factor, [[start, end], ...])} for providers that discount outside peak windows."""
    return {prov: (r["offpeak_factor"], r.get("peak_utc", []))
            for prov, r in (PRICE_TABLE.get("providers") or {}).items() if r.get("offpeak_factor")}
