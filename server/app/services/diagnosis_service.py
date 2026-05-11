from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.symptom import Symptom, SymptomQuestion
from app.models.syndrome import SyndromeType, DiagnosisRecord
from app.engine.diagnosis import DiagnosisEngine


class DiagnosisService:

    @staticmethod
    async def list_symptoms(db: AsyncSession) -> list[Symptom]:
        result = await db.execute(
            select(Symptom).where(Symptom.is_active == True)
        )
        return list(result.scalars().all())

    @staticmethod
    async def get_questions(db: AsyncSession, symptom_id: str) -> list[SymptomQuestion]:
        result = await db.execute(
            select(SymptomQuestion)
            .where(SymptomQuestion.symptom_id == symptom_id)
            .order_by(SymptomQuestion.sort_order)
        )
        return list(result.scalars().all())

    @staticmethod
    async def evaluate(db: AsyncSession, user_id: str, symptom_id: str, answers: dict) -> list[dict]:
        return await DiagnosisEngine.evaluate(user_id, symptom_id, answers, db)

    @staticmethod
    async def get_history(db: AsyncSession, user_id: str) -> list:
        result = await db.execute(
            select(DiagnosisRecord)
            .options(selectinload(DiagnosisRecord.syndrome_type))
            .where(DiagnosisRecord.user_id == user_id)
            .order_by(DiagnosisRecord.created_at.desc())
            .limit(20)
        )
        return list(result.scalars().all())
