"""Функціональна декомпозиція та аналіз структур даних."""

from collections import Counter, defaultdict
from typing import Any

from inventory_service.decorators import make_cost_threshold_filter, measure_time


def build_inventory_index(devices: list[dict]) -> dict[str, dict]:
    """Dict comprehension: індекс для пошуку за O(1) за інвентарним номером."""
    return {d["inventory_number"]: d for d in devices}


def find_linear(devices: list[dict], inventory_number: str) -> dict | None:
    """Лінійний пошук у списку — O(n)."""
    for d in devices:
        if d["inventory_number"] == inventory_number:
            return d
    return None


def find_indexed(index: dict[str, dict], inventory_number: str) -> dict | None:
    """Пошук у словнику за ключем — O(1)."""
    return index.get(inventory_number)


def extract_unique_manufacturers(devices: list[dict]) -> set[str]:
    """Set comprehension: унікальні виробники."""
    return {d["manufacturer"] for d in devices}


def group_by_manufacturer(devices: list[dict]) -> dict[str, list[dict]]:
    """Групування пристроїв за виробником через defaultdict."""
    grouped: dict[str, list[dict]] = defaultdict(list)
    for d in devices:
        grouped[d["manufacturer"]].append(d)
    return dict(grouped)


def count_by_type(devices: list[dict]) -> Counter:
    """Підрахунок кількості пристроїв кожного типу через Counter."""
    return Counter(d["type"] for d in devices)


def calculate_total_and_average(devices: list[dict]) -> tuple[float, float]:
    """Generator expression без створення проміжного списку."""
    if not devices:
        return 0.0, 0.0
    total = sum(d["cost"] for d in devices)
    return round(total, 2), round(total / len(devices), 2)


def find_most_expensive(devices: list[dict]) -> dict | None:
    """Пошук найдорожчого пристрою з використанням lambda."""
    return max(devices, key=lambda d: d["cost"]) if devices else None


def filter_devices(devices: list[dict], *types: str, **criteria: Any) -> list[dict]:
    """Гнучка фільтрація із використанням *args (дозволені типи) та **kwargs (min_cost, manufacturer)."""
    allowed_types = {t.lower() for t in types}
    min_cost = criteria.get("min_cost", 0.0)
    manufacturer = criteria.get("manufacturer")
    cost_pred = make_cost_threshold_filter(min_cost)

    return [
        d
        for d in devices
        if (not allowed_types or d["type"].lower() in allowed_types)
        and (manufacturer is None or d["manufacturer"].lower() == manufacturer.lower())
        and cost_pred(d)
    ]


@measure_time
def benchmark_linear(devices: list[dict], targets: list[str]) -> int:
    hits = 0
    for t in targets:
        if find_linear(devices, t) is not None:
            hits += 1
    return hits


@measure_time
def benchmark_indexed(index: dict[str, dict], targets: list[str]) -> int:
    hits = 0
    for t in targets:
        if find_indexed(index, t) is not None:
            hits += 1
    return hits
