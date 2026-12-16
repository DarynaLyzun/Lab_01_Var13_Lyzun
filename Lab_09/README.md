# Lab 09 — Паралельність, багатопроцесність та оптимізація (Варіант 13)

Проєкт `inventory-service` («Система обліку комп'ютерної техніки») розширено модулями профілювання (`timeit`, `time.perf_counter`, `cProfile`, `tracemalloc`), паралельного й багатопроцесного оброблення (`threading.Thread` + `Lock`, `multiprocessing.Process`, `ThreadPoolExecutor`, `ProcessPoolExecutor`), векторизації на базі `NumPy` та кешування (`@lru_cache` з явною інвалідацією після додавання, видалення або зміни вартості пристрою).

## Структура проєкту
- `src/inventory_service/analytics.py` — генерація великого датасету (100 000+ записів), baseline, NumPy-аналітика, `CachedInventoryStats` (`@lru_cache`)
- `src/inventory_service/parallel.py` — `ThreadPoolExecutor`, `ProcessPoolExecutor`, `threading.Thread` + `Lock`, `multiprocessing.Process`
- `src/inventory_service/profiling.py` — `benchmark_timeit`, `profile_function` (`cProfile`, `tracemalloc`, `perf_counter`)
- `benchmarks/benchmark.py` — порівняння 3 розмірів датасету (`10 000`, `50 000`, `100 000`) та 3 конфігурацій workers (`1`, `2`, `4`)
- `tests/` — модульні та інтеграційні тести (`test_api.py`, `test_parallel.py`, `test_repositories.py`, `test_services.py`)

## Запуск
```bash
python -m inventory_service.main
python benchmarks/benchmark.py
pytest -v
```
