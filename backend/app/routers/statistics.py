"""
통계 데이터 조회 API 라우터
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime
from typing import Optional, List

from ..database import get_db
from ..models.call_statistics import CallStatistics
from ..schemas.call_statistics import (
    BaseResponse, 
    DailyStatisticsResponse,
    HourlyRecord
)

router = APIRouter()


@router.get("/daily/{query_date}", response_model=DailyStatisticsResponse)
async def get_daily_statistics(
    query_date: date,
    db: Session = Depends(get_db)
):
    """
    특정 일자의 시간별 통계 데이터 조회
    """
    records = db.query(CallStatistics).filter(
        CallStatistics.call_date == query_date,
        CallStatistics.is_subtotal == 0
    ).order_by(CallStatistics.call_hour).all()
    
    if not records:
        return DailyStatisticsResponse(
            success=True,
            message="해당 날짜의 데이터가 없습니다.",
            data={
                "date": str(query_date),
                "type": "historical",
                "records": []
            }
        )
    
    hourly_records = []
    for r in records:
        hourly_records.append({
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
    
    return DailyStatisticsResponse(
        success=True,
        data={
            "date": str(query_date),
            "type": "historical",
            "records": hourly_records
        }
    )


@router.get("/hourly", response_model=DailyStatisticsResponse)
async def get_hourly_statistics(
    query_date: date = Query(..., alias="date", description="조회 날짜"),
    hour: str = Query(..., description="시간대 (예: 0900, 1000)"),
    db: Session = Depends(get_db)
):
    """
    특정 일자, 특정 시간의 통계 데이터 조회
    """
    record = db.query(CallStatistics).filter(
        CallStatistics.call_date == query_date,
        CallStatistics.call_hour == hour,
        CallStatistics.is_subtotal == 0
    ).first()
    
    if not record:
        return DailyStatisticsResponse(
            success=True,
            message="해당 데이터가 없습니다.",
            data={
                "date": str(query_date),
                "type": "historical",
                "records": []
            }
        )
    
    return DailyStatisticsResponse(
        success=True,
        data={
            "date": str(query_date),
            "type": "historical",
            "records": [{
                "hour": record.call_hour,
                "agent_count": record.agent_count,
                "inbound_agent": record.inbound_agent,
                "outbound_agent": record.outbound_agent,
                "manager_count": record.manager_count,
                "call_count": record.call_count,
                "answered_count": record.answered_count,
                "missed_count": record.missed_count,
                "outbound_call_count": record.outbound_call_count,
                "total_call_count": record.total_call_count,
                "total_wait_time": record.total_wait_time,
                "avg_wait_time": record.avg_wait_time
            }]
        }
    )


@router.get("/range", response_model=DailyStatisticsResponse)
async def get_range_statistics(
    start_date: date = Query(..., description="시작 날짜"),
    end_date: date = Query(..., description="종료 날짜"),
    hour: Optional[str] = Query(None, description="특정 시간대 (선택)"),
    db: Session = Depends(get_db)
):
    """
    기간별 통계 데이터 조회
    """
    query = db.query(CallStatistics).filter(
        CallStatistics.call_date >= start_date,
        CallStatistics.call_date <= end_date,
        CallStatistics.is_subtotal == 0
    )
    
    if hour:
        query = query.filter(CallStatistics.call_hour == hour)
    
    records = query.order_by(
        CallStatistics.call_date,
        CallStatistics.call_hour
    ).all()
    
    result_records = []
    for r in records:
        result_records.append({
            "date": str(r.call_date),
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
    
    return DailyStatisticsResponse(
        success=True,
        data={
            "start_date": str(start_date),
            "end_date": str(end_date),
            "type": "historical",
            "records": result_records
        }
    )


@router.get("/summary")
async def get_statistics_summary(db: Session = Depends(get_db)):
    """
    전체 통계 요약 정보
    """
    # 전체 레코드 수
    total_count = db.query(func.count(CallStatistics.id)).filter(
        CallStatistics.is_subtotal == 0
    ).scalar()
    
    if total_count == 0:
        return {
            "success": True,
            "data": {
                "total_records": 0,
                "date_range": None,
                "available_hours": []
            }
        }
    
    # 날짜 범위
    min_date = db.query(func.min(CallStatistics.call_date)).scalar()
    max_date = db.query(func.max(CallStatistics.call_date)).scalar()
    
    # 사용 가능한 시간대
    hours = db.query(CallStatistics.call_hour).filter(
        CallStatistics.is_subtotal == 0
    ).distinct().all()
    hours = sorted([h[0] for h in hours])
    
    # 평균 통계
    avg_stats = db.query(
        func.avg(CallStatistics.call_count).label('avg_call'),
        func.avg(CallStatistics.answered_count).label('avg_answered'),
        func.avg(CallStatistics.agent_count).label('avg_agent'),
        func.avg(CallStatistics.avg_wait_time).label('avg_wait')
    ).filter(
        CallStatistics.is_subtotal == 0,
        CallStatistics.call_count > 0
    ).first()
    
    return {
        "success": True,
        "data": {
            "total_records": total_count,
            "date_range": {
                "start": str(min_date),
                "end": str(max_date)
            },
            "available_hours": hours,
            "averages": {
                "call_count": round(avg_stats.avg_call, 1) if avg_stats.avg_call else 0,
                "answered_count": round(avg_stats.avg_answered, 1) if avg_stats.avg_answered else 0,
                "agent_count": round(avg_stats.avg_agent, 1) if avg_stats.avg_agent else 0,
                "avg_wait_time": round(avg_stats.avg_wait, 1) if avg_stats.avg_wait else 0
            }
        }
    }
