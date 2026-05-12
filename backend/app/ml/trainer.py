"""
모델 학습 스크립트
"""
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import logging

# 프로젝트 루트 경로 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app.config import get_settings
from app.database import SessionLocal
from app.models.call_statistics import CallStatistics
from app.ml.model import CallVolumeModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


def load_training_data(db_session) -> pd.DataFrame:
    """DB에서 학습 데이터 로드"""
    logger.info("학습 데이터 로드 중...")
    
    records = db_session.query(CallStatistics).filter(
        CallStatistics.is_subtotal == 0,
        CallStatistics.call_count > 0  # 휴일/주말 제외
    ).all()
    
    if not records:
        raise ValueError("학습 데이터가 없습니다. 먼저 데이터를 로드하세요.")
    
    data = []
    for r in records:
        # 시간 변환 ('0900' -> 9)
        hour = int(r.call_hour[:2]) if r.call_hour else 0
        
        # 요일 (0=월, 6=일)
        day_of_week = r.call_date.weekday()
        
        # 월
        month = r.call_date.month
        
        # 주말 여부
        is_weekend = 1 if day_of_week >= 5 else 0
        
        # 공휴일 여부 (간단 체크)
        is_holiday = check_holiday(r.call_date)
        
        data.append({
            'call_date': r.call_date,
            'hour': hour,
            'day_of_week': day_of_week,
            'month': month,
            'is_weekend': is_weekend,
            'is_holiday': is_holiday,
            'call_count': r.call_count,
            'answered_count': r.answered_count,
            'avg_wait_time': r.avg_wait_time,
            'agent_count': r.agent_count
        })
    
    df = pd.DataFrame(data)
    logger.info(f"총 {len(df)}개 레코드 로드됨")
    
    return df


def check_holiday(date) -> int:
    """한국 공휴일 체크 (간단 버전)"""
    fixed_holidays = [
        (1, 1), (3, 1), (5, 5), (6, 6),
        (8, 15), (10, 3), (10, 9), (12, 25)
    ]
    
    if (date.month, date.day) in fixed_holidays:
        return 1
    return 0


def prepare_features(df: pd.DataFrame) -> np.ndarray:
    """특성 배열 생성"""
    feature_cols = ['hour', 'day_of_week', 'month', 'is_weekend', 'is_holiday']
    return df[feature_cols].values


def train_and_evaluate(X: np.ndarray, y: np.ndarray, target_name: str) -> tuple:
    """모델 학습 및 평가"""
    logger.info(f"\n{'='*50}")
    logger.info(f"{target_name} 모델 학습 시작")
    
    # 학습/테스트 분할
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # 모델 학습
    model = CallVolumeModel('random_forest')
    model.fit(X_train, y_train)
    
    # 예측
    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)
    
    # 평가 메트릭
    train_mae = mean_absolute_error(y_train, y_pred_train)
    test_mae = mean_absolute_error(y_test, y_pred_test)
    
    train_rmse = np.sqrt(mean_squared_error(y_train, y_pred_train))
    test_rmse = np.sqrt(mean_squared_error(y_test, y_pred_test))
    
    train_r2 = r2_score(y_train, y_pred_train)
    test_r2 = r2_score(y_test, y_pred_test)
    
    logger.info(f"Train MAE: {train_mae:.2f}, RMSE: {train_rmse:.2f}, R²: {train_r2:.4f}")
    logger.info(f"Test MAE: {test_mae:.2f}, RMSE: {test_rmse:.2f}, R²: {test_r2:.4f}")
    
    # 특성 중요도
    importance = model.get_feature_importance()
    logger.info(f"특성 중요도: {importance}")
    
    # 전체 데이터로 재학습
    model_final = CallVolumeModel('random_forest')
    model_final.fit(X, y)
    
    return model_final, {
        'train_mae': train_mae,
        'test_mae': test_mae,
        'train_rmse': train_rmse,
        'test_rmse': test_rmse,
        'train_r2': train_r2,
        'test_r2': test_r2
    }


def train_all_models():
    """모든 예측 모델 학습"""
    logger.info("="*60)
    logger.info("콜센터 콜량 예측 모델 학습 시작")
    logger.info("="*60)
    
    # DB 세션
    db = SessionLocal()
    
    try:
        # 학습 데이터 로드
        df = load_training_data(db)
        
        # 특성 준비
        X = prepare_features(df)
        
        # 모델 저장 경로
        model_path = settings.MODEL_PATH
        os.makedirs(model_path, exist_ok=True)
        
        # 학습 결과 저장
        results = {}
        
        # 1. 호출 수 예측 모델
        y_call = df['call_count'].values
        model_call, metrics_call = train_and_evaluate(X, y_call, "호출 수 (call_count)")
        model_call.save(os.path.join(model_path, 'call_count_model.joblib'))
        results['call_count'] = metrics_call
        
        # 2. 응대 수 예측 모델
        y_answered = df['answered_count'].values
        model_answered, metrics_answered = train_and_evaluate(X, y_answered, "응대 수 (answered_count)")
        model_answered.save(os.path.join(model_path, 'answered_count_model.joblib'))
        results['answered_count'] = metrics_answered
        
        # 3. 평균 대기시간 예측 모델
        y_wait = df['avg_wait_time'].values
        model_wait, metrics_wait = train_and_evaluate(X, y_wait, "평균 대기시간 (avg_wait_time)")
        model_wait.save(os.path.join(model_path, 'avg_wait_time_model.joblib'))
        results['avg_wait_time'] = metrics_wait
        
        # 학습 결과 저장
        results_path = os.path.join(model_path, 'training_results.joblib')
        joblib.dump({
            'results': results,
            'trained_at': datetime.now().isoformat(),
            'data_count': len(df)
        }, results_path)
        
        logger.info("\n" + "="*60)
        logger.info("모든 모델 학습 완료!")
        logger.info(f"모델 저장 위치: {model_path}")
        logger.info("="*60)
        
        return results
        
    finally:
        db.close()


if __name__ == "__main__":
    train_all_models()
