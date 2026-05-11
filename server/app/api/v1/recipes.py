from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.config import get_settings
from app.schemas.common import ApiResponse, PaginatedResponse
from app.schemas.recipe import RecipeResponse, RecipeListResponse
from app.services.recipe_service import RecipeService

router = APIRouter()
settings = get_settings()


@router.get("", response_model=ApiResponse[PaginatedResponse[RecipeListResponse]])
async def list_recipes(
    search: str | None = Query(None, description="搜索关键词"),
    syndrome: str | None = Query(None, description="适用证型"),
    season: str | None = Query(None, description="季节"),
    difficulty: str | None = Query(None, description="难度"),
    meal_type: str | None = Query(None, description="餐次"),
    page: int = Query(1, ge=1),
    page_size: int = Query(settings.PAGE_SIZE_DEFAULT, le=settings.PAGE_SIZE_MAX),
    db: AsyncSession = Depends(get_db),
):
    recipes, total = await RecipeService.list_recipes(
        db, search=search, syndrome=syndrome, season=season,
        difficulty=difficulty, meal_type=meal_type, page=page, page_size=page_size,
    )
    return ApiResponse(data=PaginatedResponse(items=recipes, total=total, page=page, page_size=page_size))


@router.get("/{recipe_id}")
async def get_recipe(recipe_id: str, db: AsyncSession = Depends(get_db)):
    recipe = await RecipeService.get_recipe(db, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="药膳不存在")
    return ApiResponse(data=_recipe_to_dict(recipe))


def _recipe_to_dict(recipe):
    return {
        "id": recipe.id,
        "name": recipe.name,
        "description": recipe.description,
        "calories": recipe.calories,
        "cooking_time": recipe.cooking_time,
        "difficulty": recipe.difficulty,
        "steps": recipe.steps,
        "efficacy": recipe.efficacy,
        "suitable_syndromes": recipe.suitable_syndromes,
        "contraindications": recipe.contraindications,
        "image_url": recipe.image_url,
        "popularity": recipe.popularity,
        "season": recipe.season,
        "meal_type": recipe.meal_type,
        "ingredients": [
            {"ingredient": {"id": ri.ingredient.id, "name": ri.ingredient.name, "category": ri.ingredient.category,
             "calories_per_100g": ri.ingredient.calories_per_100g, "protein": ri.ingredient.protein,
             "fat": ri.ingredient.fat, "carbs": ri.ingredient.carbs}, "amount_g": ri.amount_g}
            for ri in (recipe.recipe_ingredients or []) if ri.ingredient
        ],
        "herbs": [
            {"herb": {"id": rh.herb.id, "name": rh.herb.name, "nature": rh.herb.nature,
             "flavor": rh.herb.flavor, "meridian": rh.herb.meridian, "efficacy": rh.herb.efficacy,
             "max_daily_g": rh.herb.max_daily_g, "contraindications": rh.herb.contraindications},
             "amount_g": rh.amount_g}
            for rh in (recipe.recipe_herbs or []) if rh.herb
        ],
    }
