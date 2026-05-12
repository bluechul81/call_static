"""
FastAPI 메인 애플리케이션
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .config import get_settings
from .database import init_db
from .routers import statistics, prediction, data

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """애플리케이션 시작/종료 이벤트"""
    # 시작 시 데이터베이스 초기화
    init_db()
    yield
    # 종료 시 정리 작업


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="콜센터 콜량 예측 및 조회 시스템 API",
    lifespan=lifespan
)

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 라우터 등록
app.include_router(statistics.router, prefix="/api/statistics", tags=["통계"])
app.include_router(prediction.router, prefix="/api/prediction", tags=["예측"])
app.include_router(data.router, prefix="/api/data", tags=["데이터"])


@app.get("/")
async def root():
    """루트 엔드포인트"""
    return {
        "message": "콜센터 콜량 예측 시스템 API",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy"}
