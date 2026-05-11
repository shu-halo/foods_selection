from datetime import datetime
from pydantic import BaseModel, ConfigDict


class DietRecordCreate(BaseModel):
    recipe_id: str
    servings: float = 1.0
    meal_type: str
    notes: str | None = None
    recorded_at: datetime | None = None


class DietRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    user_id: str
    recipe_id: str | None = None
    servings: float
    meal_type: str
    recorded_at: datetime
    notes: str | None = None
    recipe_name: str | None = None
    recipe_calories: int | None = None


class HerbIntakeSummary(BaseModel):
    herb_id: str
    herb_name: str
    total_amount_g: float
    max_daily_g: float
    is_over_threshold: bool


class SafetyAlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    alert_type: str
    message: str
    is_read: bool
    created_at: datetime


class DailySummaryResponse(BaseModel):
    date: str
    total_calories: float
    total_protein: float
    total_fat: float
    total_carbs: float
    herb_intakes: list[HerbIntakeSummary] | None = None
    alerts: list[SafetyAlertResponse] | None = None


class RecommendationRequest(BaseModel):
    calorie_control: bool = False
    target_calories: int | None = None
    limit: int = 10


class ScoreBreakdown(BaseModel):
    syndrome_match: float
    constitution_fit: float
    season_fit: float
    preference_match: float
    popularity_norm: float


class RecommendationResultResponse(BaseModel):
    recipe_id: str
    recipe_name: str
    recipe: dict | None = None
    score: float
    score_breakdown: ScoreBreakdown | None = None
    warnings: list[str] | None = None
