"""Повний бенчмарк на 120 000 пристроях."""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import csv
import json
from pathlib import Path
import tempfile
import time
import numpy as np

from inventory_service.analytics import (
    CachedInventoryStats,
    generate_dataset,
    numpy_analytics,
    sequential_analytics,
)
from inventory_service.parallel import parallel_analytics, threaded_csv_import
from inventory_service.profiling import profile_function


def run_benchmark() -> dict:
    devices = generate_dataset(120_000)
    costs_np = np.array([d["cost"] for d in devices], dtype=np.float64)
    types_np = np.array([d["type"] for d in devices])

    prof = profile_function(sequential_analytics, devices)
    seq_res = prof["result"]

    timings: dict[str, float] = {}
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
        assert abs(out[0] - seq_res[0]) < 1.0
        timings[label] = round(dt_ms, 2)

    base_t = timings["Sequential"]
    speedups = {k: round(base_t / v, 2) if v > 0 else 0.0 for k, v in timings.items()}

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

    cache_svc = CachedInventoryStats(devices[:1000])
    s1, hit1 = cache_svc.get_manufacturer_stats("Dell")
    s2, hit2 = cache_svc.get_manufacturer_stats("Dell")
    cache_svc.update_device_cost(devices[0]["inventory_number"], 250000.0)
    s3, hit3 = cache_svc.get_manufacturer_stats("Dell")

    return {
        "dataset_size": len(devices),
        "timings_ms": timings,
        "speedups": speedups,
        "peak_memory_kb": prof["peak_kb"],
        "cprofile": prof["cprofile"],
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
    print(json.dumps(run_benchmark(), ensure_ascii=False, indent=2))
