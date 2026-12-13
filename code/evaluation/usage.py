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


def _table(records: list[dict], group_keys=("provider", "model", "role")) -> tuple[list[str], dict]:
    """Markdown table grouped by `group_keys`, plus totals. tot["cost"] is the sum of the printed
    (rounded) row costs; tot["live_cost"] (new calls only) and tot["cached_cost"] are rounded to 4 places."""
    groups: dict = defaultdict(lambda: {"calls": 0, "input": 0, "cached": 0, "output": 0, "cost": 0.0, "live_cost": 0.0, "hits": 0})
    for r in records:
        key = tuple(r.get(k, "?") for k in group_keys)
        g = groups[key]
        g["calls"] += 1
        g["input"] += int(r.get("input_tokens", 0) or 0)
        g["cached"] += int(r.get("cached_tokens", 0) or 0)
        g["output"] += int(r.get("output_tokens", 0) or 0)
        gen = _generation_cost(r)
        g["cost"] += gen
        g["live_cost"] += 0.0 if r.get("cache_hit") else gen
        g["hits"] += 1 if r.get("cache_hit") else 0
    lines = ["| " + " | ".join(k.title() for k in group_keys) + " | Calls | Input tokens | of which cached | Output tokens | Total tokens | Full cost (USD) |",
             "|" + "---|" * (len(group_keys) + 6)]
    tot = {"calls": 0, "input": 0, "cached": 0, "output": 0, "cost": 0.0, "live_cost": 0.0, "hits": 0}
    for key in sorted(groups):
        g = groups[key]
        g["cost"] = round(g["cost"], 4)  # the printed row cost; the total adds these
        lines.append("| " + " | ".join(str(k) for k in key) +
                     f" | {g['calls']:,} | {g['input']:,} | {g['cached']:,} | {g['output']:,} | {g['input'] + g['output']:,} | {g['cost']:.4f} |")
        for k in tot:
            tot[k] += g[k]
    tot["cost"] = round(tot["cost"], 4)
    tot["live_cost"] = round(tot["live_cost"], 4)
    tot["cached_cost"] = round(tot["cost"] - tot["live_cost"], 4)
    lines.append("| **Total** |" + " |" * (len(group_keys) - 1) +
                 f" **{tot['calls']:,}** | **{tot['input']:,}** | **{tot['cached']:,}** | **{tot['output']:,}** | "
                 f"**{tot['input'] + tot['output']:,}** | **{tot['cost']:.4f}** |")
    return lines, tot


def _vision_breakdown(vision: list[dict]) -> dict:
    """Split vision_calls.jsonl into active (still in creatives.json / rule_checks.json) vs superseded passes."""
    cr_path = config.CACHE_DIR / "creatives.json"
    rc_path = config.CACHE_DIR / "rule_checks.json"
    cr = json.loads(cr_path.read_text(encoding="utf-8")) if cr_path.exists() else {}
    rc = json.loads(rc_path.read_text(encoding="utf-8")) if rc_path.exists() else {}
    cr_files = cr.get("files") or {}
    rc_checks = rc.get("checks") or {}
    active_desc = {(f, m.get("described_at"), m.get("model")) for f, m in cr_files.items() if isinstance(m, dict)}
    active_rc = {(m.get("checked_at"), m.get("checker")) for m in rc_checks.values() if isinstance(m, dict)}
    desc_revised = sum(1 for m in cr_files.values() if isinstance(m, dict) and m.get("revised"))
    rc_ads = len({m.get("ad_id") for m in rc_checks.values() if isinstance(m, dict) and m.get("ad_id")})
    out = {
        "desc_active": 0, "desc_superseded": 0, "rc_active": 0, "rc_superseded": 0,
        "desc_files": len(cr_files), "desc_revised": desc_revised,
        "rc_entries": len(rc_checks), "rc_ads": rc_ads,
        "active_cost": 0.0, "superseded_cost": 0.0,
    }
    for r in vision:
        role = str(r.get("role") or "")
        cost = _generation_cost(r)
        if role.startswith("describe_"):
            act = (not active_desc) or ((r.get("file"), r.get("ts"), r.get("model")) in active_desc)
            out["desc_active" if act else "desc_superseded"] += 1
            out["active_cost" if act else "superseded_cost"] += cost
        elif role == "rule_check":
            checker = f"{r.get('provider')}:{r.get('model')}"
            act = (not active_rc) or ((r.get("ts"), checker) in active_rc)
            out["rc_active" if act else "rc_superseded"] += 1
            out["active_cost" if act else "superseded_cost"] += cost
    out["active_cost"] = round(out["active_cost"], 4)
    out["superseded_cost"] = round(out["superseded_cost"], 4)
    return out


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
    agent_cost = 0.0
    if agent:
        t, tot = _table(agent)
        agent_cost = tot["cost"]
        live_r, total_r, first_r = tot["live_cost"], tot["cost"], tot["cached_cost"]
        lines += t
        lines += ["", "Per request (divided by the number of requests in the run):", "",
                  f"- Model calls: {tot['calls'] / n:.2f}",
                  f"- Input tokens: {tot['input'] / n:,.0f}; output tokens: {tot['output'] / n:,.0f}; total tokens: {(tot['input'] + tot['output']) / n:,.0f}",
                  f"- Estimated full cost: ${total_r / n:.5f} per request; ${total_r:.4f} for the run"
                  + (f" (${first_r:.4f} from cached `--fresh` responses + ${live_r:.4f} new calls in this run)" if tot["hits"] else ""),
                  f"- Responses served from the local cache: {tot['hits']} (0 for a `--fresh` run)", ""]
        if tot["hits"]:
            lines += [f"{tot['hits']} of {tot['calls']} responses came from the local response cache, filled by an earlier "
                      "`--fresh` run of the same pipeline whose prompts were unchanged. Every table above and below reports "
                      f"each call's full generation cost (${total_r:.4f} for the agent run, ${total_r / n:.5f} per request; "
                      f"new incremental spend in this cached re-run was ${live_r:.4f}).", ""]
        lines += ["By provider and model:", ""]
        t2, tot2 = _table(agent, ("provider", "model"))
        lines += t2
        if tot2["cost"] != tot["cost"]:
            lines += ["", f"_Note: each table sums its 4-decimal rounded row costs, so single-row (`${tot2['cost']:.4f}`) "
                      f"and multi-row (`${tot['cost']:.4f}`) agent totals differ by `${abs(tot['cost'] - tot2['cost']):.4f}` rounding._"]
    else:
        lines += ["No model calls: this run used `--no-llm` (deterministic safety-net mode).", ""]
    lines += ["", "## One-time media passes (cached in `cache/creatives.json` and `cache/rule_checks.json`)", ""]
    active_vision_cost = 0.0
    if vision:
        t, tot = _table(vision, ("provider", "model", "role"))
        vb = _vision_breakdown(vision)
        active_vision_cost = vb["active_cost"]
        n_desc = vb["desc_active"] + vb["desc_superseded"]
        n_rc = vb["rc_active"] + vb["rc_superseded"]
        lines += t + [
            "",
            f"Logged across all passes: {n_desc} media descriptions ({vb['desc_active']} active, {vb['desc_superseded']} superseded) "
            f"and {n_rc} rule-check calls ({vb['rc_active']} active in `rule_checks.json`, {vb['rc_superseded']} superseded/abandoned across earlier passes); "
            "active results are cached and reused by every request.",
            "",
            f"Cache provenance: `{vb['desc_files']}` active entries in `cache/creatives.json` (`{vb['desc_revised']}` also carry an offline IDE `revised` audit pass at `$0` external API billing), and `{vb['rc_active']}` active ad-level rule-check calls produced `{vb['rc_entries']}` cached rule-pair entries across `{vb['rc_ads']}` distinct ads in `cache/rule_checks.json`. Active media API cost: `${vb['active_cost']:.4f}` (`${vb['superseded_cost']:.4f}` superseded).",
            "",
        ]
    else:
        lines += ["Not run yet.", ""]
    lines += ["## Evaluator LLM judge (not part of producing output.csv)", ""]
    if judge:
        t, tot = _table(judge, ("provider", "model", "role"))
        lines += t + [""]
        if tot["hits"]:
            lines += [
                f"Judge cache hits: {tot['hits']} of {tot['calls']} calls served from cache "
                f"(${tot['cached_cost']:.4f} cached + ${tot['live_cost']:.4f} live = ${tot['cost']:.4f} full cost).",
                "",
            ]
    else:
        lines += ["Not run, or rule checks only (`--no-judge`).", ""]
    lines += ["## Overall", ""]
    allrec = agent + vision + judge
    if allrec:
        t, tot = _table(allrec, ("provider", "model"))
        lines += t
        if agent:
            lines += [
                "",
                f"Per request ({n} requests): Agent `${agent_cost / n:.5f}`/req (`${agent_cost:.4f}`); "
                f"Agent + active one-time media amortized (`${active_vision_cost:.4f}`) `${(agent_cost + active_vision_cost) / n:.5f}`/req; "
                f"Overall incl. superseded media passes + judge `${tot['cost'] / n:.5f}`/req (`${tot['cost']:.4f}`).",
            ]
    else:
        lines.append("No model calls recorded.")
    lines.append("")
    out = config.EVALUATION_DIR / "usage_report.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out
