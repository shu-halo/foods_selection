import json
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.health_profile import HealthProfile
from app.models.disease import UserDisease, UserPreference
from app.models.constitution import ConstitutionType, ConstitutionQuestion, ConstitutionAssessment
from app.models.diet_record import UserFavorite
from app.models.recipe import Recipe


class UserService:

    @staticmethod
    async def get_user(db: AsyncSession, user_id: str) -> User:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("用户不存在")
        return user

    @staticmethod
    async def update_user(db: AsyncSession, user_id: str, data: dict) -> User:
        user = await UserService.get_user(db, user_id)
        for key, val in data.items():
            if val is not None and hasattr(user, key):
                setattr(user, key, val)
        return user

    @staticmethod
    async def get_health_profile(db: AsyncSession, user_id: str):
        result = await db.execute(select(HealthProfile).where(HealthProfile.user_id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def update_health_profile(db: AsyncSession, user_id: str, data: dict):
        result = await db.execute(select(HealthProfile).where(HealthProfile.user_id == user_id))
        profile = result.scalar_one_or_none()
        if not profile:
            profile = HealthProfile(user_id=user_id)
            db.add(profile)
            await db.flush()
        for key, val in data.items():
            if val is not None and hasattr(profile, key):
                setattr(profile, key, val)
        return profile

    @staticmethod
    async def get_diseases(db: AsyncSession, user_id: str) -> list[UserDisease]:
        result = await db.execute(select(UserDisease).where(UserDisease.user_id == user_id))
        return list(result.scalars().all())

    @staticmethod
    async def add_disease(db: AsyncSession, user_id: str, data: dict) -> UserDisease:
        disease = UserDisease(user_id=user_id, **data)
        db.add(disease)
        await db.flush()
        return disease

    @staticmethod
    async def delete_disease(db: AsyncSession, disease_id: str) -> None:
        result = await db.execute(select(UserDisease).where(UserDisease.id == disease_id))
        disease = result.scalar_one_or_none()
        if disease:
            await db.delete(disease)

    @staticmethod
    async def get_preferences(db: AsyncSession, user_id: str):
        result = await db.execute(select(UserPreference).where(UserPreference.user_id == user_id))
        pref = result.scalar_one_or_none()
        if not pref:
            return {"tastes": [], "cuisines": [], "excluded_ingredients": []}
        return {
            "id": pref.id, "user_id": pref.user_id,
            "tastes": json.loads(pref.tastes) if pref.tastes else [],
            "cuisines": json.loads(pref.cuisines) if pref.cuisines else [],
            "excluded_ingredients": json.loads(pref.excluded_ingredients) if pref.excluded_ingredients else [],
        }

    @staticmethod
    async def update_preferences(db: AsyncSession, user_id: str, data: dict) -> dict:
        result = await db.execute(select(UserPreference).where(UserPreference.user_id == user_id))
        pref = result.scalar_one_or_none()
        if not pref:
            pref = UserPreference(user_id=user_id)
            db.add(pref)
            await db.flush()
        if data.get("tastes") is not None:
            pref.tastes = json.dumps(data["tastes"], ensure_ascii=False)
        if data.get("cuisines") is not None:
            pref.cuisines = json.dumps(data["cuisines"], ensure_ascii=False)
        if data.get("excluded_ingredients") is not None:
            pref.excluded_ingredients = json.dumps(data["excluded_ingredients"], ensure_ascii=False)
        return await UserService.get_preferences(db, user_id)

    @staticmethod
    async def get_constitution(db: AsyncSession, user_id: str) -> list:
        result = await db.execute(
            select(ConstitutionAssessment, ConstitutionType.name)
            .join(ConstitutionType, ConstitutionAssessment.type_id == ConstitutionType.id)
            .where(ConstitutionAssessment.user_id == user_id)
            .order_by(ConstitutionAssessment.assessed_at.desc())
        )
        return [
            {
                "id": a.id, "user_id": a.user_id, "type_id": a.type_id,
                "score": a.score, "assessed_at": a.assessed_at, "type_name": name,
            }
            for a, name in result.all()
        ]

    @staticmethod
    async def list_constitution_types(db: AsyncSession):
        result = await db.execute(select(ConstitutionType))
        return list(result.scalars().all())

    @staticmethod
    async def get_constitution_questions(db: AsyncSession, type_id: str):
        result = await db.execute(
            select(ConstitutionQuestion)
            .where(ConstitutionQuestion.type_id == type_id)
            .order_by(ConstitutionQuestion.sort_order)
        )
        return list(result.scalars().all())

    @staticmethod
    async def submit_constitution(db: AsyncSession, user_id: str, answers: dict[str, int]) -> list:
        questions_result = await db.execute(
            select(ConstitutionQuestion).where(ConstitutionQuestion.id.in_(answers.keys()))
        )
        questions = {q.id: q for q in questions_result.scalars().all()}

        type_scores: dict[str, list[float]] = {}
        for qid, score_val in answers.items():
            q = questions.get(qid)
            if q:
                if q.type_id not in type_scores:
                    type_scores[q.type_id] = []
                type_scores[q.type_id].append(score_val)

        assessments = []
        for type_id, scores in type_scores.items():
            avg_score = sum(scores) / len(scores) if scores else 0
            assessment = ConstitutionAssessment(user_id=user_id, type_id=type_id, score=round(avg_score, 2))
            db.add(assessment)
            assessments.append(assessment)

        return assessments

    @staticmethod
    async def get_favorites(db: AsyncSession, user_id: str):
        result = await db.execute(
            select(Recipe)
            .join(UserFavorite, UserFavorite.recipe_id == Recipe.id)
            .where(UserFavorite.user_id == user_id)
        )
        return list(result.scalars().all())

    @staticmethod
    async def add_favorite(db: AsyncSession, user_id: str, recipe_id: str):
        existing = await db.execute(
            select(UserFavorite).where(
                UserFavorite.user_id == user_id, UserFavorite.recipe_id == recipe_id
            )
        )
        if existing.scalar_one_or_none():
            return
        db.add(UserFavorite(user_id=user_id, recipe_id=recipe_id))

    @staticmethod
    async def delete_favorite(db: AsyncSession, user_id: str, recipe_id: str):
        result = await db.execute(
            select(UserFavorite).where(
                UserFavorite.user_id == user_id, UserFavorite.recipe_id == recipe_id
            )
        )
        fav = result.scalar_one_or_none()
        if fav:
            await db.delete(fav)
