"""Повний бенчмарк: 3 розміри датасету (10k, 50k, 100k) і 3 конфігурації workers (1, 2, 4)."""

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
from inventory_service.profiling import benchmark_timeit, profile_function


def run_benchmark() -> dict:
    sizes = [10_000, 50_000, 100_000]
    size_results: list[dict] = []

    for sz in sizes:
        devices = generate_dataset(sz)
        costs_np = np.array([d["cost"] for d in devices], dtype=np.float64)
        types_np = np.array([d["type"] for d in devices])

        seq_ms = benchmark_timeit(sequential_analytics, devices, repeats=2)
        thr_ms = benchmark_timeit(parallel_analytics, devices, ThreadPoolExecutor, 4, repeats=2)
        proc_ms = benchmark_timeit(parallel_analytics, devices, ProcessPoolExecutor, 4, repeats=1)
        np_ms = benchmark_timeit(numpy_analytics, costs_np, types_np, repeats=2)

        size_results.append(
            {
                "size": sz,
                "Sequential_ms": seq_ms,
                "ThreadPool_4w_ms": thr_ms,
                "ProcessPool_4w_ms": proc_ms,
                "NumPy_ms": np_ms,
            }
        )

    devices = generate_dataset(100_000)
    costs_np = np.array([d["cost"] for d in devices], dtype=np.float64)
    types_np = np.array([d["type"] for d in devices])
    prof = profile_function(sequential_analytics, devices)
    seq_res = prof["result"]

    worker_configs = [1, 2, 4]
    workers_comparison: list[dict] = []
    for w in worker_configs:
        t_thr0 = time.perf_counter()
        out_thr = parallel_analytics(devices, ThreadPoolExecutor, w)
        t_thr = round((time.perf_counter() - t_thr0) * 1000, 2)
        assert abs(out_thr[0] - seq_res[0]) < 1.0

        t_proc0 = time.perf_counter()
        out_proc = parallel_analytics(devices, ProcessPoolExecutor, w)
        t_proc = round((time.perf_counter() - t_proc0) * 1000, 2)
        assert abs(out_proc[0] - seq_res[0]) < 1.0

        workers_comparison.append({"workers": w, "ThreadPool_ms": t_thr, "ProcessPool_ms": t_proc})

    timings = {
        "Sequential": size_results[-1]["Sequential_ms"],
        "ThreadPool (4w)": size_results[-1]["ThreadPool_4w_ms"],
        "ProcessPool (2w)": workers_comparison[1]["ProcessPool_ms"],
        "ProcessPool (4w)": size_results[-1]["ProcessPool_4w_ms"],
        "NumPy": size_results[-1]["NumPy_ms"],
    }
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
        "size_results": size_results,
        "workers_comparison": workers_comparison,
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
