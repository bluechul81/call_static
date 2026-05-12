"""
예측 서비스
"""
import os
import joblib
import numpy as np
import pandas as pd
from datetime import date, datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
import logging

from ..config import get_settings
from ..models.call_statistics import CallStatistics, PredictionResult

settings = get_settings()
logger = logging.getLogger(__name__)

# 업무 시간대 목록
BUSINESS_HOURS = ['0900', '1000', '1100', '1200', '1300', '1400', '1500', '1600', '1700']


class PredictionService:
    """콜량 예측 서비스"""
    
    def __init__(self, db: Session):
        self.db = db
        self.models = {}
        self._load_models()
    
    def _load_models(self):
        """저장된 모델 로드"""
        model_path = settings.MODEL_PATH
        
        model_files = {
            'call_count': 'call_count_model.joblib',
            'answered_count': 'answered_count_model.joblib',
            'avg_wait_time': 'avg_wait_time_model.joblib'
        }
        
        for name, filename in model_files.items():
            filepath = os.path.join(model_path, filename)
            if os.path.exists(filepath):
                try:
                    self.models[name] = joblib.load(filepath)
                    logger.info(f"모델 로드 완료: {name}")
                except Exception as e:
                    logger.warning(f"모델 로드 실패 ({name}): {e}")
            else:
                logger.warning(f"모델 파일 없음: {filepath}")
    
    def _extract_features(self, target_date: date, hour: str) -> Dict[str, Any]:
        """예측을 위한 특성 추출"""
        # 시간을 정수로 변환 (0900 -> 9)
        hour_int = int(hour[:2])
        
        # 요일 (0=월요일, 6=일요일)
        day_of_week = target_date.weekday()
        
        # 월
        month = target_date.month
        
        # 주말 여부
        is_weekend = 1 if day_of_week >= 5 else 0
        
        # 공휴일 여부 (간단한 한국 공휴일 체크)
        is_holiday = self._check_holiday(target_date)
        
        return {
            'hour': hour_int,
            'day_of_week': day_of_week,
            'month': month,
            'is_weekend': is_weekend,
            'is_holiday': is_holiday
        }
    
    def _check_holiday(self, target_date: date) -> int:
        """한국 공휴일 체크 (간단 버전)"""
        # 주요 공휴일 (매년 고정)
        fixed_holidays = [
            (1, 1),   # 신정
            (3, 1),   # 삼일절
            (5, 5),   # 어린이날
            (6, 6),   # 현충일
            (8, 15),  # 광복절
            (10, 3),  # 개천절
            (10, 9),  # 한글날
            (12, 25), # 크리스마스
        ]
        
        if (target_date.month, target_date.day) in fixed_holidays:
            return 1
        
        return 0
    
    def predict_for_date(self, target_date: date) -> List[Dict[str, Any]]:
        """특정 날짜의 시간별 예측"""
        predictions = []
        
        for hour in BUSINESS_HOURS:
            pred = self.predict_for_hour(target_date, hour)
            predictions.append(pred)
        
        return predictions
    
    def predict_for_hour(self, target_date: date, hour: str) -> Dict[str, Any]:
        """특정 날짜/시간의 예측"""
        features = self._extract_features(target_date, hour)
        
        # 모델이 없으면 과거 데이터 기반 평균으로 예측
        if not self.models:
            return self._predict_by_average(target_date, hour, features)
        
        # 모델 기반 예측
        feature_df = pd.DataFrame([features])
        
        result = {
            'hour': hour,
            'predicted_call_count': 0,
            'predicted_answered_count': 0,
            'predicted_avg_wait_time': 0,
            'predicted_agent_count': 0
        }
        
        try:
            if 'call_count' in self.models:
                result['predicted_call_count'] = max(0, int(self.models['call_count'].predict(feature_df)[0]))
            
            if 'answered_count' in self.models:
                result['predicted_answered_count'] = max(0, int(self.models['answered_count'].predict(feature_df)[0]))
            
            if 'avg_wait_time' in self.models:
                result['predicted_avg_wait_time'] = max(0, int(self.models['avg_wait_time'].predict(feature_df)[0]))
            
            # 필요 상담사 수 계산
            result['predicted_agent_count'] = self._calculate_required_agents(result['predicted_call_count'])
            
        except Exception as e:
            logger.error(f"예측 실패: {e}")
            return self._predict_by_average(target_date, hour, features)
        
        return result
    
    def _predict_by_average(self, target_date: date, hour: str, features: Dict[str, Any]) -> Dict[str, Any]:
        """과거 데이터 평균 기반 예측"""
        from sqlalchemy import func
        
        # 같은 요일, 같은 시간대의 과거 데이터 평균
        query = self.db.query(
            func.avg(CallStatistics.call_count).label('avg_call'),
            func.avg(CallStatistics.answered_count).label('avg_answered'),
            func.avg(CallStatistics.avg_wait_time).label('avg_wait'),
            func.avg(CallStatistics.agent_count).label('avg_agent')
        ).filter(
            CallStatistics.call_hour == hour,
            CallStatistics.is_subtotal == 0,
            CallStatistics.call_count > 0  # 휴일 제외
        )
        
        # 같은 요일 필터
        # SQLAlchemy에서 DAYOFWEEK 사용 (1=일요일, 7=토요일 -> 조정 필요)
        
        result = query.first()
        
        if result and result.avg_call:
            predicted_call = int(result.avg_call)
            predicted_answered = int(result.avg_answered) if result.avg_answered else 0
            predicted_wait = int(result.avg_wait) if result.avg_wait else 0
            predicted_agent = int(result.avg_agent) if result.avg_agent else 0
        else:
            # 데이터가 없으면 기본값
            predicted_call = 0
            predicted_answered = 0
            predicted_wait = 0
            predicted_agent = 0
        
        # 주말/공휴일이면 크게 감소
        if features['is_weekend'] or features['is_holiday']:
            predicted_call = int(predicted_call * 0.1)
            predicted_answered = int(predicted_answered * 0.1)
            predicted_agent = int(predicted_agent * 0.1)
        
        return {
            'hour': hour,
            'predicted_call_count': predicted_call,
            'predicted_answered_count': predicted_answered,
            'predicted_avg_wait_time': predicted_wait,
            'predicted_agent_count': self._calculate_required_agents(predicted_call)
        }
    
    def _calculate_required_agents(self, call_count: int) -> int:
        """필요 상담사 수 계산"""
        # 시간당 처리 가능 콜: 7건 (평균 8분/건)
        # 상담사 가용률: 80%
        calls_per_agent_per_hour = 7 * 0.8  # 5.6건
        
        if call_count <= 0:
            return 0
        
        required = int(np.ceil(call_count / calls_per_agent_per_hour))
        return required
    
    def get_historical_comparison(self, target_date: date, hour: str) -> Optional[Dict[str, Any]]:
        """동일 요일/시간의 과거 데이터 비교"""
        from sqlalchemy import func, extract
        
        day_of_week = target_date.weekday()
        
        # 같은 요일, 같은 시간의 최근 4주 데이터
        four_weeks_ago = target_date - timedelta(weeks=4)
        
        records = self.db.query(CallStatistics).filter(
            CallStatistics.call_hour == hour,
            CallStatistics.is_subtotal == 0,
            CallStatistics.call_date >= four_weeks_ago,
            CallStatistics.call_date < target_date
        ).all()
        
        # 같은 요일만 필터
        same_day_records = [r for r in records if r.call_date.weekday() == day_of_week]
        
        if not same_day_records:
            return None
        
        return {
            'sample_count': len(same_day_records),
            'avg_call_count': int(np.mean([r.call_count for r in same_day_records])),
            'avg_answered_count': int(np.mean([r.answered_count for r in same_day_records])),
            'avg_wait_time': int(np.mean([r.avg_wait_time for r in same_day_records])),
            'avg_agent_count': int(np.mean([r.agent_count for r in same_day_records]))
        }
