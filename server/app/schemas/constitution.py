from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ConstitutionTypeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str
    characteristics: str | None = None
    care_principles: str | None = None


class ConstitutionQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    type_id: str
    question_text: str
    options: list[dict] | None = None
    sort_order: int


class ConstitutionAssessmentSubmit(BaseModel):
    answers: dict[str, int]


class ConstitutionAssessmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str
    type_id: str
    score: float
    assessed_at: datetime
    type_name: str | None = None
