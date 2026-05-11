import json
from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.user import User
from app.models.health_profile import HealthProfile
from app.models.disease import UserDisease, UserPreference
from app.models.recipe import Recipe, RecipeIngredient, RecipeHerb
from app.models.herb import Herb
from app.models.ingredient import Ingredient
from app.models.syndrome import DiagnosisRecord
from app.models.diet_record import DietRecord


class RecommendationEngine:
    """多因素加权评分的个性化药膳推荐算法"""

    WEIGHT_SYNDROME = 0.40
    WEIGHT_CONSTITUTION = 0.20
    WEIGHT_SEASON = 0.15
    WEIGHT_PREFERENCE = 0.15
    WEIGHT_POPULARITY = 0.10

    CONSTITUTION_HERB_MAP = {
        "气虚质": ["补气", "益气", "健脾", "补中"],
        "阳虚质": ["温阳", "散寒", "补肾", "温中"],
        "阴虚质": ["滋阴", "润燥", "清热", "养阴"],
        "痰湿质": ["化痰", "祛湿", "健脾", "利水"],
        "湿热质": ["清热", "利湿", "解毒", "泻火"],
        "血瘀质": ["活血", "化瘀", "通络", "行气"],
        "气郁质": ["理气", "解郁", "疏肝", "调畅"],
        "特禀质": ["固表", "益气", "祛风", "抗敏"],
        "平和质": ["调和", "平补", "养生"],
    }

    @staticmethod
    async def get_personalized(
        user_id: str,
        calorie_control: bool,
        target_calories: int | None,
        limit: int,
        db: AsyncSession,
    ) -> list[dict]:
        # 加载用户数据
        profile_result = await db.execute(
            select(HealthProfile).where(HealthProfile.user_id == user_id)
        )
        profile = profile_result.scalar_one_or_none()

        diseases_result = await db.execute(
            select(UserDisease).where(UserDisease.user_id == user_id)
        )
        diseases = diseases_result.scalars().all()
        allergies = [d.disease_name for d in diseases if d.disease_type == "allergy"]
        chronic_diseases = [d.disease_name for d in diseases if d.disease_type == "chronic"]

        pref_result = await db.execute(
            select(UserPreference).where(UserPreference.user_id == user_id)
        )
        preference = pref_result.scalar_one_or_none()

        # 最新诊断证型
        diag_result = await db.execute(
            select(DiagnosisRecord)
            .options(selectinload(DiagnosisRecord.syndrome_type))
            .where(DiagnosisRecord.user_id == user_id)
            .order_by(DiagnosisRecord.created_at.desc())
            .limit(1)
        )
        latest_diagnosis = diag_result.scalar_one_or_none()

        # 今日药材摄入汇总
        today = datetime.now().date()
        records_today_result = await db.execute(
            select(DietRecord)
            .where(DietRecord.user_id == user_id)
            .where(func.date(DietRecord.recorded_at) == today)
        )
        records_today = records_today_result.scalars().all()

        # 今日药材摄入累计
        herb_intake_today: dict[str, float] = {}
        for record in records_today:
            herb_amounts = await RecommendationEngine._get_record_herb_amounts(record, db)
            for herb_id, amount in herb_amounts.items():
                herb_intake_today[herb_id] = herb_intake_today.get(herb_id, 0) + amount

        # 加载所有已发布药膳
        recipes_result = await db.execute(
            select(Recipe)
            .where(Recipe.is_published == True)
            .options(
                selectinload(Recipe.recipe_ingredients).selectinload(RecipeIngredient.ingredient),
                selectinload(Recipe.recipe_herbs).selectinload(RecipeHerb.herb),
            )
        )
        recipes = recipes_result.scalars().all()

        max_popularity = max((r.popularity for r in recipes), default=1)
        current_season = RecommendationEngine._get_current_season()
        user_constitution_id = profile.constitution_type_id if profile else None

        # 偏好解析
        tastes = json.loads(preference.tastes) if preference and preference.tastes else []
        cuisines = json.loads(preference.cuisines) if preference and preference.cuisines else []
        excluded = json.loads(preference.excluded_ingredients) if preference and preference.excluded_ingredients else []

        scored = []
        for recipe in recipes:
            warnings = []
            score_detail = {"syndrome_match": 0.0, "constitution_fit": 0.0, "season_fit": 0.0, "preference_match": 0.0, "popularity_norm": 0.0}

            # 1. 证型匹配 (40%)
            symptoms_list = recipe.suitable_syndromes or []
            if latest_diagnosis:
                diagnosis_syndrome_name = latest_diagnosis.syndrome_type_id
                if diagnosis_syndrome_name and any(
                    diagnosis_syndrome_name in s for s in symptoms_list
                ):
                    score_detail["syndrome_match"] = RecommendationEngine.WEIGHT_SYNDROME * 100
                else:
                    score_detail["syndrome_match"] = 0

            # 2. 体质匹配 (20%)
            if user_constitution_id:
                fit = RecommendationEngine._constitution_fit(user_constitution_id, recipe)
                score_detail["constitution_fit"] = fit * RecommendationEngine.WEIGHT_CONSTITUTION * 100

            # 3. 季节匹配 (15%)
            if recipe.season == "通用":
                score_detail["season_fit"] = RecommendationEngine.WEIGHT_SEASON * 100
            elif recipe.season == current_season:
                score_detail["season_fit"] = RecommendationEngine.WEIGHT_SEASON * 100
            elif RecommendationEngine._is_adjacent_season(recipe.season, current_season):
                score_detail["season_fit"] = RecommendationEngine.WEIGHT_SEASON * 100 * 0.5

            # 4. 偏好匹配 (15%)
            pref_score = 0.0
            recipe_herb_data = [rh.herb for rh in recipe.recipe_herbs if rh.herb]
            recipe_ingredient_data = [ri.ingredient for ri in recipe.recipe_ingredients if ri.ingredient]
            recipe_efficacy = recipe.efficacy or []

            # 口味匹配
            taste_keywords = {
                "酸": ["酸", "醋", "山楂", "乌梅"],
                "苦": ["苦", "苦瓜", "黄连"],
                "甘": ["甘", "甜", "红枣", "枸杞", "桂圆", "蜂蜜", "冰糖"],
                "辛": ["辛", "辣", "生姜", "葱", "蒜", "胡椒"],
                "咸": ["咸", "盐", "酱油"],
                "清淡": ["清淡", "粥", "汤"],
                "麻辣": ["麻辣", "辣", "花椒", "辣椒"],
            }
            for taste in tastes:
                keywords = taste_keywords.get(taste, [taste])
                for kw in keywords:
                    if kw in str(recipe_efficacy) or kw in recipe.name or any(
                        kw in (h.efficacy or "") for h in recipe_herb_data
                    ):
                        pref_score += 0.05
                        break

            # 排除食材硬惩罚
            for excl in excluded:
                for ri in recipe_ingredient_data:
                    if excl in (ri.name if hasattr(ri, 'name') else ''):
                        pref_score -= 25
                        warnings.append(f"包含排除食材：{excl}")

            score_detail["preference_match"] = min(RecommendationEngine.WEIGHT_PREFERENCE * 100, max(-25, pref_score * 100))

            # 5. 热度归一 (10%)
            if max_popularity > 0:
                score_detail["popularity_norm"] = (recipe.popularity / max_popularity) * RecommendationEngine.WEIGHT_POPULARITY * 100

            # 综合评分
            composite = sum(score_detail.values())

            # 卡路里过滤
            if calorie_control and target_calories:
                max_per_meal = target_calories * 0.4
                if recipe.calories > max_per_meal:
                    warnings.append(f"热量{recipe.calories}kcal超过单餐上限{max_per_meal:.0f}kcal")

            # 安全警告
            for rh in recipe.recipe_herbs:
                if rh.herb:
                    current_intake = herb_intake_today.get(rh.herb.id, 0) + rh.amount_g
                    if current_intake > rh.herb.max_daily_g:
                        warnings.append(f"{rh.herb.name}日摄入将达{current_intake:.0f}g，超过安全上限{rh.herb.max_daily_g:.0f}g")

                    contraindication_list = rh.herb.contraindications or []
                    for disease in chronic_diseases:
                        for contra in contraindication_list:
                            if disease in str(contra):
                                warnings.append(f"{rh.herb.name}对{disease}慎用")

            for allergy in allergies:
                for ri in recipe_ingredient_data:
                    ingredient_name = ri.name if isinstance(ri.name, str) else str(ri.name)
                    if allergy in ingredient_name:
                        warnings.append(f"含过敏原：{allergy}")

            scored.append({
                "recipe_id": recipe.id,
                "recipe_name": recipe.name,
                "recipe": {
                    "id": recipe.id,
                    "name": recipe.name,
                    "description": recipe.description,
                    "calories": recipe.calories,
                    "cooking_time": recipe.cooking_time,
                    "difficulty": recipe.difficulty,
                    "season": recipe.season,
                    "meal_type": recipe.meal_type,
                    "efficacy": recipe.efficacy,
                    "suitable_syndromes": recipe.suitable_syndromes,
                    "image_url": recipe.image_url,
                    "popularity": recipe.popularity,
                },
                "score": round(composite, 1),
                "score_breakdown": {
                    "syndrome_match": round(score_detail["syndrome_match"], 1),
                    "constitution_fit": round(score_detail["constitution_fit"], 1),
                    "season_fit": round(score_detail["season_fit"], 1),
                    "preference_match": round(score_detail["preference_match"], 1),
                    "popularity_norm": round(score_detail["popularity_norm"], 1),
                },
                "warnings": warnings[:5],
            })

        scored.sort(key=lambda x: x["score"], reverse=True)
        return scored[:limit]

    @staticmethod
    def _constitution_fit(constitution_type_id: str, recipe: Recipe) -> float:
        efficacy_text = " ".join(recipe.efficacy or [])
        herb_text = " ".join(
            (rh.herb.efficacy or "") for rh in (recipe.recipe_herbs or []) if rh.herb
        )
        combined = efficacy_text + herb_text

        # 查找体质映射（简化：通过证型ID匹配）
        constitution_keywords = RecommendationEngine.CONSTITUTION_HERB_MAP
        matches = 0
        total = 0
        for ctype, keywords in constitution_keywords.items():
            total += len(keywords)
            for kw in keywords:
                if kw in combined:
                    matches += 1

        return min(1.0, matches / max(total, 1))

    @staticmethod
    def _get_current_season() -> str:
        month = datetime.now().month
        if 3 <= month <= 5:
            return "春"
        elif 6 <= month <= 8:
            return "夏"
        elif 9 <= month <= 11:
            return "秋"
        return "冬"

    @staticmethod
    def _is_adjacent_season(season: str, current: str) -> bool:
        order = ["春", "夏", "秋", "冬"]
        if season not in order or current not in order:
            return False
        i, j = order.index(season), order.index(current)
        return abs(i - j) == 1 or abs(i - j) == 3

    @staticmethod
    async def _get_record_herb_amounts(record: DietRecord, db: AsyncSession) -> dict[str, float]:
        if not record.recipe_id:
            return {}
        result = await db.execute(
            select(RecipeHerb).where(RecipeHerb.recipe_id == record.recipe_id)
        )
        herb_amounts = {}
        for rh in result.scalars().all():
            herb_amounts[rh.herb_id] = rh.amount_g * record.servings
        return herb_amounts
