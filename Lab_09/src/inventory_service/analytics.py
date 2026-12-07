"""Базова та NumPy-векторизована аналітика + кешування з інвалідацією."""

import random
import numpy as np


def generate_dataset(count: int = 120_000, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    mfgs = ["Dell", "Lenovo", "HP", "Apple", "HPE"]
    types = ["Laptop", "Monitor", "Printer", "Workstation", "Server"]
    return [
        {
            "inventory_number": f"INV-{i:06d}",
            "type": types[i % len(types)],
            "manufacturer": mfgs[i % len(mfgs)],
            "model": f"Model-{i % 50}",
            "cost": round(rng.uniform(8000.0, 180000.0), 2),
        }
        for i in range(count)
    ]


def find_by_inventory_number(devices: list[dict], inventory_number: str) -> dict | None:
    return next((d for d in devices if d["inventory_number"] == inventory_number), None)


def filter_by_manufacturer(devices: list[dict], manufacturer: str) -> list[dict]:
    target = manufacturer.strip().lower()
    return [d for d in devices if d["manufacturer"].lower() == target]


def sequential_analytics(devices: list[dict]) -> tuple[float, float, float, dict[str, int]]:
    total = 0.0
    max_c = 0.0
    by_type: dict[str, int] = {}
    for d in devices:
        c = d["cost"]
        adj = (c * 0.85) + (c * 0.15)
        total += adj
        if adj > max_c:
            max_c = adj
        t = d["type"]
        by_type[t] = by_type.get(t, 0) + 1
    avg = total / len(devices) if devices else 0.0
    return round(total, 2), round(avg, 2), round(max_c, 2), by_type


def numpy_analytics(costs: np.ndarray, types: np.ndarray) -> tuple[float, float, float, dict[str, int]]:
    adj = (costs * 0.85) + (costs * 0.15)
    total = float(np.sum(adj))
    avg = float(np.mean(adj))
    max_c = float(np.max(adj))
    uniq, counts = np.unique(types, return_counts=True)
    by_type = {str(k): int(v) for k, v in zip(uniq, counts)}
    return round(total, 2), round(avg, 2), round(max_c, 2), by_type


class CachedInventoryStats:
    """Кешування статистики за виробником із явною інвалідацією."""

    def __init__(self, devices: list[dict]) -> None:
        self._devices = devices
        self._cache: dict[str, dict] = {}

    def get_manufacturer_stats(self, manufacturer: str) -> tuple[dict, bool]:
        key = manufacturer.lower()
        if key in self._cache:
            return self._cache[key], True
        filtered = [d["cost"] for d in self._devices if d["manufacturer"].lower() == key]
        res = {
            "count": len(filtered),
            "total": round(sum(filtered), 2),
            "avg": round(sum(filtered) / len(filtered), 2) if filtered else 0.0,
        }
        self._cache[key] = res
        return res, False

    def add_device(self, device: dict) -> None:
        self._devices.append(device)
        self._cache.pop(device["manufacturer"].lower(), None)

    def update_device_cost(self, inventory_number: str, new_cost: float) -> bool:
        for d in self._devices:
            if d["inventory_number"] == inventory_number:
                d["cost"] = new_cost
                self._cache.pop(d["manufacturer"].lower(), None)
                return True
        return False

    def delete_device(self, inventory_number: str) -> bool:
        for idx, d in enumerate(self._devices):
            if d["inventory_number"] == inventory_number:
                mfg = d["manufacturer"].lower()
                del self._devices[idx]
                self._cache.pop(mfg, None)
                return True
        return False
