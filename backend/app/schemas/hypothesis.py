from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.enums import HypothesisStatus


class HypothesisCreate(BaseModel):
    case_id: UUID
    title: str = Field(..., min_length=1, max_length=500)
    description: str = Field(..., min_length=1)
    supporting_evidence_ids: list[UUID] = Field(default_factory=list)
    relevant_material_ids: list[UUID] = Field(default_factory=list)
    status: HypothesisStatus = HypothesisStatus.HYPOTHESIS
    confidence: float | None = Field(None, ge=0, le=1)
    limitations: str | None = None

    model_config = ConfigDict(use_enum_values=True, validate_default=True)


class HypothesisUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=500)
    description: str | None = Field(None, min_length=1)
    supporting_evidence_ids: list[UUID] | None = None
    relevant_material_ids: list[UUID] | None = None
    status: HypothesisStatus | None = None
    confidence: float | None = Field(None, ge=0, le=1)
    limitations: str | None = None

    model_config = ConfigDict(use_enum_values=True, validate_default=True)


class HypothesisResponse(BaseModel):
    id: UUID
    case_id: UUID
    title: str
    description: str
    supporting_evidence_ids: list[UUID]
    relevant_material_ids: list[UUID]
    status: str
    confidence: float | None
    limitations: str | None

    model_config = ConfigDict(from_attributes=True)
