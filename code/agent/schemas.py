"""Pydantic schemas for the LLM outputs. Code validates every field before use."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _Base(BaseModel):
    model_config = ConfigDict(extra="ignore")


def _valid_items(model, items) -> list:
    """Keep the list items that validate; one malformed item must not void the whole spec."""
    out = []
    for it in items if isinstance(items, list) else []:
        try:
            out.append(model.model_validate(it))
        except Exception:
            continue
    return out


def _str_items(items) -> list[str]:
    return [str(x) for x in (items if isinstance(items, list) else []) if isinstance(x, (str, int, float)) and str(x)]


def _to_float(v, default: float | None = None) -> float | None:
    if v is None or isinstance(v, bool):
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _min_int(v, minimum: int) -> int:
    try:
        n = int(v)
    except (TypeError, ValueError):
        return minimum
    return n if n >= minimum else minimum


class Referenced(_Base):
    deliveries: list[str] = Field(default_factory=list)
    ads: list[str] = Field(default_factory=list)
    comparisons: list[str] = Field(default_factory=list)
    scopes: list[str] = Field(default_factory=list)

    @field_validator("deliveries", "ads", "comparisons", "scopes", mode="before")
    @classmethod
    def _ids(cls, v):
        return _str_items(v)


class Quote(_Base):
    ad_id: str | None = None  # incomplete quotes are dropped by the sanitizer, not fatal
    scope_id: str | None = None
    amount_usd: float | None = None
    source: str = "question"


class MenuPart(_Base):
    """One placement inside a fixed booking option: amount and the projected counts it buys."""
    ad_id: str | None = None
    scope_id: str | None = None
    amount_usd: float | None = None
    projected_outcomes: float | None = None
    projected_secondary_events: float | None = None  # e.g. expected uninstalls
    projected_secondary_base: float | None = None    # e.g. installs the rate is taken over


class MenuOption(_Base):
    """A fixed, non-proratable booking option from the client's menu (a single buy or a bundle)."""
    name: str = "option"
    parts: list[MenuPart] = Field(default_factory=list)
    excludes: list[str] = Field(default_factory=list)  # names of options it cannot be combined with
    max_count: int = 1
    source: str = "question"

    @field_validator("parts", mode="before")
    @classmethod
    def _parts(cls, v):
        return _valid_items(MenuPart, v)

    @field_validator("excludes", mode="before")
    @classmethod
    def _excludes(cls, v):
        return _str_items(v)

    @field_validator("max_count", mode="before")
    @classmethod
    def _max_count(cls, v):
        return _min_int(v, 1)


class Booking(_Base):
    mode: Literal["standard", "indivisible_block", "reservation", "menu"] = "standard"
    max_bookings: int | None = None
    quotes: list[Quote] = Field(default_factory=list)
    menu: list[MenuOption] = Field(default_factory=list)
    menu_combined_secondary: bool = False     # the limit applies to the combined projected counts
    menu_scope_limit_pct: float | None = None  # an extra cap on the projected rate in every funded scope

    @field_validator("menu", mode="before")
    @classmethod
    def _menu(cls, v):
        return _valid_items(MenuOption, v)

    @field_validator("menu_combined_secondary", mode="before")
    @classmethod
    def _combined(cls, v):
        return bool(v)

    @field_validator("mode", mode="before")
    @classmethod
    def _mode(cls, v):
        # Normalise spelling only. Another value fails validation, so the repair round asks the
        # model again instead of silently filling a block booking as a standard one.
        return str(v or "standard").strip().lower().replace(" ", "_").replace("-", "_")

    @field_validator("quotes", mode="before")
    @classmethod
    def _quotes(cls, v):
        return _valid_items(Quote, v)


class UnitValue(_Base):
    ad_id: str | None = None
    value_usd: float | None = None
    before_incentive: bool = True
    effective_on: str | None = None
    source: str = "question"


class SharedCap(_Base):
    ad_ids: list[str] = Field(default_factory=list)
    scope_ids: list[str] = Field(default_factory=list)
    amount_usd: float | None = None
    effective_on: str | None = None
    source: str = "question"


class Exclusion(_Base):
    ad_id: str | None = None
    scope_id: str | None = None
    reason: str = ""
    source: str = "question"


class SecondaryBound(_Base):
    """Counts the client gives for a still-pending secondary audit, and which bound must meet the limit.
    Example: 98 of a fixed 100 adjudicated with 0 events, 2 unresolved, at most 1 event each."""
    ad_id: str | None = None
    scope_id: str | None = None
    report_id: str | None = None
    adjudicated: float | None = None              # units already adjudicated (98)
    adjudicated_events: float | None = None       # events among them (0)
    unresolved: float | None = None               # units still open (2); denominator - adjudicated if omitted
    max_events_per_unresolved: float = 1.0
    denominator: float | None = None              # fixed denominator (100)
    rule: Literal["worst_case", "best_case"] = "worst_case"
    source: str = "question"

    @field_validator("rule", mode="before")
    @classmethod
    def _rule(cls, v):
        v = str(v or "worst_case").strip().lower().replace(" ", "_").replace("-", "_")
        return v if v in ("worst_case", "best_case") else "worst_case"

    @field_validator("max_events_per_unresolved", mode="before")
    @classmethod
    def _per(cls, v):
        return 1.0 if v is None else v


class CreativeGate(_Base):
    scope_id: str | None = None
    ad_ids: list[str] = Field(default_factory=list)
    requirement: str = ""
    source: str = "question"
    played_window_only: bool = False


class TestOption(_Base):
    __test__ = False  # not a pytest test class
    name: str = "proposed test"
    scope_id: str | None = None
    arms: int = 2
    per_arm_media_usd: float | None = None
    one_time_fee_usd: float = 0.0
    total_cost_usd: float | None = None
    needed_per_arm: int | None = None
    available_per_arm: int | None = None
    per_arm_per_day: float | None = None
    start_date: str | None = None
    review_days: int | None = None
    source: str = "question"

    @field_validator("arms", mode="before")
    @classmethod
    def _arms(cls, v):
        return _min_int(v, 2)

    @field_validator("one_time_fee_usd", mode="before")
    @classmethod
    def _fee(cls, v):
        return _to_float(v, 0.0)

    @field_validator("needed_per_arm", "available_per_arm", "review_days", mode="before")
    @classmethod
    def _opt_int(cls, v):
        # Drop a bad optional integer (e.g. a dollar float put into available_per_arm) instead of
        # letting Pydantic reject the entire TestOption.
        f = _to_float(v)
        return int(round(f)) if f is not None and f.is_integer() else None

    @field_validator("per_arm_media_usd", "total_cost_usd", "per_arm_per_day", mode="before")
    @classmethod
    def _opt_float(cls, v):
        return _to_float(v)


class TestSpec(_Base):
    __test__ = False
    requested: bool = False
    options: list[TestOption] = Field(default_factory=list)
    result_needed_by: str | None = None

    @field_validator("options", mode="before")
    @classmethod
    def _options(cls, v):
        return _valid_items(TestOption, v)


class Outputs(_Base):
    analyzed_comparison: bool = False
    proposed_test: bool = False
    creative_recommendation: bool = False
    new_creative_brief: bool = False


_SPEC_ITEMS = {"unit_values": UnitValue, "shared_caps": SharedCap, "exclusions": Exclusion,
               "creative_gates": CreativeGate, "secondary_bounds": SecondaryBound}


class RequestSpec(_Base):
    task_types: list[str] = Field(default_factory=list)
    referenced: Referenced = Field(default_factory=Referenced)
    booking: Booking = Field(default_factory=Booking)
    unit_values: list[UnitValue] = Field(default_factory=list)
    incentive_per_outcome_usd: float | None = None
    shared_caps: list[SharedCap] = Field(default_factory=list)
    exclusions: list[Exclusion] = Field(default_factory=list)
    creative_gates: list[CreativeGate] = Field(default_factory=list)
    secondary_bounds: list[SecondaryBound] = Field(default_factory=list)
    test: TestSpec = Field(default_factory=TestSpec)
    outputs: Outputs = Field(default_factory=Outputs)
    sub_questions: list[str] = Field(default_factory=list)
    extra_outputs: list[str] = Field(default_factory=list)
    notes: str = ""

    @field_validator("unit_values", "shared_caps", "exclusions", "creative_gates", "secondary_bounds", mode="before")
    @classmethod
    def _items(cls, v, info):
        return _valid_items(_SPEC_ITEMS[info.field_name], v)

    @field_validator("task_types", "sub_questions", "extra_outputs", mode="before")
    @classmethod
    def _strings(cls, v):
        return _str_items(v)

    @field_validator("notes", mode="before")
    @classmethod
    def _notes(cls, v):
        return "" if v is None else str(v)

    @field_validator("referenced", "booking", "test", "outputs", mode="before")
    @classmethod
    def _objects(cls, v):
        return v if isinstance(v, (dict, BaseModel)) else {}


class GateResult(_Base):
    ad_id: str
    compliant: Literal["true", "false", "unknown"] | bool
    evidence: str = ""
    reference: str = ""

    def verdict(self) -> str:
        v = self.compliant
        if isinstance(v, bool):
            return "true" if v else "false"
        return v


class GateOut(_Base):
    results: list[GateResult] = Field(default_factory=list)


class CreativeRec(_Base):
    ad_variant_id: str | None = None
    element: str
    proposed_change: str
    reference: str | None = None
    reason: str | None = None
    source_id: str | None = None


class ComparisonOut(_Base):
    status: Literal["analyzed", "proposed"]
    comparison_id: str | None = None
    arms: list[str] = Field(default_factory=list)
    varied: list[str] = Field(default_factory=list)
    held_fixed: list[str] = Field(default_factory=list)
    finding: str | None = None
    decision_rule: str | None = None
    test_option: str | None = None      # which priced test option this proposal uses (name), if any


class EvidenceOut(_Base):
    source_id: str
    detail: str


class NarrativeOut(_Base):
    creative_recommendations: list[CreativeRec] = Field(default_factory=list)
    comparisons: list[ComparisonOut] = Field(default_factory=list)
    extra_evidence: list[EvidenceOut] = Field(default_factory=list)
    rationale: str
