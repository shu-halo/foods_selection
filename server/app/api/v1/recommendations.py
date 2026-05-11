from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.diet_record import RecommendationRequest, RecommendationResultResponse
from app.schemas.recipe import RecipeListResponse
from app.services.recommendation_service import RecommendationService

router = APIRouter()


@router.post("/personalized", response_model=ApiResponse[list[RecommendationResultResponse]])
async def personalized_recommendations(
    data: RecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    results = await RecommendationService.get_personalized(
        db,
        user_id=current_user.id,
        calorie_control=data.calorie_control,
        target_calories=data.target_calories,
        limit=data.limit,
    )
    await db.commit()
    return ApiResponse(data=results, message=f"为您推荐{len(results)}道药膳")


@router.get("/by-syndrome/{syndrome_id}", response_model=ApiResponse[list[RecipeListResponse]])
async def recommendations_by_syndrome(
    syndrome_id: str,
    db: AsyncSession = Depends(get_db),
):
    recipes = await RecommendationService.get_by_syndrome(db, syndrome_id)
    return ApiResponse(data=recipes)
