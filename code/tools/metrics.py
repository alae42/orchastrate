"""Options and their decision metrics, computed only from records visible at as_of.

An *option* is one (ad, scope) pair: a campaign ad with at least one visible delivery in an
eligible scope of the case. All visible deliveries of the option are pooled.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from data import visibility as V
from data.loader import Dataset, id_num

PRIMARY_UNITS = {"cost_per_outcome": "USD", "net_value": "USD", "max_confirmed_outcomes": "count"}


def as_number(x: float | int | None, ndigits: int = 2):
    """Round to cents; keep ints as ints so JSON shows 80 rather than 80.0 for whole counts."""
    if x is None:
        return None
    if isinstance(x, int):
        return x
    return round(float(x), ndigits)


def limit_number(x):
    if x is None:
        return None
    f = float(x)
    return int(f) if f.is_integer() else f


def meets(numerator: int, denominator: int, operator: str, limit: float) -> bool:
    """Exact comparison of the rate (in percent) with the limit; no float rounding at the edge."""
    rate = Fraction(100 * numerator, denominator)
    lim = Fraction(str(limit))
    if operator == ">=":
        return rate >= lim
    if operator == ">":
        return rate > lim
    if operator == "<":
        return rate < lim
    return rate <= lim


@dataclass
class Option:
    case_id: str
    ad_id: str
    scope_id: str
    deliveries: list = field(default_factory=list)          # visible delivery rows
    spend: float = 0.0
    outcomes: int | None = None
    primary_status: str = V.UNAVAILABLE
    outcome_reports: list = field(default_factory=list)      # [(delivery_id, report_row|None, status)]
    sec_num: int | None = None
    sec_den: int | None = None
    sec_status: str = V.UNAVAILABLE
    secondary_reports: list = field(default_factory=list)    # [(delivery_id, report_row|None, status)]
    sec_rate: float | None = None
    meets_limit: bool | None = None
    unit_value: float | None = None                         # net_value objective only
    incentive: float = 0.0
    net_value: float | None = None
    primary_value: float | int | None = None
    ad_source: str = "campaign"

    @property
    def key(self) -> tuple[str, str]:
        return (self.ad_id, self.scope_id)

    @property
    def label(self) -> str:
        return f"{self.ad_id}@{self.scope_id}"

    @property
    def cost_per_outcome(self) -> float | None:
        if self.outcomes:
            return self.spend / self.outcomes
        return None


def _primary(opt: Option, objective: str) -> None:
    if opt.primary_status != V.CONFIRMED:
        opt.primary_value = None
        return
    if objective == "cost_per_outcome":
        if opt.outcomes:
            opt.primary_value = round(opt.spend / opt.outcomes, 2)
        else:
            opt.primary_value = None
            opt.primary_status = V.UNAVAILABLE   # no qualifying outcome: cost per outcome is undefined
    elif objective == "net_value":
        if opt.unit_value is None:
            opt.primary_value = None
            opt.primary_status = V.UNAVAILABLE   # no contribution term known at as_of
        else:
            opt.net_value = opt.outcomes * (opt.unit_value - opt.incentive) - opt.spend
            opt.primary_value = round(opt.net_value, 2)
    elif objective == "max_confirmed_outcomes":
        opt.primary_value = opt.outcomes
    else:
        opt.primary_value = opt.outcomes


def build_option(ds: Dataset, req: dict, scope_id: str, ad_id: str, deliveries: list[dict],
                 unit_value: float | tuple[float, bool] | None = None, incentive: float | None = None) -> Option:
    as_of = req["as_of"]
    opt = Option(case_id=req["case_id"], ad_id=ad_id, scope_id=scope_id, deliveries=deliveries,
                 ad_source=ds.ads.get(ad_id, {}).get("ad_source", "campaign"))
    opt.spend = round(sum(float(d["spend_usd"] or 0) for d in deliveries), 2)

    # primary: pooled latest count of the request's success event
    statuses, total = [], 0
    for d in deliveries:
        row, st = V.latest_outcome(ds, d["delivery_id"], req["success_event"], as_of)
        opt.outcome_reports.append((d["delivery_id"], row, st))
        statuses.append(st)
        if st == V.CONFIRMED:
            total += int(row["count"])
    if statuses and all(s == V.CONFIRMED for s in statuses):
        opt.primary_status, opt.outcomes = V.CONFIRMED, total
    elif any(s == V.PENDING for s in statuses):
        opt.primary_status, opt.outcomes = V.PENDING, None
    else:
        opt.primary_status, opt.outcomes = V.UNAVAILABLE, None

    # secondary: pooled numerator / denominator of the request's secondary metric
    statuses, num, den = [], 0, 0
    for d in deliveries:
        row, st = V.latest_secondary(ds, d["delivery_id"], req["secondary_metric"], as_of)
        opt.secondary_reports.append((d["delivery_id"], row, st))
        statuses.append(st)
        if st == V.CONFIRMED:
            num += int(row["numerator"])
            den += int(row["denominator"])
    if statuses and all(s == V.CONFIRMED for s in statuses) and den > 0:
        opt.sec_status, opt.sec_num, opt.sec_den = V.CONFIRMED, num, den
        opt.sec_rate = round(100.0 * num / den, 2)
        opt.meets_limit = meets(num, den, req["secondary_operator"], req["secondary_limit_pct"])
    elif any(s == V.PENDING for s in statuses):
        opt.sec_status = V.PENDING
    else:
        opt.sec_status = V.UNAVAILABLE

    before_incentive = True
    if isinstance(unit_value, tuple):
        uv_val, before_incentive = unit_value[0], bool(unit_value[1])
    else:
        uv_val = unit_value
    req_uv = req.get("outcome_value_usd")
    opt.unit_value = req_uv if req_uv is not None else uv_val
    inc = req.get("incentive_cost_usd") if req.get("incentive_cost_usd") is not None else incentive
    if req_uv is None and uv_val is not None and not before_incentive:
        opt.incentive = 0.0
    else:
        opt.incentive = float(inc) if inc is not None else 0.0
    _primary(opt, req["objective"])
    return opt


def case_options(ds: Dataset, req: dict, unit_values: dict | None = None,
                 incentive: float | None = None) -> list[Option]:
    """All options of a case, ordered by scope id then ad id (numeric).

    unit_values: optional {ad_id or None: value_usd} from the request spec (net_value cases whose
    contribution term is in the question or a limit reason instead of outcome_value_usd).
    """
    unit_values = unit_values or {}
    out: list[Option] = []
    for scope in ds.scopes_by_case.get(req["case_id"], []):
        if scope.get("eligible") != 1:
            continue
        dels = V.visible_deliveries(ds, scope["scope_id"], req["as_of"])
        by_ad: dict[str, list] = {}
        for d in dels:
            by_ad.setdefault(d["ad_id"], []).append(d)
        for ad_id in sorted(by_ad, key=id_num):
            uv = unit_values.get(ad_id, unit_values.get(None))
            out.append(build_option(ds, req, scope["scope_id"], ad_id, by_ad[ad_id], uv, incentive))
    return out


def metric_entry(opt: Option, req: dict) -> dict:
    """One decision_metrics_json object (shape of the worked samples, plus secondary counts)."""
    objective = req["objective"]
    return {
        "ad_variant_id": opt.ad_id,
        "scope": {"scope_id": opt.scope_id},
        "spend_usd": as_number(opt.spend),
        "qualifying_outcomes": opt.outcomes,
        "primary": {
            "name": objective,
            "unit": PRIMARY_UNITS.get(objective, "USD"),
            "value": opt.primary_value,
            "status": opt.primary_status,
        },
        "secondary": {
            "name": req["secondary_metric"],
            "unit": "percent",
            "value": opt.sec_rate,
            "numerator": opt.sec_num,
            "denominator": opt.sec_den,
            "status": opt.sec_status,
            "operator": req["secondary_operator"],
            "limit": limit_number(req["secondary_limit_pct"]),
            "meets_limit": opt.meets_limit,
        },
    }
