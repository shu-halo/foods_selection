from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import get_settings
from app.core.database import engine, Base
from app.api.v1 import auth, users, diagnosis, recipes, recommendations, diary, health, admin

settings = get_settings()


async def lifespan(app: FastAPI):
    """应用生命周期：启动时创建表并初始化种子数据（开发环境），生产环境用 Alembic 迁移"""
    if settings.DEBUG:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        from app.core.database import async_session_factory
        from app.seeds import seed_database
        async with async_session_factory() as session:
            await seed_database(session)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="基于中医辨证施膳理论的个性化药膳推荐平台",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["认证"])
app.include_router(users.router, prefix=f"{settings.API_V1_PREFIX}/users", tags=["用户"])
app.include_router(diagnosis.router, prefix=f"{settings.API_V1_PREFIX}/diagnosis", tags=["辨证"])
app.include_router(recipes.router, prefix=f"{settings.API_V1_PREFIX}/recipes", tags=["药膳"])
app.include_router(recommendations.router, prefix=f"{settings.API_V1_PREFIX}/recommendations", tags=["推荐"])
app.include_router(diary.router, prefix=f"{settings.API_V1_PREFIX}/diary", tags=["饮食日记"])
app.include_router(health.router, prefix=f"{settings.API_V1_PREFIX}/health", tags=["健康"])
app.include_router(admin.router, prefix=f"{settings.API_V1_PREFIX}/admin", tags=["管理"])


@app.get("/")
async def root():
    return {"message": f"欢迎访问{settings.APP_NAME}", "docs": "/docs"}
