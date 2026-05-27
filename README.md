# KFB Risk Agent v2

## 실행
1. `.env.example`을 `.env`로 복사
2. `pip install -r requirements.txt`
3. LM Studio에서 `gemma-4-e4b` 실행
4. `uvicorn app.main:app --reload`

## API
- GET `/health`
- POST `/tasks/discover`
- POST `/tasks/run-pipeline`