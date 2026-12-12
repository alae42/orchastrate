"""Numbers in free text, and whether each traces to a set of known evidence numbers.

Shared by the agent (the narrative checks its own text before output) and the evaluator (R5),
so both apply the same rule.
"""
from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

NUM_RE = re.compile(r"(?<![\w.])\$?(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?%?")
DATE_RE = re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}(?:, \d{4})?\b|\b\d{4}-\d{2}-\d{2}\b"
                     r"|\b\d{1,2}:\d{2}(?:\.\d)?\b")


def numbers_in(text: str) -> list[float]:
    """Numbers in free text, ignoring dates (Apr 27, 2026-04-27) and timestamps (00:04.5)."""
    out = []
    text = DATE_RE.sub(" ", text or "")
    for m in NUM_RE.finditer(text):
        whole = m.group(1).replace(",", "")
        frac = m.group(2)
        try:
            out.append(float(f"{whole}.{frac}") if frac else float(whole))
        except ValueError:
            pass
    return out


def collect_numbers(obj, acc: set) -> set:
    """Every number in a nested JSON-like object (strings are scanned too), rounded to cents."""
    if isinstance(obj, bool) or obj is None:
        return acc
    if isinstance(obj, (int, float)):
        val = round(float(obj), 2)
        acc.add(val)
        if val < 0:
            acc.add(abs(val))
    elif isinstance(obj, str):
        for n in numbers_in(obj):
            acc.add(round(n, 2))
    elif isinstance(obj, dict):
        for v in obj.values():
            collect_numbers(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            collect_numbers(v, acc)
    return acc


def with_roundings(known: set) -> set:
    """Known numbers plus their half-up roundings to 1 and 0 decimals: "54.1%" quotes 54.05."""
    out = set(known)
    for k in known:
        try:
            d = Decimal(str(k))
        except InvalidOperation:
            continue
        out.add(float(d.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)))
        out.add(float(d.quantize(Decimal("1"), rounding=ROUND_HALF_UP)))
    return out


def untraced(text: str, accepted: set) -> list[float]:
    """Numbers in `text` that are not in `accepted` (build it with with_roundings)."""
    return [n for n in numbers_in(text) if round(n, 2) not in accepted]
