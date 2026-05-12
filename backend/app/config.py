"""
환경 설정 모듈
"""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """애플리케이션 설정"""
    
    # 애플리케이션 설정
    APP_NAME: str = "콜센터 콜량 예측 시스템"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 데이터베이스 설정
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "hlihli1!"
    DB_NAME: str = "call_center_db"
    
    # 엑셀 파일 경로
    EXCEL_FILE_PATH: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "콜통계_필드제거.xlsx"
    )
    
    # 모델 저장 경로
    MODEL_PATH: str = os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        "models"
    )
    
    # 과거 데이터 기준일 (이 날짜 이전은 과거 데이터)
    HISTORICAL_DATA_END_DATE: str = "2025-12-31"
    
    @property
    def DATABASE_URL(self) -> str:
        """데이터베이스 연결 URL"""
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """설정 인스턴스 반환 (캐시됨)"""
    return Settings()
