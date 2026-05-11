from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.symptom import SymptomResponse, SymptomQuestionResponse
from app.schemas.syndrome import DiagnosisSubmit, DiagnosisResultResponse, DiagnosisHistoryResponse
from app.services.diagnosis_service import DiagnosisService

router = APIRouter()


@router.get("/symptoms", response_model=ApiResponse[list[SymptomResponse]])
async def list_symptoms(db: AsyncSession = Depends(get_db)):
    symptoms = await DiagnosisService.list_symptoms(db)
    return ApiResponse(data=symptoms)


@router.get("/symptoms/{symptom_id}/questions", response_model=ApiResponse[list[SymptomQuestionResponse]])
async def get_questions(symptom_id: str, db: AsyncSession = Depends(get_db)):
    questions = await DiagnosisService.get_questions(db, symptom_id)
    if not questions:
        raise HTTPException(status_code=404, detail="症状不存在或暂未配置问卷")
    return ApiResponse(data=questions)


@router.post("/evaluate", response_model=ApiResponse[list[DiagnosisResultResponse]])
async def evaluate(
    data: DiagnosisSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    results = await DiagnosisService.evaluate(db, current_user.id, data.symptom_id, data.answers)
    await db.commit()
    return ApiResponse(data=results, message=f"辨证完成，发现{len(results)}个匹配证型")


@router.get("/history", response_model=ApiResponse[list[DiagnosisHistoryResponse]])
async def diagnosis_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    records = await DiagnosisService.get_history(db, current_user.id)
    return ApiResponse(data=records)
