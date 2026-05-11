from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.recipe import Recipe
from app.engine.recommendation import RecommendationEngine
from app.services.recipe_service import RecipeService


class RecommendationService:

    @staticmethod
    async def get_personalized(
        db: AsyncSession,
        user_id: str,
        calorie_control: bool = False,
        target_calories: int | None = None,
        limit: int = 10,
    ) -> list[dict]:
        results = await RecommendationEngine.get_personalized(
            user_id, calorie_control, target_calories, limit, db
        )
        # 增加热度
        for r in results:
            await db.execute(
                update(Recipe)
                .where(Recipe.id == r["recipe_id"])
                .values(popularity=Recipe.popularity + 1)
            )
        return results

    @staticmethod
    async def get_by_syndrome(db: AsyncSession, syndrome_name: str) -> list[Recipe]:
        return await RecipeService.list_by_syndrome(db, syndrome_name)
