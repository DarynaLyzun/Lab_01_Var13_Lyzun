# inventory-service (Production, Варіант 13)

Фінальний production-орієнтований сервіс обліку комп'ютерної техніки, що об'єднує SQLite persistence (Lab 07), FastAPI REST API (Lab 08) та NumPy/кешовану аналітику (Lab 09).

## Конфігурація (.env)
Змінні середовища: `DATABASE_URL`, `APP_ENV`, `LOG_LEVEL` (див. `.env.example`).

## Endpoints
- `GET /health`
- `GET /devices`, `POST /devices`, `PATCH /devices/{id}`, `DELETE /devices/{id}`
- `GET /manufacturers`, `GET /manufacturers/{id}/devices`
- `GET /statistics`

## Локальний запуск та Docker
```bash
uvicorn inventory_service.api:app --reload
docker build -t inventory-service:1.0.0 .
docker run -d -p 8000:8000 --env-file .env -v $(pwd)/data:/app/data inventory-service:1.0.0
```
