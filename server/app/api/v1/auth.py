from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.common import ApiResponse
from app.schemas.user import (
    RegisterRequest, LoginRequest, TokenResponse,
    RefreshRequest, ForgotPasswordRequest, ResetPasswordRequest,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=ApiResponse[UserResponse])
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    try:
        user = await AuthService.register(db, data.username, data.email, data.password)
        await db.commit()
        return ApiResponse(data=user, message="注册成功")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/login", response_model=ApiResponse[TokenResponse])
async def login(data: LoginRequest, db: AsyncSession = Depends(get_db)):
    try:
        tokens = await AuthService.login(db, data.username, data.password)
        await db.commit()
        return ApiResponse(data=tokens, message="登录成功")
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/refresh", response_model=ApiResponse[TokenResponse])
async def refresh_token(data: RefreshRequest):
    try:
        tokens = AuthService.refresh_token(data.refresh_token)
        return ApiResponse(data=tokens, message="令牌刷新成功")
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))


@router.post("/forgot-password", response_model=ApiResponse)
async def forgot_password(data: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    await AuthService.forgot_password(db, data.email)
    await db.commit()
    return ApiResponse(message="如果该邮箱已注册，重置邮件已发送")


@router.post("/reset-password", response_model=ApiResponse)
async def reset_password(data: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    try:
        await AuthService.reset_password(db, data.token, data.new_password)
        await db.commit()
        return ApiResponse(message="密码重置成功")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
