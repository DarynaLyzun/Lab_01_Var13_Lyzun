"""Базова, NumPy-векторизована аналітика та кешування (@lru_cache + інвалідація)."""

from functools import lru_cache
import random
import numpy as np


def generate_dataset(count: int = 100_000, seed: int = 42) -> list[dict]:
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
    """Кешування статистики за виробником на базі @lru_cache з інвалідацією."""

    def __init__(self, devices: list[dict]) -> None:
        self._devices = devices
        self._version = 0

        @lru_cache(maxsize=64)
        def _compute_cached(version: int, key: str) -> dict:
            _ = version
            filtered = [d["cost"] for d in self._devices if d["manufacturer"].lower() == key]
            return {
                "count": len(filtered),
                "total": round(sum(filtered), 2),
                "avg": round(sum(filtered) / len(filtered), 2) if filtered else 0.0,
            }

        self._compute_cached = _compute_cached

    def get_manufacturer_stats(self, manufacturer: str) -> tuple[dict, bool]:
        key = manufacturer.lower()
        before_hits = self._compute_cached.cache_info().hits
        res = self._compute_cached(self._version, key)
        after_hits = self._compute_cached.cache_info().hits
        return res, after_hits > before_hits

    def invalidate_cache(self) -> None:
        self._version += 1
        self._compute_cached.cache_clear()

    def add_device(self, device: dict) -> None:
        self._devices.append(device)
        self.invalidate_cache()

    def update_device_cost(self, inventory_number: str, new_cost: float) -> bool:
        for d in self._devices:
            if d["inventory_number"] == inventory_number:
                d["cost"] = new_cost
                self.invalidate_cache()
                return True
        return False

    def delete_device(self, inventory_number: str) -> bool:
        for idx, d in enumerate(self._devices):
            if d["inventory_number"] == inventory_number:
                del self._devices[idx]
                self.invalidate_cache()
                return True
        return False
