# 콜센터 콜량 예측 시스템

콜센터의 과거 콜량 데이터를 기반으로 미래 콜량을 예측하는 웹 기반 시스템입니다.

## 📋 주요 기능

- **과거 데이터 조회**: 2022~2025년 시간별 콜량 데이터 조회
- **미래 콜량 예측**: ML 모델 기반 콜량/상담사 수 예측
- **시각화 대시보드**: Chart.js 기반 데이터 시각화
- **예측 비교**: 과거 데이터와 예측 데이터 비교 분석

## 🛠 기술 스택

### 백엔드
- Python 3.10+
- FastAPI
- SQLAlchemy
- MariaDB
- scikit-learn (예측 모델)

### 프론트엔드
- React.js 18
- Chart.js
- Tailwind CSS
- Axios

## 📁 프로젝트 구조

```
call_static/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI 앱
│   │   ├── config.py        # 환경 설정
│   │   ├── database.py      # DB 연결
│   │   ├── models/          # SQLAlchemy 모델
│   │   ├── schemas/         # Pydantic 스키마
│   │   ├── routers/         # API 라우터
│   │   ├── services/        # 비즈니스 로직
│   │   └── ml/              # ML 모델
│   ├── models/              # 학습된 모델 저장
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── src/
│   │   ├── pages/           # 페이지 컴포넌트
│   │   ├── components/      # UI 컴포넌트
│   │   └── services/        # API 서비스
│   └── package.json
├── 콜통계_필드제거.xlsx      # 원본 데이터
└── README.md
```

## 🚀 설치 및 실행

### 1. 사전 요구사항

- Python 3.10 이상
- Node.js 18 이상
- MariaDB 10.5 이상

### 2. 데이터베이스 설정

```sql
-- MariaDB 접속 후 실행
CREATE DATABASE call_center_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. 백엔드 설정

```bash
cd backend

# 가상환경 생성 (선택)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경 변수 설정
cp .env.example .env
# .env 파일에서 DB_PASSWORD 등 수정

# 서버 실행
python run.py
```

### 4. 데이터 로드

백엔드 서버 실행 후:

```bash
# API로 데이터 로드 (브라우저 또는 curl)
curl -X POST "http://localhost:8000/api/data/load"

# 또는 Swagger UI 사용
# http://localhost:8000/docs 접속 후 /api/data/load 실행
```

### 5. 모델 학습

```bash
cd backend
python -m app.ml.trainer
```

### 6. 프론트엔드 설정

```bash
cd frontend

# 의존성 설치
npm install

# 환경 변수 설정
cp .env.example .env

# 개발 서버 실행
npm start
```

## 🔗 API 엔드포인트

### 통계 데이터

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/statistics/daily/{date}` | 일별 시간별 데이터 |
| GET | `/api/statistics/hourly` | 특정 시간 데이터 |
| GET | `/api/statistics/range` | 기간별 데이터 |
| GET | `/api/statistics/summary` | 전체 요약 |

### 예측 데이터

| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/prediction/daily/{date}` | 일별 예측 데이터 |
| GET | `/api/prediction/hourly` | 특정 시간 예측 |
| GET | `/api/prediction/compare` | 과거 데이터 비교 |

### 데이터 관리

| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/data/load` | 엑셀 데이터 로드 |
| GET | `/api/data/status` | 로드 상태 확인 |
| GET | `/api/data/query` | 통합 조회 (자동 판단) |

## 📊 데이터 구조

### 원본 엑셀 (콜통계_필드제거.xlsx)

| 컬럼 | 설명 |
|------|------|
| 시간 | 시간대 (0900~1700) |
| 일자 | YYYYMMDD 형식 |
| 상담사수 | 전체 상담사 수 |
| 상담사호출건 | 호출 건수 |
| 상담사응대건 | 응대 건수 |
| 평균상담사연결대기시간 | 평균 대기시간(초) |

### 데이터 범위

- 기간: 2022-01-01 ~ 2025-12-31 (4년)
- 시간대: 09:00 ~ 17:00 (9개 시간)
- 총 레코드: 약 13,000건

## 🔮 예측 모델

- **알고리즘**: Random Forest Regressor
- **특성**: 시간, 요일, 월, 주말/공휴일 여부
- **예측 대상**:
  - 호출 건수
  - 응대 건수
  - 평균 대기시간
  - 필요 상담사 수

## 📝 조회 결과 구분

- **2025-12-31 이전**: 과거 데이터 (DB 조회)
- **2026-01-01 이후**: 예측 데이터 (ML 모델)

## 🐛 트러블슈팅

### DB 연결 오류
```
# .env 파일의 DB 설정 확인
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=call_center_db
```

### CORS 오류
- 백엔드 `main.py`의 CORS 설정 확인
- 프론트엔드 URL이 `allow_origins`에 포함되어 있는지 확인

### 모델 파일 없음
```bash
# 모델 학습 실행
cd backend
python -m app.ml.trainer
```

## 📄 라이선스

MIT License
