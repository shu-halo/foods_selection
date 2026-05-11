from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.services.health_service import HealthService

router = APIRouter()


@router.get("/dashboard")
async def health_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await HealthService.get_dashboard(db, current_user.id)
    return ApiResponse(data=data)


@router.get("/daily-quote")
async def daily_quote(db: AsyncSession = Depends(get_db)):
    quote = await HealthService.get_daily_quote(db)
    return ApiResponse(data=quote)
