"""
데이터 관리 API 라우터
"""
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Optional

from ..database import get_db
from ..config import get_settings
from ..services.data_loader import DataLoaderService
from ..services.prediction_service import PredictionService, BUSINESS_HOURS
from ..schemas.call_statistics import DataLoadResponse, QueryDataResponse

router = APIRouter()
settings = get_settings()

# 전역 로드 상태 저장
_load_status = {
    "status": "idle",
    "total_rows": 0,
    "loaded_rows": 0,
    "error_message": None,
    "started_at": None,
    "completed_at": None
}


def is_future_date(query_date: date) -> bool:
    """미래 날짜인지 확인"""
    historical_end = datetime.strptime(settings.HISTORICAL_DATA_END_DATE, "%Y-%m-%d").date()
    return query_date > historical_end


@router.post("/load", response_model=DataLoadResponse)
async def load_data(
    background_tasks: BackgroundTasks,
    exclude_subtotal: bool = Query(True, description="소계 데이터 제외 여부"),
    db: Session = Depends(get_db)
):
    """
    엑셀 파일에서 데이터를 DB에 적재
    """
    global _load_status
    
    if _load_status["status"] == "loading":
        return DataLoadResponse(
            success=False,
            message="데이터 로드가 이미 진행 중입니다.",
            data=_load_status
        )
    
    loader = DataLoaderService(db)
    
    try:
        _load_status["status"] = "loading"
        _load_status["started_at"] = datetime.now().isoformat()
        
        result = loader.load_excel_to_db(exclude_subtotal=exclude_subtotal)
        _load_status.update(result)
        
        return DataLoadResponse(
            success=True,
            message="데이터 로드가 완료되었습니다.",
            data=_load_status
        )
    except FileNotFoundError:
        _load_status["status"] = "failed"
        _load_status["error_message"] = "엑셀 파일을 찾을 수 없습니다."
        raise HTTPException(status_code=404, detail="엑셀 파일을 찾을 수 없습니다.")
    except Exception as e:
        _load_status["status"] = "failed"
        _load_status["error_message"] = str(e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status", response_model=DataLoadResponse)
async def get_load_status():
    """
    데이터 로드 상태 확인
    """
    return DataLoadResponse(
        success=True,
        data=_load_status
    )


@router.get("/summary")
async def get_data_summary(db: Session = Depends(get_db)):
    """
    저장된 데이터 요약 정보
    """
    loader = DataLoaderService(db)
    summary = loader.get_data_summary()
    
    return {
        "success": True,
        "data": summary
    }


@router.get("/query", response_model=QueryDataResponse)
async def query_data(
    query_date: date = Query(..., alias="date", description="조회 날짜"),
    query_type: str = Query("daily", alias="type", description="조회 유형 (daily/hourly)"),
    hour: Optional[str] = Query(None, description="시간대 (hourly 조회 시)"),
    db: Session = Depends(get_db)
):
    """
    통합 데이터 조회 API
    - 과거 날짜: DB에서 실제 데이터 조회
    - 미래 날짜: 예측 모델에서 데이터 생성
    """
    from ..models.call_statistics import CallStatistics
    
    is_future = is_future_date(query_date)
    data_type = "prediction" if is_future else "historical"
    
    if is_future:
        # 미래 데이터: 예측
        prediction_service = PredictionService(db)
        
        if query_type == "hourly" and hour:
            if hour not in BUSINESS_HOURS:
                raise HTTPException(status_code=400, detail="유효하지 않은 시간대입니다.")
            records = [prediction_service.predict_for_hour(query_date, hour)]
        else:
            records = prediction_service.predict_for_date(query_date)
        
    else:
        # 과거 데이터: DB 조회
        query = db.query(CallStatistics).filter(
            CallStatistics.call_date == query_date,
            CallStatistics.is_subtotal == 0
        )
        
        if query_type == "hourly" and hour:
            query = query.filter(CallStatistics.call_hour == hour)
        
        db_records = query.order_by(CallStatistics.call_hour).all()
        
        records = []
        for r in db_records:
            records.append({
                "hour": r.call_hour,
                "agent_count": r.agent_count,
                "inbound_agent": r.inbound_agent,
                "outbound_agent": r.outbound_agent,
                "manager_count": r.manager_count,
                "call_count": r.call_count,
                "answered_count": r.answered_count,
                "missed_count": r.missed_count,
                "outbound_call_count": r.outbound_call_count,
                "total_call_count": r.total_call_count,
                "total_wait_time": r.total_wait_time,
                "avg_wait_time": r.avg_wait_time
            })
    
    return QueryDataResponse(
        success=True,
        data={
            "date": str(query_date),
            "type": data_type,
            "records": records
        }
    )
