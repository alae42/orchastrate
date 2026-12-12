"""Pydantic schemas for the LLM outputs. Code validates every field before use."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class _Base(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Referenced(_Base):
    deliveries: list[str] = Field(default_factory=list)
    ads: list[str] = Field(default_factory=list)
    comparisons: list[str] = Field(default_factory=list)
    scopes: list[str] = Field(default_factory=list)


class Quote(_Base):
    ad_id: str
    scope_id: str | None = None
    amount_usd: float
    source: str = "question"


class Booking(_Base):
    mode: Literal["standard", "indivisible_block", "reservation"] = "standard"
    max_bookings: int | None = None
    quotes: list[Quote] = Field(default_factory=list)


class UnitValue(_Base):
    ad_id: str | None = None
    value_usd: float
    before_incentive: bool = True
    effective_on: str | None = None
    source: str = "question"


class SharedCap(_Base):
    ad_ids: list[str] = Field(default_factory=list)
    scope_ids: list[str] = Field(default_factory=list)
    amount_usd: float
    effective_on: str | None = None
    source: str = "question"


class Exclusion(_Base):
    ad_id: str | None = None
    scope_id: str | None = None
    reason: str
    source: str = "question"


class CreativeGate(_Base):
    scope_id: str | None = None
    ad_ids: list[str] = Field(default_factory=list)
    requirement: str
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

    @field_validator("arms")
    @classmethod
    def _arms(cls, v):
        return v if v and v >= 2 else 2


class TestSpec(_Base):
    __test__ = False
    requested: bool = False
    options: list[TestOption] = Field(default_factory=list)
    result_needed_by: str | None = None


class Outputs(_Base):
    analyzed_comparison: bool = False
    proposed_test: bool = False
    creative_recommendation: bool = False
    new_creative_brief: bool = False


class RequestSpec(_Base):
    task_types: list[str] = Field(default_factory=list)
    referenced: Referenced = Field(default_factory=Referenced)
    booking: Booking = Field(default_factory=Booking)
    unit_values: list[UnitValue] = Field(default_factory=list)
    incentive_per_outcome_usd: float | None = None
    shared_caps: list[SharedCap] = Field(default_factory=list)
    exclusions: list[Exclusion] = Field(default_factory=list)
    creative_gates: list[CreativeGate] = Field(default_factory=list)
    test: TestSpec = Field(default_factory=TestSpec)
    outputs: Outputs = Field(default_factory=Outputs)
    sub_questions: list[str] = Field(default_factory=list)
    extra_outputs: list[str] = Field(default_factory=list)
    notes: str = ""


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
