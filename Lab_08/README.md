# Lab 08 — Мережеве та асинхронне програмування. REST API (Варіант 13)

REST API на FastAPI поверх SQLite persistence layer (`database.py`, `repositories.py`) з валідацією Pydantic (`schemas.py`), endpoints `/devices`, `/manufacturers/{id}/devices`, `/devices/statistics` та асинхронним клієнтом HTTPX (`async_client.py`: `Task`, `gather`, `Semaphore`, `timeout`, `retry`).

## Запуск
```bash
uvicorn inventory_service.api:app --reload
pytest -v
```
