from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.recipe import Recipe, RecipeIngredient, RecipeHerb


class RecipeService:

    @staticmethod
    async def list_recipes(
        db: AsyncSession,
        search: str | None = None,
        syndrome: str | None = None,
        season: str | None = None,
        difficulty: str | None = None,
        meal_type: str | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Recipe], int]:
        query = select(Recipe).where(Recipe.is_published == True)

        if search:
            query = query.where(Recipe.name.ilike(f"%{search}%"))
        if season:
            query = query.where(Recipe.season == season)
        if difficulty:
            query = query.where(Recipe.difficulty == difficulty)
        if meal_type:
            query = query.where(Recipe.meal_type == meal_type)

        count_q = select(func.count()).select_from(query.subquery())
        total_result = await db.execute(count_q)
        total = total_result.scalar() or 0

        query = query.order_by(Recipe.popularity.desc()).offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        recipes = list(result.scalars().all())

        return recipes, total

    @staticmethod
    async def get_recipe(db: AsyncSession, recipe_id: str) -> Recipe | None:
        result = await db.execute(
            select(Recipe)
            .options(
                selectinload(Recipe.recipe_ingredients).selectinload(RecipeIngredient.ingredient),
                selectinload(Recipe.recipe_herbs).selectinload(RecipeHerb.herb),
            )
            .where(Recipe.id == recipe_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def list_by_syndrome(db: AsyncSession, syndrome_name: str, limit: int = 10) -> list[Recipe]:
        result = await db.execute(
            select(Recipe)
            .where(Recipe.is_published == True)
            .order_by(Recipe.popularity.desc())
        )
        recipes = list(result.scalars().all())
        matched = []
        for r in recipes:
            syndromes = r.suitable_syndromes or []
            if any(syndrome_name in s for s in syndromes):
                matched.append(r)
        return matched[:limit]
