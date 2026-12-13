"""Token usage and cost report for the run that produced output.csv (evaluation/usage_report.md)."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import config


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def _generation_cost(rec: dict) -> float:
    """Cost to generate this response (for cache hits, the original call's cost at its timestamp)."""
    if not rec.get("cache_hit") and "est_cost_usd" in rec:
        return float(rec["est_cost_usd"] or 0)
    return config.estimate_cost(rec.get("provider", ""), rec.get("model"), rec.get("ts"), int(rec.get("input_tokens", 0) or 0),
                                int(rec.get("cached_tokens", 0) or 0), int(rec.get("output_tokens", 0) or 0))


def _live_cost(rec: dict) -> float:
    return 0.0 if rec.get("cache_hit") else _generation_cost(rec)


def _table(records: list[dict], group_keys=("provider", "model", "role")) -> tuple[list[str], dict]:
    groups: dict = defaultdict(lambda: {"calls": 0, "input": 0, "cached": 0, "output": 0, "cost": 0.0, "live_cost": 0.0, "hits": 0})
    for r in records:
        key = tuple(r.get(k, "?") for k in group_keys)
        g = groups[key]
        g["calls"] += 1
        g["input"] += int(r.get("input_tokens", 0) or 0)
        g["cached"] += int(r.get("cached_tokens", 0) or 0)
        g["output"] += int(r.get("output_tokens", 0) or 0)
        g["cost"] += _generation_cost(r)
        g["live_cost"] += _live_cost(r)
        g["hits"] += 1 if r.get("cache_hit") else 0
    lines = ["| " + " | ".join(k.title() for k in group_keys) + " | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |",
             "|" + "---|" * (len(group_keys) + 6)]
    tot = {"calls": 0, "input": 0, "cached": 0, "output": 0, "cost": 0.0, "live_cost": 0.0, "hits": 0}
    for key in sorted(groups):
        g = groups[key]
        lines.append("| " + " | ".join(str(k) for k in key) +
                     f" | {g['calls']:,} | {g['input']:,} | {g['cached']:,} | {g['output']:,} | {g['input'] + g['output']:,} | {g['cost']:.4f} |")
        for k in tot:
            tot[k] += g[k]
    lines.append("| **Total** |" + " |" * (len(group_keys) - 1) +
                 f" **{tot['calls']:,}** | **{tot['input']:,}** | **{tot['cached']:,}** | **{tot['output']:,}** | "
                 f"**{tot['input'] + tot['output']:,}** | **{tot['cost']:.4f}** |")
    return lines, tot


def write_usage_report(run_id: str) -> Path:
    run_dir = config.RUNS_DIR / run_id
    summary = json.loads((run_dir / "summary.json").read_text(encoding="utf-8")) if (run_dir / "summary.json").exists() else {}
    n = int(summary.get("cases") or 0) or 1
    agent = _read_jsonl(run_dir / "llm_calls.jsonl")
    judge = _read_jsonl(config.RUNS_DIR / f"{run_id}-eval" / "llm_calls.jsonl")
    vision = _read_jsonl(config.CACHE_DIR / "vision_calls.jsonl")

    lines = ["# Token usage and cost report", "",
             f"Run: `{run_id}` ({summary.get('mode', '?')} mode), {summary.get('cases', 0)} requests, the run that wrote the submitted `output.csv`.",
             f"Prices (USD per 1M tokens, `llm/prices.json`) from the providers' official pricing pages, checked {config.PRICES_CHECKED_ON}:", ""]
    used = sorted({(r.get("provider"), r.get("model")) for r in agent + judge + vision if r.get("provider")})
    offpeak = config.offpeak_rules()
    for prov, model in used or [("deepseek", None), ("gemini", None)]:
        p = config.prices_for(prov, model)
        lines.append(f"- {prov} {model or '(default)'}: input {p['input']}, cached input {p.get('cached_input', p['input'])}, "
                     f"output {p['output']}{' (peak rate)' if prov in offpeak else ''}")
    lines.append("")
    for prov, (factor, windows) in sorted(offpeak.items()):
        spans = " and ".join(f"{a}-{b}" for a, b in windows)
        lines.append(f"{prov} bills {factor:g} times the peak rate outside its weekday peak windows ({spans} UTC); "
                     "each call is priced at the rate in force at its timestamp.")
    lines.append("Free-tier calls cost nothing; Gemini calls are priced here at the paid rate. "
                 "Thinking tokens count as output tokens.")
    lines += ["", "## Agent run (per-request roles: spec, creative gate, narrative)", ""]
    if agent:
        t, tot = _table(agent)
        first_cost = tot["cost"] - tot["live_cost"]
        lines += t
        lines += ["", "Per request (divided by the number of requests in the run):", "",
                  f"- Model calls: {tot['calls'] / n:.2f}",
                  f"- Input tokens: {tot['input'] / n:,.0f}; output tokens: {tot['output'] / n:,.0f}; total tokens: {(tot['input'] + tot['output']) / n:,.0f}",
                  f"- Estimated full cost: ${tot['cost'] / n:.5f} per request; ${tot['cost']:.4f} for the run"
                  + (f" (${first_cost:.4f} from cached `--fresh` responses + ${tot['live_cost']:.4f} new calls in this run)" if tot["hits"] else ""),
                  f"- Responses served from the local cache: {tot['hits']} (0 for a `--fresh` run)", ""]
        if tot["hits"]:
            lines += [f"{tot['hits']} of {tot['calls']} responses came from the local response cache, filled by an earlier "
                      "`--fresh` run of the same pipeline whose prompts were unchanged. Every table above and below reports "
                      f"each call's full generation cost (${tot['cost']:.4f} for the agent run, ${tot['cost'] / n:.5f} per request; "
                      f"new incremental spend in this cached re-run was ${tot['live_cost']:.4f}).", ""]
        lines += ["By provider and model:", ""]
        t2, _ = _table(agent, ("provider", "model"))
        lines += t2
    else:
        lines += ["No model calls: this run used `--no-llm` (deterministic safety-net mode).", ""]
    lines += ["", "## One-time media passes (cached in `cache/creatives.json` and `cache/rule_checks.json`)", ""]
    if vision:
        t, tot = _table(vision, ("provider", "model", "role"))
        n_desc = sum(1 for r in vision if str(r.get("role", "")).startswith("describe_"))
        n_rc = sum(1 for r in vision if r.get("role") == "rule_check")
        lines += t + ["", f"Run once ({n_desc} media descriptions, {n_rc} rule-check calls); cached and reused by every request.", ""]
    else:
        lines += ["Not run yet.", ""]
    lines += ["## Evaluator LLM judge (not part of producing output.csv)", ""]
    if judge:
        t, tot = _table(judge, ("provider", "model", "role"))
        lines += t + [""]
    else:
        lines += ["Not run, or rule checks only (`--no-judge`).", ""]
    lines += ["## Overall", ""]
    allrec = agent + vision + judge
    if allrec:
        t, tot = _table(allrec, ("provider", "model"))
        lines += t
    else:
        lines.append("No model calls recorded.")
    lines.append("")
    out = config.EVALUATION_DIR / "usage_report.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
