"""
Pydantic 스키마 정의
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


# ===== 기본 응답 스키마 =====
class BaseResponse(BaseModel):
    """기본 응답 형식"""
    success: bool = True
    message: Optional[str] = None


# ===== 콜 통계 스키마 =====
class CallStatisticsBase(BaseModel):
    """콜 통계 기본 스키마"""
    call_date: date
    call_hour: str
    is_subtotal: int = 0
    agent_count: int = 0
    inbound_agent: int = 0
    outbound_agent: int = 0
    manager_count: int = 0
    call_count: int = 0
    answered_count: int = 0
    missed_count: int = 0
    outbound_call_count: int = 0
    total_call_count: int = 0
    total_wait_time: int = 0
    avg_wait_time: int = 0


class CallStatisticsCreate(CallStatisticsBase):
    """콜 통계 생성 스키마"""
    pass


class CallStatisticsResponse(CallStatisticsBase):
    """콜 통계 응답 스키마"""
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class HourlyRecord(BaseModel):
    """시간별 데이터 레코드"""
    hour: str
    agent_count: int = 0
    inbound_agent: int = 0
    outbound_agent: int = 0
    manager_count: int = 0
    call_count: int = 0
    answered_count: int = 0
    missed_count: int = 0
    outbound_call_count: int = 0
    total_call_count: int = 0
    total_wait_time: int = 0
    avg_wait_time: int = 0


class DailyStatisticsResponse(BaseResponse):
    """일별 통계 응답"""
    data: Optional[dict] = None


# ===== 예측 결과 스키마 =====
class PredictionRecord(BaseModel):
    """예측 데이터 레코드"""
    hour: str
    predicted_agent_count: int = 0
    predicted_call_count: int = 0
    predicted_answered_count: int = 0
    predicted_avg_wait_time: int = 0


class PredictionResultBase(BaseModel):
    """예측 결과 기본 스키마"""
    prediction_date: date
    prediction_hour: str
    predicted_agent_count: int = 0
    predicted_call_count: int = 0
    predicted_answered_count: int = 0
    predicted_avg_wait_time: int = 0
    model_version: Optional[str] = None


class PredictionResultResponse(PredictionResultBase):
    """예측 결과 응답 스키마"""
    id: int
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DailyPredictionResponse(BaseResponse):
    """일별 예측 응답"""
    data: Optional[dict] = None


# ===== 데이터 로드 스키마 =====
class DataLoadStatus(BaseModel):
    """데이터 로드 상태"""
    status: str  # "pending", "loading", "completed", "failed"
    total_rows: int = 0
    loaded_rows: int = 0
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class DataLoadResponse(BaseResponse):
    """데이터 로드 응답"""
    data: Optional[DataLoadStatus] = None


# ===== 통합 조회 스키마 =====
class QueryDataResponse(BaseResponse):
    """통합 조회 응답"""
    data: Optional[dict] = None
