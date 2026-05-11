from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.health_profile import HealthProfile
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token


class AuthService:

    @staticmethod
    async def register(db: AsyncSession, username: str, email: str, password: str) -> User:
        existing = await db.execute(
            select(User).where((User.username == username) | (User.email == email))
        )
        if existing.scalar_one_or_none():
            raise ValueError("用户名或邮箱已存在")

        user = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
        )
        db.add(user)
        await db.flush()
        db.add(HealthProfile(user_id=user.id))
        return user

    @staticmethod
    async def login(db: AsyncSession, username: str, password: str) -> dict:
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("用户名或密码错误")
        if not user.is_active:
            raise ValueError("账号已被禁用")

        access_token = create_access_token({"sub": user.id})
        refresh_token = create_refresh_token({"sub": user.id})
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }

    @staticmethod
    def refresh_token(token_str: str) -> dict:
        payload = decode_token(token_str)
        if not payload or payload.get("type") != "refresh":
            raise ValueError("无效的刷新令牌")
        user_id = payload.get("sub")
        access_token = create_access_token({"sub": user_id})
        return {"access_token": access_token, "refresh_token": token_str, "token_type": "bearer"}

    @staticmethod
    async def forgot_password(db: AsyncSession, email: str) -> None:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            return
        reset_token = create_access_token({"sub": user.id, "purpose": "reset_password"}, expires_delta=None)
        # 实际项目中应发送邮件，此处为演示简化

    @staticmethod
    async def reset_password(db: AsyncSession, token: str, new_password: str) -> None:
        payload = decode_token(token)
        if not payload or payload.get("purpose") != "reset_password":
            raise ValueError("无效的重置令牌")
        user_id = payload.get("sub")
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        if not user:
            raise ValueError("用户不存在")
        user.password_hash = hash_password(new_password)
