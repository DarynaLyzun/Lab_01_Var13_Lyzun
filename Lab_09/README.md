# Lab 09 — Паралельність, багатопроцесність та оптимізація (Варіант 13)

Профілювання (`time.perf_counter`, `cProfile`, `tracemalloc`) на 120 000 пристроях, порівняння `Sequential`, `ThreadPoolExecutor`, `ProcessPoolExecutor`, `NumPy` та кешування статистики з інвалідацією.

## Запуск
```bash
python -m inventory_service.main
python benchmarks/benchmark.py
pytest -v
```
