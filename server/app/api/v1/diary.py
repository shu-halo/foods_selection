from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.diet_record import (
    DietRecordCreate, DietRecordResponse, DailySummaryResponse, SafetyAlertResponse,
)
from app.services.diary_service import DiaryService

router = APIRouter()


@router.post("/records", response_model=ApiResponse[DietRecordResponse])
async def create_record(
    data: DietRecordCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    record = await DiaryService.create_record(db, current_user.id, data.model_dump())
    await db.commit()
    return ApiResponse(data=record, message="饮食记录已保存")


@router.get("/records", response_model=ApiResponse[list[DietRecordResponse]])
async def list_records(
    date: str | None = Query(None, description="日期 YYYY-MM-DD"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    records = await DiaryService.list_records(db, current_user.id, date)
    return ApiResponse(data=records)


@router.get("/records/{record_id}", response_model=ApiResponse[DietRecordResponse])
async def get_record(
    record_id: str,
    db: AsyncSession = Depends(get_db),
):
    record = await DiaryService.get_record(db, record_id)
    if not record:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="记录不存在")
    return ApiResponse(data=record)


@router.get("/summary", response_model=ApiResponse[DailySummaryResponse])
async def daily_summary(
    date: str | None = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    summary = await DiaryService.get_daily_summary(db, current_user.id, date)
    await db.commit()
    return ApiResponse(data=summary)


@router.get("/alerts", response_model=ApiResponse[list[SafetyAlertResponse]])
async def safety_alerts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    alerts = await DiaryService.get_alerts(db, current_user.id)
    return ApiResponse(data=alerts)
