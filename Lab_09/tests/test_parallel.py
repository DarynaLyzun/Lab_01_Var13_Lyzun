"""Pytest-тести еквівалентності Sequential/ThreadPool/ProcessPool/NumPy та кешу."""

from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
import numpy as np

from inventory_service.analytics import (
    CachedInventoryStats,
    filter_by_manufacturer,
    find_by_inventory_number,
    generate_dataset,
    numpy_analytics,
    sequential_analytics,
)
from inventory_service.parallel import parallel_analytics, threaded_csv_import


def test_search_and_filter() -> None:
    ds = generate_dataset(100)
    found = find_by_inventory_number(ds, "INV-000005")
    assert found is not None
    assert found["inventory_number"] == "INV-000005"
    assert len(filter_by_manufacturer(ds, "Dell")) == 20


def test_parallel_and_numpy_match_sequential() -> None:
    ds = generate_dataset(2000)
    seq = sequential_analytics(ds)
    thr = parallel_analytics(ds, ThreadPoolExecutor, workers=2)
    proc = parallel_analytics(ds, ProcessPoolExecutor, workers=2)
    costs = np.array([d["cost"] for d in ds], dtype=np.float64)
    types = np.array([d["type"] for d in ds])
    np_out = numpy_analytics(costs, types)

    assert abs(seq[0] - thr[0]) < 0.01
    assert abs(seq[0] - proc[0]) < 0.01
    assert abs(seq[0] - np_out[0]) < 0.01
    assert seq[3] == thr[3] == proc[3] == np_out[3]


def test_threaded_csv_import(tmp_path: Path) -> None:
    files = []
    for i in range(3):
        p = tmp_path / f"f{i}.csv"
        p.write_text("inventory_number,cost\nINV-1,100\nINV-2,200\n", encoding="utf-8")
        files.append(p)
    assert threaded_csv_import(files) == 6


def test_cache_and_invalidation() -> None:
    ds = generate_dataset(20)
    svc = CachedInventoryStats(ds)
    s1, hit1 = svc.get_manufacturer_stats("Dell")
    s2, hit2 = svc.get_manufacturer_stats("Dell")
    assert hit1 is False and hit2 is True
    assert s1 == s2

    svc.update_device_cost(ds[0]["inventory_number"], 999999.0)
    s3, hit3 = svc.get_manufacturer_stats("Dell")
    assert hit3 is False
    assert s3["total"] != s1["total"]
