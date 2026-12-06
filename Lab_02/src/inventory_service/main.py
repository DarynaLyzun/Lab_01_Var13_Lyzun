"""Демонстрація роботи ЛР №2 (Варіант 13)."""

from inventory_service.analytics import (
    benchmark_indexed,
    benchmark_linear,
    build_inventory_index,
    calculate_total_and_average,
    count_by_type,
    extract_unique_manufacturers,
    filter_devices,
    find_most_expensive,
    group_by_manufacturer,
)
from inventory_service.data import INITIAL_DEVICES


def main() -> None:
    index = build_inventory_index(INITIAL_DEVICES)
    manufacturers = extract_unique_manufacturers(INITIAL_DEVICES)
    by_type = count_by_type(INITIAL_DEVICES)
    grouped = group_by_manufacturer(INITIAL_DEVICES)
    total, avg = calculate_total_and_average(INITIAL_DEVICES)
    top = find_most_expensive(INITIAL_DEVICES)

    print("=== ЛР №2: Структури даних та функціональна декомпозиція (Варіант 13) ===")
    print(f"Унікальні виробники (set): {sorted(manufacturers)}")
    print(f"Кількість за типом (Counter): {dict(by_type)}")
    print(f"Пристроїв Dell (defaultdict): {len(grouped.get('Dell', []))}")
    print(f"Загальна вартість: {total:.2f} грн | Середня: {avg:.2f} грн")
    if top:
        print(f"Найдорожчий (lambda): {top['inventory_number']} {top['model']} — {top['cost']:.2f} грн")

    filtered = filter_devices(INITIAL_DEVICES, "Laptop", "Workstation", min_cost=60000.0)
    print(f"Фільтр (*args, **kwargs, closure): {[d['inventory_number'] for d in filtered]}")

    # Benchmark O(n) vs O(1) на 10 000 записах і 1 000 пошуках
    large_list = [
        {"inventory_number": f"INV-{i:05d}", "type": "Laptop", "manufacturer": "Dell", "model": "M", "cost": float(i)}
        for i in range(10_000)
    ]
    large_index = build_inventory_index(large_list)
    targets = [f"INV-{i:05d}" for i in range(0, 10_000, 10)]

    hits_lin = benchmark_linear(large_list, targets)
    t_lin = benchmark_linear.last_elapsed_ms
    hits_idx = benchmark_indexed(large_index, targets)
    t_idx = benchmark_indexed.last_elapsed_ms
    speedup = t_lin / t_idx if t_idx > 0 else 0.0
    print(f"Benchmark (10 000 записів, 1 000 пошуків):")
    print(f"  Linear O(n): {t_lin:.3f} ms (знайдено {hits_lin})")
    print(f"  Dict O(1):   {t_idx:.3f} ms (знайдено {hits_idx})")
    print(f"  Прискорення: {speedup:.1f}x")


if __name__ == "__main__":
    main()
