# 모델 저장 디렉토리
이 폴더에 학습된 ML 모델이 저장됩니다.

## 모델 파일
- `call_count_model.joblib` - 호출 수 예측 모델
- `answered_count_model.joblib` - 응대 수 예측 모델
- `avg_wait_time_model.joblib` - 평균 대기시간 예측 모델
- `training_results.joblib` - 학습 결과 메타데이터

## 모델 학습
```bash
cd backend
python -m app.ml.trainer
```
