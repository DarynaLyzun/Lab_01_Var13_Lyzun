"""Бенчмарки, профілювання (cProfile, tracemalloc), паралелізм та кешування."""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from collections import Counter
import cProfile
import csv
import io
from pathlib import Path
import pstats
import random
import tempfile
import threading
import time
import tracemalloc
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


def sequential_analytics(devices: list[dict]) -> tuple[float, float, float, dict[str, int]]:
    total = 0.0
    max_c = 0.0
    by_type: dict[str, int] = {}
    for d in devices:
        c = d["cost"]
        # додаткове CPU-обчислення (амортизаційна оцінка) для реалістичного CPU-bound тесту
        adj = (c * 0.85) + (c * 0.15)
        total += adj
        if adj > max_c:
            max_c = adj
        t = d["type"]
        by_type[t] = by_type.get(t, 0) + 1
    avg = total / len(devices) if devices else 0.0
    return round(total, 2), round(avg, 2), round(max_c, 2), by_type


def _chunk_analytics(chunk: list[dict]) -> tuple[float, float, int, dict[str, int]]:
    total = 0.0
    max_c = 0.0
    by_type: dict[str, int] = {}
    for d in chunk:
        c = d["cost"]
        adj = (c * 0.85) + (c * 0.15)
        total += adj
        if adj > max_c:
            max_c = adj
        t = d["type"]
        by_type[t] = by_type.get(t, 0) + 1
    return total, max_c, len(chunk), by_type


def parallel_analytics(devices: list[dict], executor_cls, workers: int = 4) -> tuple[float, float, float, dict[str, int]]:
    chunk_size = max(1, len(devices) // workers)
    chunks = [devices[i : i + chunk_size] for i in range(0, len(devices), chunk_size)]
    with executor_cls(max_workers=workers) as ex:
        partials = list(ex.map(_chunk_analytics, chunks))
    total = sum(p[0] for p in partials)
    max_c = max(p[1] for p in partials)
    cnt = sum(p[2] for p in partials)
    merged_types: Counter[str] = Counter()
    for p in partials:
        merged_types.update(p[3])
    return round(total, 2), round(total / cnt, 2), round(max_c, 2), dict(merged_types)


def numpy_analytics(costs: np.ndarray, types: np.ndarray) -> tuple[float, float, float, dict[str, int]]:
    adj = (costs * 0.85) + (costs * 0.15)
    total = float(np.sum(adj))
    avg = float(np.mean(adj))
    max_c = float(np.max(adj))
    uniq, counts = np.unique(types, return_counts=True)
    by_type = {str(k): int(v) for k, v in zip(uniq, counts)}
    return round(total, 2), round(avg, 2), round(max_c, 2), by_type


class CachedInventoryStats:
    """Кешування статистики за виробником/типом із явною інвалідацією."""

    def __init__(self, devices: list[dict]) -> None:
        self._devices = devices
        self._cache: dict[str, dict] = {}

    def get_manufacturer_stats(self, manufacturer: str) -> tuple[dict, bool]:
        key = manufacturer.lower()
        if key in self._cache:
            return self._cache[key], True  # cache hit
        filtered = [d["cost"] for d in self._devices if d["manufacturer"].lower() == key]
        res = {
            "count": len(filtered),
            "total": round(sum(filtered), 2),
            "avg": round(sum(filtered) / len(filtered), 2) if filtered else 0.0,
        }
        self._cache[key] = res
        return res, False  # cache miss

    def update_device_cost(self, inventory_number: str, new_cost: float) -> None:
        for d in self._devices:
            if d["inventory_number"] == inventory_number:
                d["cost"] = new_cost
                self._cache.pop(d["manufacturer"].lower(), None)
                break


def threaded_csv_import(file_paths: list[Path]) -> int:
    """ThreadPoolExecutor + Lock для паралельного I/O-імпорту кількох CSV-файлів."""
    lock = threading.Lock()
    total_rows = 0

    def _read_one(p: Path) -> int:
        with p.open("r", encoding="utf-8") as f:
            return sum(1 for _ in csv.DictReader(f))

    with ThreadPoolExecutor(max_workers=4) as ex:
        for cnt in ex.map(_read_one, file_paths):
            with lock:
                total_rows += cnt
    return total_rows


def run_all() -> dict:
    devices = generate_dataset(120_000)
    costs_np = np.array([d["cost"] for d in devices], dtype=np.float64)
    types_np = np.array([d["type"] for d in devices])

    # cProfile на sequential
    pr = cProfile.Profile()
    pr.enable()
    seq_res = sequential_analytics(devices)
    pr.disable()
    sio = io.StringIO()
    pstats.Stats(pr, stream=sio).sort_stats("tottime").print_stats(5)
    cprofile_top = sio.getvalue().strip()

    # tracemalloc
    tracemalloc.start()
    _ = sequential_analytics(devices)
    _, peak_seq = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    timings = {}
    for label, fn in [
        ("Sequential", lambda: sequential_analytics(devices)),
        ("ThreadPool (4w)", lambda: parallel_analytics(devices, ThreadPoolExecutor, 4)),
        ("ProcessPool (2w)", lambda: parallel_analytics(devices, ProcessPoolExecutor, 2)),
        ("ProcessPool (4w)", lambda: parallel_analytics(devices, ProcessPoolExecutor, 4)),
        ("NumPy", lambda: numpy_analytics(costs_np, types_np)),
    ]:
        t0 = time.perf_counter()
        out = fn()
        dt_ms = (time.perf_counter() - t0) * 1000
        assert abs(out[0] - seq_res[0]) < 1.0, f"Mismatch in {label}"
        timings[label] = round(dt_ms, 2)

    base_t = timings["Sequential"]
    speedups = {k: round(base_t / v, 2) if v > 0 else 0.0 for k, v in timings.items()}

    # Threaded CSV import demo
    with tempfile.TemporaryDirectory() as td:
        paths = []
        for idx in range(4):
            p = Path(td) / f"part_{idx}.csv"
            with p.open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["inventory_number", "cost"])
                for r in range(2500):
                    w.writerow([f"INV-{idx}-{r}", "15000"])
            paths.append(p)
        imported = threaded_csv_import(paths)

    # Cache + invalidation demo
    cache_svc = CachedInventoryStats(devices[:1000])
    s1, hit1 = cache_svc.get_manufacturer_stats("Dell")
    s2, hit2 = cache_svc.get_manufacturer_stats("Dell")
    cache_svc.update_device_cost(devices[0]["inventory_number"], 250000.0)
    s3, hit3 = cache_svc.get_manufacturer_stats("Dell")

    return {
        "dataset_size": len(devices),
        "timings_ms": timings,
        "speedups": speedups,
        "peak_memory_kb": round(peak_seq / 1024, 2),
        "cprofile": cprofile_top,
        "threaded_csv_rows": imported,
        "cache_demo": {
            "first_hit": hit1,
            "second_hit": hit2,
            "after_invalidation_hit": hit3,
            "total_before": s1["total"],
            "total_after": s3["total"],
        },
    }


if __name__ == "__main__":
    print(run_all())
