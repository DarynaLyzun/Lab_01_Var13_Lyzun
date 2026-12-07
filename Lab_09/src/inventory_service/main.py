"""Точка входу ЛР №9."""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np

from inventory_service.analytics import (
    CachedInventoryStats,
    generate_dataset,
    numpy_analytics,
    sequential_analytics,
)
from inventory_service.parallel import parallel_analytics
from inventory_service.profiling import profile_function


def main() -> None:
    devices = generate_dataset(50_000)
    costs = np.array([d["cost"] for d in devices], dtype=np.float64)
    types = np.array([d["type"] for d in devices])

    seq = profile_function(sequential_analytics, devices)
    thr = profile_function(parallel_analytics, devices, ThreadPoolExecutor, 4)
    proc = profile_function(parallel_analytics, devices, ProcessPoolExecutor, 4)
    np_res = profile_function(numpy_analytics, costs, types)

    print("=== ЛР №9: Оптимізація та профілювання (Варіант 13) ===")
    print(f"Sequential:  {seq['elapsed_ms']} ms (peak {seq['peak_kb']} KB)")
    print(f"ThreadPool:  {thr['elapsed_ms']} ms")
    print(f"ProcessPool: {proc['elapsed_ms']} ms")
    print(f"NumPy:       {np_res['elapsed_ms']} ms")

    cache = CachedInventoryStats(devices[:500])
    _, h1 = cache.get_manufacturer_stats("Dell")
    _, h2 = cache.get_manufacturer_stats("Dell")
    cache.update_device_cost(devices[0]["inventory_number"], 199000.0)
    _, h3 = cache.get_manufacturer_stats("Dell")
    print(f"Cache hit sequence: miss={not h1}, hit={h2}, after_invalidation_miss={not h3}")


if __name__ == "__main__":
    main()
