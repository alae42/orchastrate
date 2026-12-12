"""Load every input file once into in-memory indexes.

All tables are small (a few thousand rows), so the whole dataset is read into dicts and
lists keyed by the ids the pipeline joins on. Nothing here applies the as_of cutoff;
see data/visibility.py for that.
"""
from __future__ import annotations

import csv
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import config

_NUM_RE = re.compile(r"(\d+)(?!.*\d)")


def id_num(identifier: str | None) -> int:
    """Numeric suffix of an id such as 'outcome-report_10' -> 10 (ids sort numerically)."""
    if not identifier:
        return -1
    m = _NUM_RE.search(identifier)
    return int(m.group(1)) if m else -1


def id_key(identifier: str | None) -> tuple:
    """Sort key: prefix, then numeric suffix."""
    if not identifier:
        return ("", -1)
    return (identifier.rsplit("_", 1)[0], id_num(identifier))


def _num(value: str | None) -> float | int | None:
    if value is None:
        return None
    value = str(value).strip()
    if value == "":
        return None
    f = float(value)
    return int(f) if f.is_integer() else f


def _read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def _read_table(db_path: Path, table: str) -> list[dict]:
    con = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    try:
        con.row_factory = sqlite3.Row
        return [dict(r) for r in con.execute(f'SELECT * FROM "{table}"')]
    finally:
        con.close()


def parse_request(row: dict, source: str) -> dict:
    req = dict(row)
    req["source"] = source
    req["budget_usd"] = _num(row.get("budget_usd")) or 0
    req["outcome_value_usd"] = _num(row.get("outcome_value_usd"))
    req["incentive_cost_usd"] = _num(row.get("incentive_cost_usd"))
    req["secondary_limit_pct"] = _num(row.get("secondary_limit_pct"))
    req["secondary_operator"] = (row.get("secondary_operator") or "<=").strip()
    req["question"] = (row.get("question") or "").strip()
    return req


@dataclass
class Brief:
    campaign_id: str
    path: str
    title: str
    text: str


def parse_brief(path: Path) -> Brief | None:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"`(campaign_\d+)`", text)
    if not m:
        return None
    first = text.strip().splitlines()[0] if text.strip() else ""
    title = first.lstrip("#").strip()
    return Brief(campaign_id=m.group(1), path=path.name, title=title, text=text.replace("\r\n", "\n"))


@dataclass
class Dataset:
    root: Path
    requests: dict = field(default_factory=dict)          # case_id -> request
    sample_ids: list = field(default_factory=list)
    scored_ids: list = field(default_factory=list)
    briefs: dict = field(default_factory=dict)            # campaign_id -> Brief
    scopes: dict = field(default_factory=dict)            # scope_id -> row
    scopes_by_case: dict = field(default_factory=lambda: defaultdict(list))
    ads: dict = field(default_factory=dict)               # ad_id -> row (+ media_paths)
    ads_by_campaign: dict = field(default_factory=lambda: defaultdict(list))
    deliveries: dict = field(default_factory=dict)        # delivery_id -> row
    deliveries_by_scope: dict = field(default_factory=lambda: defaultdict(list))
    deliveries_by_ad: dict = field(default_factory=lambda: defaultdict(list))
    outcome_reports: dict = field(default_factory=dict)   # report_id -> row
    outcomes_by_delivery: dict = field(default_factory=lambda: defaultdict(list))
    secondary_reports: dict = field(default_factory=dict)
    secondary_by_delivery: dict = field(default_factory=lambda: defaultdict(list))
    limits: dict = field(default_factory=dict)            # limit_id -> row
    limits_by_scope: dict = field(default_factory=lambda: defaultdict(list))
    ab_rows: dict = field(default_factory=dict)           # (comparison_id, arm_id, delivery_id) -> row
    ab_by_comparison: dict = field(default_factory=lambda: defaultdict(list))
    ab_by_delivery: dict = field(default_factory=lambda: defaultdict(list))
    segments: dict = field(default_factory=dict)          # segment_report_id -> row
    segments_by_delivery: dict = field(default_factory=lambda: defaultdict(list))

    # ---- convenience lookups -------------------------------------------------
    def request(self, case_id: str) -> dict:
        return self.requests[case_id]

    def brief_for(self, campaign_id: str) -> Brief | None:
        return self.briefs.get(campaign_id)

    def known_id(self, source_id: str) -> bool:
        prefix = source_id.rsplit("_", 1)[0] if "_" in source_id else source_id
        table = {
            "case": self.requests,
            "scope": self.scopes,
            "delivery": self.deliveries,
            "outcome-report": self.outcome_reports,
            "secondary-report": self.secondary_reports,
            "ad-limit": self.limits,
            "ad": self.ads,
            "video-segment": self.segments,
            "campaign": self.briefs,
        }.get(prefix)
        if prefix == "ab-test":
            return source_id in self.ab_by_comparison
        if prefix == "arm":
            return True
        return table is not None and source_id in table


def load_dataset(root: Path | None = None) -> Dataset:
    return _load_dataset_cached(str(root or config.DATASET_DIR))


@lru_cache(maxsize=2)
def _load_dataset_cached(root_str: str) -> Dataset:
    root = Path(root_str)
    ds = Dataset(root=root)

    for source, fname in (("sample", "sample_marketing_requests.csv"), ("scored", "marketing_requests.csv")):
        path = root / fname
        if not path.exists():
            continue
        for row in _read_csv(path):
            req = parse_request(row, source)
            ds.requests[req["case_id"]] = req
            (ds.sample_ids if source == "sample" else ds.scored_ids).append(req["case_id"])

    briefs_dir = root / "campaign_briefs"
    if briefs_dir.exists():
        for p in sorted(briefs_dir.glob("*.md")):
            b = parse_brief(p)
            if b:
                ds.briefs[b.campaign_id] = b

    for row in _read_table(root / "case_scopes.sqlite", "case_scopes"):
        ds.scopes[row["scope_id"]] = row
        if row.get("case_id"):
            ds.scopes_by_case[row["case_id"]].append(row)
    for rows in ds.scopes_by_case.values():
        rows.sort(key=lambda r: id_num(r["scope_id"]))

    for row in _read_table(root / "ads.sqlite", "ads"):
        raw = row.get("media_path") or ""
        row["media_paths"] = [p.strip() for p in raw.replace("\r", "").split("\n") if p.strip()]
        ds.ads[row["ad_id"]] = row
        if row.get("campaign_id"):
            ds.ads_by_campaign[row["campaign_id"]].append(row)

    for row in _read_table(root / "delivery_report.sqlite", "delivery_report"):
        ds.deliveries[row["delivery_id"]] = row
        ds.deliveries_by_scope[row["scope_id"]].append(row)
        ds.deliveries_by_ad[row["ad_id"]].append(row)
    for idx in (ds.deliveries_by_scope, ds.deliveries_by_ad):
        for rows in idx.values():
            rows.sort(key=lambda r: id_num(r["delivery_id"]))

    for row in _read_table(root / "outcome_reports.sqlite", "outcome_reports"):
        ds.outcome_reports[row["report_id"]] = row
        ds.outcomes_by_delivery[row["delivery_id"]].append(row)

    for row in _read_table(root / "secondary_reports.sqlite", "secondary_reports"):
        ds.secondary_reports[row["report_id"]] = row
        ds.secondary_by_delivery[row["delivery_id"]].append(row)

    for row in _read_table(root / "ad_limits.sqlite", "ad_limits"):
        ds.limits[row["limit_id"]] = row
        ds.limits_by_scope[row["scope_id"]].append(row)
    for rows in ds.limits_by_scope.values():
        rows.sort(key=lambda r: id_num(r["limit_id"]))

    for row in _read_table(root / "ab_tests.sqlite", "ab_tests"):
        ds.ab_rows[(row["comparison_id"], row["arm_id"], row["delivery_id"])] = row
        ds.ab_by_comparison[row["comparison_id"]].append(row)
        ds.ab_by_delivery[row["delivery_id"]].append(row)

    for row in _read_table(root / "video_segment_metrics.sqlite", "video_segment_metrics"):
        ds.segments[row["segment_report_id"]] = row
        ds.segments_by_delivery[row["delivery_id"]].append(row)
    for rows in ds.segments_by_delivery.values():
        rows.sort(key=lambda r: (r["segment_start_ms"], id_num(r["segment_report_id"])))

    return ds
