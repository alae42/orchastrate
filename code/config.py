"""Paths, environment loading, model ids per role and the price table.

Model ids are never hardcoded: they come from the repository-root .env file
(see code/.env.example). `python code/main.py --check` lists what the keys can use.
"""
from __future__ import annotations

import os
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parent
REPO_ROOT = CODE_DIR.parent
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
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        load_dotenv(env_file, override=False)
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
}
PROVIDER_KEY_VAR = {"deepseek": "DEEPSEEK_API_KEY", "gemini": "GEMINI_API_KEY"}


def text_provider() -> str:
    return (env("LLM_TEXT_PROVIDER", "deepseek") or "deepseek").lower()


def vision_provider() -> str:
    return (env("LLM_VISION_PROVIDER", "gemini") or "gemini").lower()


def judge_provider() -> str:
    return (env("JUDGE_PROVIDER", text_provider()) or text_provider()).lower()


def model_for_provider(provider: str, kind: str = "text") -> str | None:
    if provider == "deepseek":
        return env("DEEPSEEK_MODEL")
    if provider == "gemini":
        if kind == "vision":
            return env("GEMINI_VISION_MODEL") or env("GEMINI_TEXT_MODEL")
        return env("GEMINI_TEXT_MODEL") or env("GEMINI_VISION_MODEL")
    return env(f"{provider.upper()}_MODEL")


def base_url_for_provider(provider: str) -> str | None:
    return env(f"{provider.upper()}_BASE_URL", PROVIDER_DEFAULT_BASE_URL.get(provider))


def role_provider(role: str) -> str:
    if role == "judge":
        return judge_provider()
    if role in ("vision", "describe_image", "describe_video"):
        return vision_provider()
    return text_provider()


def max_workers() -> int:
    try:
        return max(1, int(env("MAX_WORKERS", "6") or 6))
    except ValueError:
        return 6


# USD per 1M tokens, used only for the cost estimate. Checked against the official
# pricing pages on PRICES_CHECKED_ON; override with the *_PRICE_* variables in .env.
PRICES_CHECKED_ON = "not yet checked"
_DEFAULT_PRICES = {
    "deepseek": {"input": 0.0, "cached_input": 0.0, "output": 0.0},
    "gemini": {"input": 0.0, "cached_input": 0.0, "output": 0.0},
}


def prices_for_provider(provider: str) -> dict:
    base = dict(_DEFAULT_PRICES.get(provider, {"input": 0.0, "cached_input": 0.0, "output": 0.0}))
    prefix = provider.upper()
    for key, var in (("input", "INPUT"), ("cached_input", "CACHED_INPUT"), ("output", "OUTPUT")):
        raw = env(f"{prefix}_PRICE_{var}_PER_M")
        if raw is not None:
            try:
                base[key] = float(raw)
            except ValueError:
                pass
    return base
