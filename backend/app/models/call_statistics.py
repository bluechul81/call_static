"""
콜 통계 데이터베이스 모델
"""
from sqlalchemy import Column, BigInteger, Integer, String, Date, DateTime, TIMESTAMP
from sqlalchemy.sql import func
from ..database import Base


class CallStatistics(Base):
    """콜 통계 테이블"""
    __tablename__ = "call_statistics"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    call_date = Column(Date, nullable=False, index=True, comment="콜 일자")
    call_hour = Column(String(10), nullable=False, index=True, comment="시간대 (0900~1700)")
    is_subtotal = Column(Integer, default=0, comment="소계 여부 (0=시간별, 1=소계)")
    
    # 상담사 관련
    agent_count = Column(Integer, default=0, comment="상담사 수")
    inbound_agent = Column(Integer, default=0, comment="인바운드 상담사 수")
    outbound_agent = Column(Integer, default=0, comment="아웃바운드 상담사 수")
    manager_count = Column(Integer, default=0, comment="관리자 수")
    
    # 콜 관련
    call_count = Column(Integer, default=0, comment="상담사 호출 건수")
    answered_count = Column(Integer, default=0, comment="상담사 응대 건수")
    missed_count = Column(Integer, default=0, comment="미연결 건수")
    outbound_call_count = Column(Integer, default=0, comment="아웃바운드 콜 수")
    total_call_count = Column(Integer, default=0, comment="총 통화 건수")
    
    # 대기시간 관련
    total_wait_time = Column(Integer, default=0, comment="고객 총 대기시간(초)")
    avg_wait_time = Column(Integer, default=0, comment="평균 상담사 연결 대기시간(초)")
    
    # 타임스탬프
    created_at = Column(DateTime, server_default=func.now(), comment="생성일시")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="수정일시")
    
    def __repr__(self):
        return f"<CallStatistics(date={self.call_date}, hour={self.call_hour})>"


class PredictionResult(Base):
    """예측 결과 테이블 (캐싱용)"""
    __tablename__ = "prediction_results"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    prediction_date = Column(Date, nullable=False, index=True, comment="예측 일자")
    prediction_hour = Column(String(10), nullable=False, index=True, comment="예측 시간대")
    
    # 예측 값
    predicted_agent_count = Column(Integer, default=0, comment="필요 상담사 수")
    predicted_call_count = Column(Integer, default=0, comment="예측 호출 수")
    predicted_answered_count = Column(Integer, default=0, comment="예측 응대 수")
    predicted_avg_wait_time = Column(Integer, default=0, comment="예측 평균 대기시간(초)")
    
    # 모델 정보
    model_version = Column(String(50), comment="모델 버전")
    
    # 타임스탬프
    created_at = Column(DateTime, server_default=func.now(), comment="생성일시")
    
    def __repr__(self):
        return f"<PredictionResult(date={self.prediction_date}, hour={self.prediction_hour})>"
