from datetime import datetime, date
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.diet_record import DietRecord, SafetyAlert
from app.models.recipe import Recipe, RecipeHerb, RecipeIngredient
from app.models.herb import Herb
from app.models.ingredient import Ingredient


class DiaryService:

    @staticmethod
    async def create_record(db: AsyncSession, user_id: str, data: dict) -> DietRecord:
        record = DietRecord(
            user_id=user_id,
            recipe_id=data.get("recipe_id"),
            servings=data.get("servings", 1.0),
            meal_type=data.get("meal_type"),
            notes=data.get("notes"),
            recorded_at=data.get("recorded_at", datetime.now()),
        )
        db.add(record)
        return record

    @staticmethod
    async def list_records(db: AsyncSession, user_id: str, date_str: str | None = None) -> list:
        query = (
            select(DietRecord, Recipe.name, Recipe.calories)
            .outerjoin(Recipe, DietRecord.recipe_id == Recipe.id)
            .where(DietRecord.user_id == user_id)
            .order_by(DietRecord.recorded_at.desc())
        )
        if date_str:
            query = query.where(func.date(DietRecord.recorded_at) == func.date(date_str))

        result = await db.execute(query)
        records = []
        for row in result.all():
            r = row[0]
            records.append({
                "id": r.id, "user_id": r.user_id, "recipe_id": r.recipe_id,
                "servings": r.servings, "meal_type": r.meal_type,
                "recorded_at": r.recorded_at, "notes": r.notes,
                "recipe_name": row[1], "recipe_calories": row[2],
            })
        return records

    @staticmethod
    async def get_record(db: AsyncSession, record_id: str):
        result = await db.execute(
            select(DietRecord, Recipe.name, Recipe.calories)
            .outerjoin(Recipe, DietRecord.recipe_id == Recipe.id)
            .where(DietRecord.id == record_id)
        )
        row = result.first()
        if not row:
            return None
        r = row[0]
        return {
            "id": r.id, "user_id": r.user_id, "recipe_id": r.recipe_id,
            "servings": r.servings, "meal_type": r.meal_type,
            "recorded_at": r.recorded_at, "notes": r.notes,
            "recipe_name": row[1], "recipe_calories": row[2],
        }

    @staticmethod
    async def get_daily_summary(db: AsyncSession, user_id: str, date_str: str | None = None) -> dict:
        target_date = date_str or date.today().isoformat()
        records = await DiaryService.list_records(db, user_id, target_date)

        total_calories = sum((r.get("recipe_calories") or 0) * (r.get("servings") or 1) for r in records)
        total_protein = 0.0
        total_fat = 0.0
        total_carbs = 0.0

        # 计算营养素
        for r in records:
            if r.get("recipe_id"):
                ri_result = await db.execute(
                    select(RecipeIngredient).where(RecipeIngredient.recipe_id == r["recipe_id"])
                )
                for ri in ri_result.scalars().all():
                    ing_result = await db.execute(select(Ingredient).where(Ingredient.id == ri.ingredient_id))
                    ing = ing_result.scalar_one_or_none()
                    if ing:
                        factor = ri.amount_g / 100 * (r.get("servings") or 1)
                        total_protein += ing.protein * factor
                        total_fat += ing.fat * factor
                        total_carbs += ing.carbs * factor

        # 药材摄入
        herb_intakes: dict[str, dict] = {}
        for r in records:
            if r.get("recipe_id"):
                rh_result = await db.execute(
                    select(RecipeHerb).where(RecipeHerb.recipe_id == r["recipe_id"])
                )
                for rh in rh_result.scalars().all():
                    herb_result = await db.execute(select(Herb).where(Herb.id == rh.herb_id))
                    herb = herb_result.scalar_one_or_none()
                    if herb:
                        hkey = herb.id
                        if hkey not in herb_intakes:
                            herb_intakes[hkey] = {"herb_id": herb.id, "herb_name": herb.name, "total_amount_g": 0, "max_daily_g": herb.max_daily_g}
                        herb_intakes[hkey]["total_amount_g"] += rh.amount_g * (r.get("servings") or 1)

        # 生成安全预警
        alerts_result = await db.execute(
            select(SafetyAlert).where(SafetyAlert.user_id == user_id, SafetyAlert.is_read == False)
        )
        alerts = list(alerts_result.scalars().all())

        for h in herb_intakes.values():
            if h["total_amount_g"] > h["max_daily_g"]:
                existing = any(h["herb_name"] in a.message for a in alerts)
                if not existing:
                    alert = SafetyAlert(
                        user_id=user_id,
                        alert_type="herb_overdose",
                        message=f"{h['herb_name']}日摄入{h['total_amount_g']:.0f}g超过安全上限{h['max_daily_g']:.0f}g",
                    )
                    db.add(alert)
                    alerts.append(alert)

        return {
            "date": target_date,
            "total_calories": round(total_calories, 1),
            "total_protein": round(total_protein, 1),
            "total_fat": round(total_fat, 1),
            "total_carbs": round(total_carbs, 1),
            "herb_intakes": list(herb_intakes.values()),
            "alerts": [
                {"id": a.id, "alert_type": a.alert_type, "message": a.message, "is_read": a.is_read, "created_at": a.created_at}
                for a in alerts
            ],
        }

    @staticmethod
    async def get_alerts(db: AsyncSession, user_id: str) -> list[SafetyAlert]:
        result = await db.execute(
            select(SafetyAlert)
            .where(SafetyAlert.user_id == user_id)
            .order_by(SafetyAlert.created_at.desc())
            .limit(20)
        )
        return list(result.scalars().all())
