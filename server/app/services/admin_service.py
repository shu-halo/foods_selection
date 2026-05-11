from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.recipe import Recipe, RecipeIngredient, RecipeHerb
from app.models.herb import Herb
from app.models.ingredient import Ingredient
from app.models.syndrome import SyndromeType, SyndromeRule
from app.models.symptom import Symptom


class AdminService:

    # ===== 统计 =====
    @staticmethod
    async def get_stats(db: AsyncSession) -> dict:
        tables = [User, Recipe, Herb, Ingredient, SyndromeType, SyndromeRule]
        stats = {}
        for model in tables:
            result = await db.execute(select(func.count()).select_from(model))
            stats[model.__tablename__] = result.scalar() or 0
        return {
            "user_count": stats.get("users", 0),
            "recipe_count": stats.get("recipes", 0),
            "herb_count": stats.get("herbs", 0),
            "ingredient_count": stats.get("ingredients", 0),
            "syndrome_count": stats.get("syndrome_types", 0),
            "rule_count": stats.get("syndrome_rules", 0),
        }

    # ===== 药膳 CRUD =====
    @staticmethod
    async def list_recipes(db: AsyncSession) -> list:
        result = await db.execute(select(Recipe).order_by(Recipe.name))
        return list(result.scalars().all())

    @staticmethod
    async def create_recipe(db: AsyncSession, data: dict) -> Recipe:
        ingredients = data.pop("ingredients", [])
        herbs = data.pop("herbs", [])
        recipe = Recipe(**data)
        db.add(recipe)
        await db.flush()
        for ing in ingredients:
            db.add(RecipeIngredient(recipe_id=recipe.id, ingredient_id=ing["id"], amount_g=ing["amount"]))
        for h in herbs:
            db.add(RecipeHerb(recipe_id=recipe.id, herb_id=h["id"], amount_g=h["amount"]))
        return recipe

    @staticmethod
    async def update_recipe(db: AsyncSession, recipe_id: str, data: dict) -> Recipe:
        result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
        recipe = result.scalar_one_or_none()
        if not recipe:
            raise ValueError("药膳不存在")
        for key, val in data.items():
            if hasattr(recipe, key) and key not in ("ingredients", "herbs"):
                setattr(recipe, key, val)
        return recipe

    @staticmethod
    async def delete_recipe(db: AsyncSession, recipe_id: str) -> None:
        result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
        recipe = result.scalar_one_or_none()
        if recipe:
            await db.delete(recipe)

    # ===== 药材 CRUD =====
    @staticmethod
    async def list_herbs(db: AsyncSession) -> list:
        result = await db.execute(select(Herb).order_by(Herb.name))
        return list(result.scalars().all())

    @staticmethod
    async def create_herb(db: AsyncSession, data: dict) -> Herb:
        herb = Herb(**data)
        db.add(herb)
        return herb

    @staticmethod
    async def update_herb(db: AsyncSession, herb_id: str, data: dict) -> Herb:
        result = await db.execute(select(Herb).where(Herb.id == herb_id))
        herb = result.scalar_one_or_none()
        if not herb:
            raise ValueError("药材不存在")
        for key, val in data.items():
            if hasattr(herb, key):
                setattr(herb, key, val)
        return herb

    @staticmethod
    async def delete_herb(db: AsyncSession, herb_id: str) -> None:
        result = await db.execute(select(Herb).where(Herb.id == herb_id))
        herb = result.scalar_one_or_none()
        if herb:
            await db.delete(herb)

    # ===== 食材 CRUD =====
    @staticmethod
    async def list_ingredients(db: AsyncSession) -> list:
        result = await db.execute(select(Ingredient).order_by(Ingredient.name))
        return list(result.scalars().all())

    @staticmethod
    async def create_ingredient(db: AsyncSession, data: dict) -> Ingredient:
        ing = Ingredient(**data)
        db.add(ing)
        return ing

    @staticmethod
    async def update_ingredient(db: AsyncSession, ingredient_id: str, data: dict) -> Ingredient:
        result = await db.execute(select(Ingredient).where(Ingredient.id == ingredient_id))
        ing = result.scalar_one_or_none()
        if not ing:
            raise ValueError("食材不存在")
        for key, val in data.items():
            if hasattr(ing, key):
                setattr(ing, key, val)
        return ing

    @staticmethod
    async def delete_ingredient(db: AsyncSession, ingredient_id: str) -> None:
        result = await db.execute(select(Ingredient).where(Ingredient.id == ingredient_id))
        ing = result.scalar_one_or_none()
        if ing:
            await db.delete(ing)

    # ===== 证型 CRUD =====
    @staticmethod
    async def list_syndromes(db: AsyncSession) -> list:
        result = await db.execute(select(SyndromeType).order_by(SyndromeType.name))
        return list(result.scalars().all())

    @staticmethod
    async def create_syndrome(db: AsyncSession, data: dict) -> SyndromeType:
        s = SyndromeType(**data)
        db.add(s)
        return s

    @staticmethod
    async def update_syndrome(db: AsyncSession, syndrome_id: str, data: dict) -> SyndromeType:
        result = await db.execute(select(SyndromeType).where(SyndromeType.id == syndrome_id))
        s = result.scalar_one_or_none()
        if not s:
            raise ValueError("证型不存在")
        for key, val in data.items():
            if hasattr(s, key):
                setattr(s, key, val)
        return s

    @staticmethod
    async def delete_syndrome(db: AsyncSession, syndrome_id: str) -> None:
        result = await db.execute(select(SyndromeType).where(SyndromeType.id == syndrome_id))
        s = result.scalar_one_or_none()
        if s:
            await db.delete(s)

    # ===== 规则 CRUD =====
    @staticmethod
    async def list_rules(db: AsyncSession) -> list:
        result = await db.execute(
            select(SyndromeRule).order_by(SyndromeRule.syndrome_type_id, SyndromeRule.rule_type)
        )
        return list(result.scalars().all())

    @staticmethod
    async def create_rule(db: AsyncSession, data: dict) -> SyndromeRule:
        rule = SyndromeRule(**data)
        db.add(rule)
        return rule

    @staticmethod
    async def update_rule(db: AsyncSession, rule_id: str, data: dict) -> SyndromeRule:
        result = await db.execute(select(SyndromeRule).where(SyndromeRule.id == rule_id))
        rule = result.scalar_one_or_none()
        if not rule:
            raise ValueError("规则不存在")
        for key, val in data.items():
            if hasattr(rule, key):
                setattr(rule, key, val)
        return rule

    @staticmethod
    async def delete_rule(db: AsyncSession, rule_id: str) -> None:
        result = await db.execute(select(SyndromeRule).where(SyndromeRule.id == rule_id))
        rule = result.scalar_one_or_none()
        if rule:
            await db.delete(rule)
