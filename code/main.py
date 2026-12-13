"""Campaign budget agent: CLI entry point.

Examples (from the repository root):
    python code/main.py --check                       # list models, one tiny JSON call per provider
    python code/main.py --cases sample --no-llm       # deterministic run on the 37 worked samples
    python code/main.py --cases scored --fresh        # final run -> output.csv + traces + runs/<id>
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="main.py",
        description="Recommend which ads to fund, where, and how much, for each marketing request.",
    )
    p.add_argument("--cases", choices=["sample", "scored", "all"], default="scored",
                   help="Which request file to run: the 37 samples, the 500 scored requests, or both.")
    p.add_argument("--case", action="append", default=[],
                   help="Run only this case_id (repeatable).")
    p.add_argument("--limit", type=int, default=None, help="Run only the first N cases.")
    p.add_argument("--no-llm", action="store_true",
                   help="Deterministic safety-net mode: no model calls, template text.")
    p.add_argument("--fresh", action="store_true",
                   help="Ignore the local LLM response cache (use for the final, reported run).")
    p.add_argument("--check", action="store_true",
                   help="Check configured providers: list models and make one tiny JSON call each.")
    p.add_argument("--replay-traces", action="store_true",
                   help="Zero-API deterministic replay from saved traces/*.json through metrics/allocate/validate.")
    p.add_argument("--explain", metavar="CASE_ID", default=None,
                   help="Print a 1-screen audit card for CASE_ID from its saved trace.")
    p.add_argument("--workers", type=int, default=None, help="Parallel cases (default MAX_WORKERS or 6).")
    p.add_argument("--quiet", action="store_true", help="Less console output.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.check:
        from llm.check import run_check
        return run_check()
    if args.explain:
        from agent.runner import explain_case
        return explain_case(args.explain)
    if args.replay_traces:
        from agent.runner import replay_traces
        return replay_traces(args)
    from agent.runner import run
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
