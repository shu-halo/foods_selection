from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SyndromeTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    category: str
    description: str | None = None
    care_recommendations: str | None = None


class DiagnosisSubmit(BaseModel):
    symptom_id: str
    answers: dict[str, str | list[str]]


class DiagnosisResultResponse(BaseModel):
    syndrome_type_id: str | None = None
    syndrome_type: SyndromeTypeResponse | None = None
    score: float
    max_score: float
    confidence: float
    matched_rules: list[str] | None = None
    explanation: str | None = None


class DiagnosisHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    symptom_id: str | None = None
    syndrome_type_id: str | None = None
    syndrome_type: SyndromeTypeResponse | None = None
    score: float
    max_score: float
    confidence: float
    explanation: str | None = None
    created_at: datetime
