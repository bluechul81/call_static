"""
예측 데이터 API 라우터
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, datetime
from typing import Optional

from ..database import get_db
from ..config import get_settings
from ..services.prediction_service import PredictionService, BUSINESS_HOURS
from ..schemas.call_statistics import DailyPredictionResponse

router = APIRouter()
settings = get_settings()


def is_future_date(query_date: date) -> bool:
    """미래 날짜인지 확인 (과거 데이터 기준일 이후)"""
    historical_end = datetime.strptime(settings.HISTORICAL_DATA_END_DATE, "%Y-%m-%d").date()
    return query_date > historical_end


@router.get("/daily/{query_date}", response_model=DailyPredictionResponse)
async def get_daily_prediction(
    query_date: date,
    db: Session = Depends(get_db)
):
    """
    특정 일자의 시간별 예측 데이터 조회
    """
    # 과거 데이터면 실제 데이터로 리다이렉트 안내
    if not is_future_date(query_date):
        return DailyPredictionResponse(
            success=True,
            message="해당 날짜는 과거 데이터입니다. /api/statistics/daily를 사용하세요.",
            data={
                "date": str(query_date),
                "type": "historical",
                "records": []
            }
        )
    
    prediction_service = PredictionService(db)
    predictions = prediction_service.predict_for_date(query_date)
    
    return DailyPredictionResponse(
        success=True,
        data={
            "date": str(query_date),
            "type": "prediction",
            "records": predictions
        }
    )


@router.get("/hourly", response_model=DailyPredictionResponse)
async def get_hourly_prediction(
    query_date: date = Query(..., alias="date", description="예측 날짜"),
    hour: str = Query(..., description="시간대 (예: 0900, 1000)"),
    db: Session = Depends(get_db)
):
    """
    특정 일자, 특정 시간의 예측 데이터 조회
    """
    if hour not in BUSINESS_HOURS:
        raise HTTPException(
            status_code=400,
            detail=f"유효하지 않은 시간대입니다. 가능한 값: {BUSINESS_HOURS}"
        )
    
    if not is_future_date(query_date):
        return DailyPredictionResponse(
            success=True,
            message="해당 날짜는 과거 데이터입니다.",
            data={
                "date": str(query_date),
                "type": "historical",
                "records": []
            }
        )
    
    prediction_service = PredictionService(db)
    prediction = prediction_service.predict_for_hour(query_date, hour)
    
    return DailyPredictionResponse(
        success=True,
        data={
            "date": str(query_date),
            "type": "prediction",
            "records": [prediction]
        }
    )


@router.get("/range", response_model=DailyPredictionResponse)
async def get_range_prediction(
    start_date: date = Query(..., description="시작 날짜"),
    end_date: date = Query(..., description="종료 날짜"),
    hour: Optional[str] = Query(None, description="특정 시간대 (선택)"),
    db: Session = Depends(get_db)
):
    """
    기간별 예측 데이터 조회
    """
    from datetime import timedelta
    
    if start_date > end_date:
        raise HTTPException(
            status_code=400,
            detail="시작 날짜가 종료 날짜보다 클 수 없습니다."
        )
    
    # 최대 31일까지만 허용
    if (end_date - start_date).days > 31:
        raise HTTPException(
            status_code=400,
            detail="최대 31일까지만 조회 가능합니다."
        )
    
    prediction_service = PredictionService(db)
    all_predictions = []
    
    current_date = start_date
    while current_date <= end_date:
        if is_future_date(current_date):
            if hour:
                pred = prediction_service.predict_for_hour(current_date, hour)
                pred['date'] = str(current_date)
                all_predictions.append(pred)
            else:
                daily_preds = prediction_service.predict_for_date(current_date)
                for p in daily_preds:
                    p['date'] = str(current_date)
                    all_predictions.append(p)
        
        current_date += timedelta(days=1)
    
    return DailyPredictionResponse(
        success=True,
        data={
            "start_date": str(start_date),
            "end_date": str(end_date),
            "type": "prediction",
            "records": all_predictions
        }
    )


@router.get("/compare")
async def compare_with_historical(
    query_date: date = Query(..., alias="date", description="비교할 날짜"),
    hour: str = Query(..., description="시간대"),
    db: Session = Depends(get_db)
):
    """
    예측값과 과거 동일 조건 데이터 비교
    """
    if hour not in BUSINESS_HOURS:
        raise HTTPException(
            status_code=400,
            detail=f"유효하지 않은 시간대입니다."
        )
    
    prediction_service = PredictionService(db)
    
    # 예측값
    prediction = prediction_service.predict_for_hour(query_date, hour)
    
    # 과거 비교 데이터
    historical = prediction_service.get_historical_comparison(query_date, hour)
    
    return {
        "success": True,
        "data": {
            "date": str(query_date),
            "hour": hour,
            "prediction": prediction,
            "historical_average": historical
        }
    }
