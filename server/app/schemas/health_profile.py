from datetime import date, datetime
from pydantic import BaseModel, ConfigDict


class HealthProfileCreate(BaseModel):
    gender: str | None = None
    birth_date: date | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    waist_cm: float | None = None
    activity_level: int | None = None
    daily_calorie_target: int | None = None


class HealthProfileUpdate(HealthProfileCreate):
    constitution_type_id: str | None = None


class HealthProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str
    gender: str | None = None
    birth_date: date | None = None
    height_cm: float | None = None
    weight_kg: float | None = None
    waist_cm: float | None = None
    activity_level: int | None = None
    daily_calorie_target: int | None = None
    constitution_type_id: str | None = None


class UserDiseaseCreate(BaseModel):
    disease_name: str
    disease_type: str
    severity: str = "low"
    notes: str | None = None


class UserDiseaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str
    disease_name: str
    disease_type: str
    severity: str
    notes: str | None = None


class UserPreferenceUpdate(BaseModel):
    tastes: list[str] | None = None
    cuisines: list[str] | None = None
    excluded_ingredients: list[str] | None = None


class UserPreferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str | None = None
    user_id: str | None = None
    tastes: list[str] | None = None
    cuisines: list[str] | None = None
    excluded_ingredients: list[str] | None = None
