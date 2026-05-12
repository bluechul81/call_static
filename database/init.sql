-- =============================================
-- 콜센터 콜량 예측 시스템 - 데이터베이스 초기화 스크립트
-- =============================================

-- 데이터베이스 생성
CREATE DATABASE IF NOT EXISTS call_center_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE call_center_db;

-- =============================================
-- 1. 콜 통계 테이블
-- =============================================
CREATE TABLE IF NOT EXISTS call_statistics (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    call_date DATE NOT NULL COMMENT '콜 일자',
    call_hour VARCHAR(10) NOT NULL COMMENT '시간대 (0900~1700)',
    is_subtotal TINYINT DEFAULT 0 COMMENT '소계 여부 (0=시간별, 1=소계)',
    
    -- 상담사 관련
    agent_count INT DEFAULT 0 COMMENT '상담사 수',
    inbound_agent INT DEFAULT 0 COMMENT '인바운드 상담사 수',
    outbound_agent INT DEFAULT 0 COMMENT '아웃바운드 상담사 수',
    manager_count INT DEFAULT 0 COMMENT '관리자 수',
    
    -- 콜 관련
    call_count INT DEFAULT 0 COMMENT '상담사 호출 건수',
    answered_count INT DEFAULT 0 COMMENT '상담사 응대 건수',
    missed_count INT DEFAULT 0 COMMENT '미연결 건수',
    outbound_call_count INT DEFAULT 0 COMMENT '아웃바운드 콜 수',
    total_call_count INT DEFAULT 0 COMMENT '총 통화 건수',
    
    -- 대기시간 관련
    total_wait_time INT DEFAULT 0 COMMENT '고객 총 대기시간(초)',
    avg_wait_time INT DEFAULT 0 COMMENT '평균 상담사 연결 대기시간(초)',
    
    -- 타임스탬프
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '생성일시',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '수정일시',
    
    -- 인덱스
    INDEX idx_call_date (call_date),
    INDEX idx_call_hour (call_hour),
    INDEX idx_date_hour (call_date, call_hour),
    
    -- 유니크 제약 (같은 날짜/시간 중복 방지)
    UNIQUE KEY uk_date_hour_subtotal (call_date, call_hour, is_subtotal)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='콜 통계 데이터';


-- =============================================
-- 2. 예측 결과 테이블 (캐싱용)
-- =============================================
CREATE TABLE IF NOT EXISTS prediction_results (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    prediction_date DATE NOT NULL COMMENT '예측 일자',
    prediction_hour VARCHAR(10) NOT NULL COMMENT '예측 시간대',
    
    -- 예측 값
    predicted_agent_count INT DEFAULT 0 COMMENT '필요 상담사 수',
    predicted_call_count INT DEFAULT 0 COMMENT '예측 호출 수',
    predicted_answered_count INT DEFAULT 0 COMMENT '예측 응대 수',
    predicted_avg_wait_time INT DEFAULT 0 COMMENT '예측 평균 대기시간(초)',
    
    -- 모델 정보
    model_version VARCHAR(50) COMMENT '모델 버전',
    
    -- 타임스탬프
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '생성일시',
    
    -- 인덱스
    INDEX idx_pred_date (prediction_date),
    INDEX idx_pred_date_hour (prediction_date, prediction_hour)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
COMMENT='예측 결과 캐시';


-- =============================================
-- 3. 데이터 확인 쿼리
-- =============================================

-- 전체 레코드 수 확인
-- SELECT COUNT(*) as total_records FROM call_statistics WHERE is_subtotal = 0;

-- 날짜 범위 확인
-- SELECT MIN(call_date) as start_date, MAX(call_date) as end_date FROM call_statistics;

-- 시간대별 평균 콜량
-- SELECT 
--     call_hour,
--     ROUND(AVG(call_count), 0) as avg_calls,
--     ROUND(AVG(answered_count), 0) as avg_answered,
--     ROUND(AVG(agent_count), 0) as avg_agents
-- FROM call_statistics 
-- WHERE is_subtotal = 0 AND call_count > 0
-- GROUP BY call_hour
-- ORDER BY call_hour;

-- 요일별 평균 콜량
-- SELECT 
--     DAYOFWEEK(call_date) as day_of_week,
--     ROUND(AVG(call_count), 0) as avg_calls
-- FROM call_statistics 
-- WHERE is_subtotal = 0 AND call_count > 0
-- GROUP BY DAYOFWEEK(call_date)
-- ORDER BY day_of_week;
