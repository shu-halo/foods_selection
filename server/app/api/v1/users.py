from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.health_profile import (
    HealthProfileResponse, HealthProfileUpdate,
    UserDiseaseCreate, UserDiseaseResponse,
    UserPreferenceUpdate, UserPreferenceResponse,
)
from app.schemas.constitution import (
    ConstitutionTypeResponse, ConstitutionQuestionResponse,
    ConstitutionAssessmentSubmit, ConstitutionAssessmentResponse,
)
from app.schemas.recipe import RecipeListResponse
from app.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=ApiResponse[UserResponse])
async def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return ApiResponse(data=current_user)


@router.put("/me", response_model=ApiResponse[UserResponse])
async def update_current_user(
    data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user = await UserService.update_user(db, current_user.id, data.model_dump(exclude_none=True))
    await db.commit()
    return ApiResponse(data=user, message="更新成功")


@router.get("/me/profile", response_model=ApiResponse[HealthProfileResponse])
async def get_health_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await UserService.get_health_profile(db, current_user.id)
    return ApiResponse(data=profile)


@router.put("/me/profile", response_model=ApiResponse[HealthProfileResponse])
async def update_health_profile(
    data: HealthProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    profile = await UserService.update_health_profile(db, current_user.id, data.model_dump(exclude_none=True))
    await db.commit()
    return ApiResponse(data=profile, message="档案更新成功")


@router.get("/me/diseases", response_model=ApiResponse[list[UserDiseaseResponse]])
async def get_diseases(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    diseases = await UserService.get_diseases(db, current_user.id)
    return ApiResponse(data=diseases)


@router.post("/me/diseases", response_model=ApiResponse[UserDiseaseResponse])
async def add_disease(
    data: UserDiseaseCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    disease = await UserService.add_disease(db, current_user.id, data.model_dump())
    await db.commit()
    return ApiResponse(data=disease, message="病史添加成功")


@router.delete("/me/diseases/{disease_id}", response_model=ApiResponse)
async def delete_disease(
    disease_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await UserService.delete_disease(db, disease_id)
    await db.commit()
    return ApiResponse(message="已删除")


@router.get("/me/preferences", response_model=ApiResponse[UserPreferenceResponse])
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prefs = await UserService.get_preferences(db, current_user.id)
    return ApiResponse(data=prefs)


@router.put("/me/preferences", response_model=ApiResponse[UserPreferenceResponse])
async def update_preferences(
    data: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prefs = await UserService.update_preferences(db, current_user.id, data.model_dump(exclude_none=True))
    await db.commit()
    return ApiResponse(data=prefs, message="偏好更新成功")


@router.get("/me/constitution", response_model=ApiResponse[list[ConstitutionAssessmentResponse]])
async def get_constitution(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    assessments = await UserService.get_constitution(db, current_user.id)
    return ApiResponse(data=assessments)


@router.post("/me/constitution", response_model=ApiResponse[list[ConstitutionAssessmentResponse]])
async def submit_constitution(
    data: ConstitutionAssessmentSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    assessments = await UserService.submit_constitution(db, current_user.id, data.answers)
    await db.commit()
    return ApiResponse(data=assessments, message="体质评估完成")


@router.get("/me/favorites", response_model=ApiResponse[list[RecipeListResponse]])
async def get_favorites(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    recipes = await UserService.get_favorites(db, current_user.id)
    return ApiResponse(data=recipes)


@router.post("/me/favorites/{recipe_id}", response_model=ApiResponse)
async def add_favorite(
    recipe_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await UserService.add_favorite(db, current_user.id, recipe_id)
    await db.commit()
    return ApiResponse(message="已收藏")


@router.delete("/me/favorites/{recipe_id}", response_model=ApiResponse)
async def delete_favorite(
    recipe_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await UserService.delete_favorite(db, current_user.id, recipe_id)
    await db.commit()
    return ApiResponse(message="已取消收藏")
