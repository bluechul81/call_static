"""
콜량 예측 모델 정의
"""
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from typing import Dict, Any, Optional
import joblib
import os


class CallVolumeModel:
    """콜량 예측 모델"""
    
    def __init__(self, model_type: str = 'random_forest'):
        """
        Args:
            model_type: 모델 유형 ('random_forest', 'gradient_boosting')
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.feature_names = ['hour', 'day_of_week', 'month', 'is_weekend', 'is_holiday']
        
    def _create_model(self):
        """모델 인스턴스 생성"""
        if self.model_type == 'random_forest':
            return RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42,
                n_jobs=-1
            )
        elif self.model_type == 'gradient_boosting':
            return GradientBoostingRegressor(
                n_estimators=100,
                max_depth=5,
                learning_rate=0.1,
                min_samples_split=5,
                min_samples_leaf=2,
                random_state=42
            )
        else:
            raise ValueError(f"지원하지 않는 모델 유형: {self.model_type}")
    
    def fit(self, X: np.ndarray, y: np.ndarray):
        """
        모델 학습
        
        Args:
            X: 특성 배열 [hour, day_of_week, month, is_weekend, is_holiday]
            y: 타겟 배열
        """
        self.model = self._create_model()
        
        # 스케일링
        X_scaled = self.scaler.fit_transform(X)
        
        # 학습
        self.model.fit(X_scaled, y)
        self.is_fitted = True
        
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        예측 수행
        
        Args:
            X: 특성 배열
            
        Returns:
            예측값 배열
        """
        if not self.is_fitted:
            raise RuntimeError("모델이 학습되지 않았습니다.")
        
        X_scaled = self.scaler.transform(X)
        predictions = self.model.predict(X_scaled)
        
        # 음수 예측 방지
        predictions = np.maximum(predictions, 0)
        
        return predictions
    
    def save(self, filepath: str):
        """모델 저장"""
        if not self.is_fitted:
            raise RuntimeError("학습되지 않은 모델은 저장할 수 없습니다.")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'model_type': self.model_type,
            'feature_names': self.feature_names
        }
        joblib.dump(model_data, filepath)
        
    @classmethod
    def load(cls, filepath: str) -> 'CallVolumeModel':
        """모델 로드"""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"모델 파일을 찾을 수 없습니다: {filepath}")
        
        model_data = joblib.load(filepath)
        
        instance = cls(model_type=model_data['model_type'])
        instance.model = model_data['model']
        instance.scaler = model_data['scaler']
        instance.feature_names = model_data['feature_names']
        instance.is_fitted = True
        
        return instance
    
    def get_feature_importance(self) -> Dict[str, float]:
        """특성 중요도 반환"""
        if not self.is_fitted:
            return {}
        
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            return dict(zip(self.feature_names, importances))
        
        return {}


class EnsembleCallModel:
    """앙상블 콜량 예측 모델"""
    
    def __init__(self):
        self.models = {
            'rf': CallVolumeModel('random_forest'),
            'gb': CallVolumeModel('gradient_boosting')
        }
        self.weights = {'rf': 0.6, 'gb': 0.4}
        self.is_fitted = False
    
    def fit(self, X: np.ndarray, y: np.ndarray):
        """모든 모델 학습"""
        for model in self.models.values():
            model.fit(X, y)
        
        self.is_fitted = True
        return self
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """앙상블 예측"""
        if not self.is_fitted:
            raise RuntimeError("모델이 학습되지 않았습니다.")
        
        predictions = np.zeros(len(X))
        
        for name, model in self.models.items():
            pred = model.predict(X)
            predictions += pred * self.weights[name]
        
        return predictions
    
    def save(self, base_path: str):
        """모든 모델 저장"""
        os.makedirs(base_path, exist_ok=True)
        
        for name, model in self.models.items():
            filepath = os.path.join(base_path, f'{name}_model.joblib')
            model.save(filepath)
        
        # 가중치 저장
        weights_path = os.path.join(base_path, 'weights.joblib')
        joblib.dump(self.weights, weights_path)
    
    @classmethod
    def load(cls, base_path: str) -> 'EnsembleCallModel':
        """모든 모델 로드"""
        instance = cls()
        
        for name in instance.models.keys():
            filepath = os.path.join(base_path, f'{name}_model.joblib')
            if os.path.exists(filepath):
                instance.models[name] = CallVolumeModel.load(filepath)
        
        weights_path = os.path.join(base_path, 'weights.joblib')
        if os.path.exists(weights_path):
            instance.weights = joblib.load(weights_path)
        
        instance.is_fitted = True
        return instance
