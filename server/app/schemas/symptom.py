from pydantic import BaseModel, ConfigDict


class SymptomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    category: str
    description: str | None = None
    icon: str | None = None


class SymptomOption(BaseModel):
    text: str
    value: str
    score: int
    next_question_id: str | None = None


class SymptomQuestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    symptom_id: str
    question_text: str
    question_type: str
    options: list[dict] | None = None
    next_question_id: str | None = None
    sort_order: int
