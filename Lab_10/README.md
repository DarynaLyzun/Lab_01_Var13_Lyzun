# inventory-service (Production, Варіант 13)

Фінальний production-орієнтований сервіс обліку комп'ютерної техніки (SQLite persistence + FastAPI REST API + NumPy-аналітика).

## Конфігурація (.env)
Змінні середовища: `DATABASE_URL`, `APP_ENV`, `LOG_LEVEL` (див. `.env.example`, без секретів у коді).

## Endpoints
- `GET /health`
- `GET /devices`, `POST /devices`, `PATCH /devices/{id}`, `DELETE /devices/{id}`
- `GET /manufacturers`, `GET /manufacturers/{id}/devices`
- `GET /statistics`

## Локальний запуск, тести та Docker
```bash
pip install -e ".[dev]"
pytest -v
uvicorn inventory_service.api:app --reload
python -m build
docker build -t inventory-service:1.0.0 .
docker run -d -p 8000:8000 --env-file .env -v $(pwd)/data:/app/data inventory-service:1.0.0
```
