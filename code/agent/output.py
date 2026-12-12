"""output.csv writer: exact header, UTF-8 without BOM, LF line endings, compact single-line JSON."""
from __future__ import annotations

import csv
import json
from pathlib import Path

import config


def json_cell(value) -> str:
    return json.dumps(value if value is not None else [], ensure_ascii=False, separators=(",", ":"))


def number_cell(value) -> str:
    if value is None:
        return ""
    f = float(value)
    return str(int(f)) if f.is_integer() else f"{f:.2f}"


def to_cells(row: dict) -> list[str]:
    return [
        row["case_id"],
        json_cell(row["allocations_json"]),
        number_cell(row["unallocated_budget_usd"]),
        json_cell(row["decision_metrics_json"]),
        json_cell(row["creative_recommendations_json"]),
        json_cell(row["comparisons_json"]),
        json_cell(row["evidence_refs_json"]),
        " ".join(str(row.get("rationale") or "").split()),
    ]


def write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
        w.writerow(config.OUTPUT_HEADER)
        for row in rows:
            w.writerow(to_cells(row))


def check_csv(path: Path, expected_ids: list[str]) -> list[str]:
    """Re-read a written file and check header, coverage and JSON cells."""
    problems = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        problems.append("file starts with a BOM")
    if b"\r\n" in raw:
        problems.append("file has CRLF line endings")
    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header != config.OUTPUT_HEADER:
            problems.append(f"header mismatch: {header}")
        ids = []
        for rec in reader:
            if len(rec) != len(config.OUTPUT_HEADER):
                problems.append(f"record with {len(rec)} fields")
                continue
            ids.append(rec[0])
            for i, col in enumerate(config.OUTPUT_HEADER):
                if col.endswith("_json"):
                    try:
                        val = json.loads(rec[i])
                    except json.JSONDecodeError:
                        problems.append(f"{rec[0]} {col} is not JSON")
                        continue
                    if not isinstance(val, list) or any(not isinstance(x, dict) for x in val):
                        problems.append(f"{rec[0]} {col} is not an array of objects")
    if ids != expected_ids:
        missing = sorted(set(expected_ids) - set(ids))
        extra = sorted(set(ids) - set(expected_ids))
        dup = len(ids) - len(set(ids))
        problems.append(f"case ids differ from the request file (missing {missing[:5]}, extra {extra[:5]}, duplicates {dup})")
    return problems
