"""Демонстрація роботи ЛР №3 та порівняння Eager vs Lazy."""

import csv
from pathlib import Path
import tempfile
import time
import tracemalloc

from src.inventory_service.iterators import DeviceBatchIterator
from src.inventory_service.pipeline import (
    filter_records,
    find_by_inventory_lazy,
    first_n_records,
    group_counts_sorted,
    stream_csv_records,
    stream_statistics,
    transform_summary,
    validate_records,
)


def eager_total_cost(filepath: Path) -> float:
    with open(filepath, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    valid = [float(r["cost"]) for r in rows if r["inventory_number"] and float(r["cost"]) >= 0]
    return sum(valid)


def lazy_total_cost(filepath: Path) -> float:
    stream = validate_records(stream_csv_records(filepath))
    return sum(r["cost"] for r in stream)


def main() -> None:
    csv_path = Path("data/devices.csv")
    print("=== ЛР №3: Потокова обробка обліку комп'ютерної техніки (Варіант 13) ===")

    valid_stream = validate_records(stream_csv_records(csv_path))
    stats = stream_statistics(valid_stream)
    print(f"Валідних записів: {stats['count']}")
    print(f"Загальна вартість: {stats['total_cost']:.2f} грн | Середня: {stats['avg_cost']:.2f} грн")
    print(f"Найдорожчий пристрій: {stats['most_expensive']['model']} ({stats['most_expensive']['cost']:.2f} грн)")
    print(f"За виробниками: {stats['by_manufacturer']}")

    dell_stream = filter_records(validate_records(stream_csv_records(csv_path)), manufacturer="Dell")
    print("Трансформовані Dell (generator expression):")
    for line in transform_summary(dell_stream):
        print(f"  {line}")

    found = find_by_inventory_lazy(validate_records(stream_csv_records(csv_path)), "INV-2004")
    print(f"Lazy-пошук INV-2004: {found['model'] if found else None}")

    batches = list(DeviceBatchIterator(validate_records(stream_csv_records(csv_path)), batch_size=3))
    print(f"Batch processing (batch_size=3): {[len(b) for b in batches]} записів у батчах")

    by_type = group_counts_sorted(validate_records(stream_csv_records(csv_path)))
    print(f"Групування за типом (itertools.groupby): {by_type}")

    top2 = first_n_records(validate_records(stream_csv_records(csv_path)), 2)
    print(f"Перші 2 (islice): {[r['inventory_number'] for r in top2]}")

    # Benchmark Eager vs Lazy на 50 000 рядках
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="") as tmp:
        tmp_path = Path(tmp.name)
        writer = csv.writer(tmp)
        writer.writerow(["inventory_number", "type", "manufacturer", "model", "cost"])
        for i in range(50_000):
            writer.writerow([f"INV-{i:06d}", "Laptop", "Dell", "Latitude", f"{35000 + (i % 500):.2f}"])

    try:
        tracemalloc.start()
        t0 = time.perf_counter()
        e_sum = eager_total_cost(tmp_path)
        t_eager = (time.perf_counter() - t0) * 1000
        _, peak_eager = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        tracemalloc.start()
        t0 = time.perf_counter()
        l_sum = lazy_total_cost(tmp_path)
        t_lazy = (time.perf_counter() - t0) * 1000
        _, peak_lazy = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        print(f"Benchmark 50 000 записів:")
        print(f"  Eager: сума={e_sum:.2f}, час={t_eager:.2f} ms, peak RAM={peak_eager/1024:.1f} KB")
        print(f"  Lazy:  сума={l_sum:.2f}, час={t_lazy:.2f} ms, peak RAM={peak_lazy/1024:.1f} KB")
    finally:
        tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
