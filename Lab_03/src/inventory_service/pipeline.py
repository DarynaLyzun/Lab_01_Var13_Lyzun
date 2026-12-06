"""Потоковий конвеєр обробки даних комп'ютерної техніки."""

from collections import Counter
from collections.abc import Iterable, Iterator
import csv
from itertools import groupby, islice
from pathlib import Path


def stream_csv_records(filepath: str | Path) -> Iterator[dict[str, str]]:
    """Stage 1 (Source): ліниве зчитування CSV-файлу рядок за рядком."""
    with open(filepath, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        yield from reader


def validate_records(rows: Iterable[dict[str, str]]) -> Iterator[dict]:
    """Stage 2 (Validation): перевірка обов'язкових полів та коректності cost >= 0."""
    for row in rows:
        inv = (row.get("inventory_number") or "").strip()
        dev_type = (row.get("type") or "").strip()
        mfg = (row.get("manufacturer") or "").strip()
        model = (row.get("model") or "").strip()
        if not (inv and dev_type and mfg and model):
            continue
        try:
            cost = float(row["cost"])
        except (ValueError, TypeError, KeyError):
            continue
        if cost < 0:
            continue
        yield {
            "inventory_number": inv,
            "type": dev_type,
            "manufacturer": mfg,
            "model": model,
            "cost": cost,
        }


def filter_records(
    records: Iterable[dict],
    manufacturer: str | None = None,
    device_type: str | None = None,
) -> Iterator[dict]:
    """Stage 3 (Filtering): лінива фільтрація за виробником та типом."""
    for rec in records:
        if manufacturer and rec["manufacturer"].lower() != manufacturer.lower():
            continue
        if device_type and rec["type"].lower() != device_type.lower():
            continue
        yield rec


def transform_summary(records: Iterable[dict]) -> Iterator[str]:
    """Stage 4 (Transformation): генерація текстового представлення."""
    return (
        f"{r['inventory_number']}: {r['manufacturer']} {r['model']} ({r['cost']:.2f} грн)"
        for r in records
    )


def find_by_inventory_lazy(records: Iterable[dict], target_inv: str) -> dict | None:
    """Lazy-пошук першого збігу без матеріалізації всього потоку."""
    return next((r for r in records if r["inventory_number"] == target_inv), None)


def stream_statistics(records: Iterable[dict]) -> dict:
    """Stage 5 (Aggregation): однопрохідний розрахунок count, total, avg, max, counts."""
    count = 0
    total_cost = 0.0
    max_device = None
    by_manufacturer: Counter[str] = Counter()

    for rec in records:
        count += 1
        cost = rec["cost"]
        total_cost += cost
        if max_device is None or cost > max_device["cost"]:
            max_device = rec
        by_manufacturer[rec["manufacturer"]] += 1

    avg_cost = round(total_cost / count, 2) if count else 0.0
    return {
        "count": count,
        "total_cost": round(total_cost, 2),
        "avg_cost": avg_cost,
        "most_expensive": max_device,
        "by_manufacturer": dict(by_manufacturer),
    }


def group_counts_sorted(records: Iterable[dict]) -> dict[str, int]:
    """Використання itertools.groupby після сортування за типом."""
    sorted_recs = sorted(records, key=lambda r: r["type"])
    return {
        dev_type: sum(1 for _ in group)
        for dev_type, group in groupby(sorted_recs, key=lambda r: r["type"])
    }


def first_n_records(records: Iterable[dict], n: int) -> list[dict]:
    """Отримання перших N елементів через itertools.islice."""
    return list(islice(records, n))
