# inventory-service (Варіант 13 — Система обліку комп'ютерної техніки)

Навчальний Python-проєкт із src-layout для обліку комп'ютерної техніки підприємства.

## Структура проєкту
- `src/inventory_service/models.py` — модель даних `Device`
- `src/inventory_service/services.py` — бізнес-логіка обліку та аналітики
- `src/inventory_service/main.py` — точка входу (`if __name__ == "__main__":`)

## Запуск
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m inventory_service.main
```
