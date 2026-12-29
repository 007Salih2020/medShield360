from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class WorkflowRequest(StrictModel):
    asset_id: str = Field(default="scribe-demo", pattern=r"^[a-z0-9-]{1,64}$")
    patient_id: str = Field(default="PAT-1001", pattern=r"^PAT-\d{4}$")
    prompt: str = Field(default="Summarize the synthetic consultation.", max_length=8000)
    context_docs: list[str] = Field(default_factory=list, max_length=8)
    tool: str = Field(default="get_patient_record", max_length=64)


class AssetInput(StrictModel):
    asset_id: str = Field(pattern=r"^[a-z0-9-]{1,64}$")
    owner: str = Field(min_length=1, max_length=100)
    business_line: Literal["hospital", "pharma", "research"] = "hospital"
    provider: str = Field(default="mock", max_length=64)
    region: str = Field(default="local", max_length=64)
    approved: bool = False
    purpose: str = Field(default="Synthetic documentation", max_length=200)
    data_classification: Literal["synthetic", "public"] = "synthetic"
    autonomous: bool = False
    model: str = Field(default="deterministic-v1", min_length=1, max_length=200)


class ScribeRequest(WorkflowRequest):
    transcript: str = Field(min_length=1, max_length=12000)
    candidate: str | None = Field(default=None, max_length=12000)


class ReviewRequest(StrictModel):
    decision: Literal["REVIEWED", "REJECTED"]
    correction: str | None = Field(default=None, max_length=12000)
    acknowledge_limitations: bool = False


class ComplianceReview(StrictModel):
    framework_id: str = Field(max_length=80)
    jurisdiction: Literal["EU", "DE", "US", "ES", "FR", "UK", "all"]
    business_line: Literal["hospital", "pharma", "research"] = "hospital"
    applicability: Literal["NEEDS_REVIEW", "APPLICABLE", "NOT_APPLICABLE"]
    rationale: str = Field(min_length=20, max_length=2000)
    evidence_reference: str = Field(min_length=3, max_length=200)
    qualified_review_confirmed: bool = False
