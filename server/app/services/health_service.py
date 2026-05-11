import random
from datetime import date, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.daily_quote import DailyQuote
from app.models.diet_record import DietRecord
from app.models.syndrome import DiagnosisRecord
from app.services.diary_service import DiaryService


class HealthService:

    @staticmethod
    async def get_dashboard(db: AsyncSession, user_id: str) -> dict:
        today = date.today()
        week_ago = today - timedelta(days=7)

        # 本周食用次数
        result = await db.execute(
            select(func.count(DietRecord.id))
            .where(DietRecord.user_id == user_id)
            .where(DietRecord.recorded_at >= week_ago)
        )
        weekly_count = result.scalar() or 0

        # 日均热量
        daily_calories = []
        for i in range(7):
            d = (today - timedelta(days=i)).isoformat()
            summary = await DiaryService.get_daily_summary(db, user_id, d)
            daily_calories.append(summary["total_calories"])
        avg_calories = round(sum(daily_calories) / len(daily_calories), 1) if daily_calories else 0

        # 诊断历史
        diag_result = await db.execute(
            select(DiagnosisRecord)
            .where(DiagnosisRecord.user_id == user_id)
            .order_by(DiagnosisRecord.created_at.desc())
            .limit(5)
        )
        diagnosis_history = list(diag_result.scalars().all())

        # 营养饼图
        total_protein = total_fat = total_carbs = 0.0
        for i in range(7):
            d = (today - timedelta(days=i)).isoformat()
            s = await DiaryService.get_daily_summary(db, user_id, d)
            total_protein += s["total_protein"]
            total_fat += s["total_fat"]
            total_carbs += s["total_carbs"]

        nutrition_data = [
            {"name": "蛋白质", "value": round(total_protein, 1)},
            {"name": "脂肪", "value": round(total_fat, 1)},
            {"name": "碳水", "value": round(total_carbs, 1)},
        ]

        # 药材周趋势（简化）
        herb_trend = [0] * 7
        for i in range(7):
            d = (today - timedelta(days=i)).isoformat()
            s = await DiaryService.get_daily_summary(db, user_id, d)
            herb_trend[6 - i] = round(sum(h["total_amount_g"] for h in (s.get("herb_intakes") or [])), 1)

        return {
            "weekly_recipe_count": weekly_count,
            "avg_daily_calories": avg_calories,
            "constitution_score": 0,
            "alert_count": 0,
            "nutrition_data": nutrition_data,
            "herb_trend": herb_trend,
            "diagnosis_history": [
                {
                    "date": dr.created_at.isoformat() if dr.created_at else "",
                    "syndrome": dr.explanation or "",
                    "confidence": round(dr.confidence * 100),
                }
                for dr in diagnosis_history
            ],
        }

    @staticmethod
    async def get_daily_quote(db: AsyncSession) -> dict:
        today_str = date.today().isoformat()
        result = await db.execute(select(DailyQuote).where(DailyQuote.date == today_str))
        quote = result.scalar_one_or_none()
        if not quote:
            result = await db.execute(select(DailyQuote))
            all_quotes = list(result.scalars().all())
            if all_quotes:
                quote = random.choice(all_quotes)
        if quote:
            return {"quote_text": quote.quote_text, "source": quote.source, "suitable_season": quote.suitable_season}
        return {"quote_text": "春夏养阳，秋冬养阴。", "source": "《黄帝内经》", "suitable_season": "通用"}
