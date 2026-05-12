"""
엑셀 데이터 로드 서비스
"""
import pandas as pd
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy.dialects.mysql import insert
import logging

from ..config import get_settings
from ..models.call_statistics import CallStatistics

settings = get_settings()
logger = logging.getLogger(__name__)


class DataLoaderService:
    """엑셀 데이터 로드 서비스"""
    
    # 엑셀 컬럼 -> DB 컬럼 매핑
    COLUMN_MAPPING = {
        '시간': 'call_hour',
        '일자': 'call_date',
        '소계구분': 'is_subtotal',
        '상담사수': 'agent_count',
        '인바운드상담사': 'inbound_agent',
        '아웃바운드상담사': 'outbound_agent',
        '관리자': 'manager_count',
        '상담사호출건': 'call_count',
        '상담사응대건': 'answered_count',
        '미연결건수': 'missed_count',
        '아웃바운드콜수': 'outbound_call_count',
        '총통화건수': 'total_call_count',
        '고객총대기시간(초)': 'total_wait_time',
        '평균상담사연결대기시간': 'avg_wait_time'
    }
    
    def __init__(self, db: Session):
        self.db = db
        self.status: Dict[str, Any] = {
            "status": "pending",
            "total_rows": 0,
            "loaded_rows": 0,
            "error_message": None,
            "started_at": None,
            "completed_at": None
        }
    
    def load_excel_to_db(self, file_path: Optional[str] = None, exclude_subtotal: bool = True) -> Dict[str, Any]:
        """
        엑셀 파일에서 데이터를 읽어 DB에 적재
        
        Args:
            file_path: 엑셀 파일 경로 (없으면 설정에서 가져옴)
            exclude_subtotal: 소계 데이터 제외 여부
            
        Returns:
            로드 상태 정보
        """
        if file_path is None:
            file_path = settings.EXCEL_FILE_PATH
        
        self.status["status"] = "loading"
        self.status["started_at"] = datetime.now()
        
        try:
            # 1. 엑셀 파일 읽기
            logger.info(f"엑셀 파일 로드 시작: {file_path}")
            df = pd.read_excel(file_path, engine='openpyxl')
            
            self.status["total_rows"] = len(df)
            logger.info(f"총 {len(df)}개 행 로드됨")
            
            # 2. 소계 데이터 제외 (선택적)
            if exclude_subtotal:
                df = df[df['소계구분'] == 0]
                logger.info(f"소계 제외 후 {len(df)}개 행")
            
            # 3. 컬럼명 변환
            df = df.rename(columns=self.COLUMN_MAPPING)
            
            # 4. 날짜 형식 변환 (YYYYMMDD int -> date)
            df['call_date'] = pd.to_datetime(df['call_date'].astype(str), format='%Y%m%d').dt.date
            
            # 5. 시간 컬럼 문자열 변환
            df['call_hour'] = df['call_hour'].astype(str)
            
            # 6. 결측값 처리
            df = df.fillna(0)
            
            # 7. 정수형 컬럼 변환
            int_columns = [
                'is_subtotal', 'agent_count', 'inbound_agent', 'outbound_agent',
                'manager_count', 'call_count', 'answered_count', 'missed_count',
                'outbound_call_count', 'total_call_count', 'total_wait_time', 'avg_wait_time'
            ]
            for col in int_columns:
                if col in df.columns:
                    df[col] = df[col].astype(int)
            
            # 8. 배치 INSERT (upsert)
            batch_size = 1000
            total_inserted = 0
            
            for i in range(0, len(df), batch_size):
                batch_df = df.iloc[i:i+batch_size]
                records = batch_df.to_dict('records')
                
                # MySQL INSERT ... ON DUPLICATE KEY UPDATE
                stmt = insert(CallStatistics).values(records)
                update_dict = {
                    col: stmt.inserted[col] 
                    for col in records[0].keys() 
                    if col not in ['call_date', 'call_hour']
                }
                stmt = stmt.on_duplicate_key_update(**update_dict)
                
                self.db.execute(stmt)
                self.db.commit()
                
                total_inserted += len(records)
                self.status["loaded_rows"] = total_inserted
                logger.info(f"진행률: {total_inserted}/{len(df)} ({total_inserted/len(df)*100:.1f}%)")
            
            self.status["status"] = "completed"
            self.status["completed_at"] = datetime.now()
            logger.info("데이터 로드 완료")
            
        except Exception as e:
            self.status["status"] = "failed"
            self.status["error_message"] = str(e)
            self.status["completed_at"] = datetime.now()
            logger.error(f"데이터 로드 실패: {e}")
            self.db.rollback()
            raise
        
        return self.status
    
    def get_status(self) -> Dict[str, Any]:
        """로드 상태 반환"""
        return self.status
    
    def get_data_summary(self) -> Dict[str, Any]:
        """DB에 저장된 데이터 요약 정보"""
        from sqlalchemy import func
        
        total_count = self.db.query(func.count(CallStatistics.id)).scalar()
        
        if total_count == 0:
            return {
                "total_records": 0,
                "date_range": None,
                "hours": []
            }
        
        min_date = self.db.query(func.min(CallStatistics.call_date)).scalar()
        max_date = self.db.query(func.max(CallStatistics.call_date)).scalar()
        
        hours = self.db.query(CallStatistics.call_hour).distinct().all()
        hours = sorted([h[0] for h in hours])
        
        return {
            "total_records": total_count,
            "date_range": {
                "start": str(min_date) if min_date else None,
                "end": str(max_date) if max_date else None
            },
            "hours": hours
        }
