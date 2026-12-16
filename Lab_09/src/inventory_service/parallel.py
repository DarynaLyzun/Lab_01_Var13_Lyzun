"""Паралельна та багатопроцесна обробка (Thread, Process, ThreadPoolExecutor, ProcessPoolExecutor)."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import multiprocessing
from pathlib import Path
import threading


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


def parallel_analytics(
    devices: list[dict], executor_cls: type, workers: int = 4
) -> tuple[float, float, float, dict[str, int]]:
    if not devices:
        return 0.0, 0.0, 0.0, {}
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


def threaded_csv_import(file_paths: list[Path]) -> int:
    """Паралельний I/O-імпорт кількох CSV-файлів із Lock-синхронізацією."""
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


def threaded_count_with_lock(devices: list[dict], num_threads: int = 2) -> int:
    """Демонстрація threading.Thread + threading.Lock для безпечного підрахунку."""
    lock = threading.Lock()
    total = 0
    chunk_size = max(1, len(devices) // num_threads)
    chunks = [devices[i : i + chunk_size] for i in range(0, len(devices), chunk_size)]

    def _worker(items: list[dict]) -> None:
        nonlocal total
        local_cnt = len(items)
        with lock:
            total += local_cnt

    threads = [threading.Thread(target=_worker, args=(c,)) for c in chunks]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return total


def _process_sum_worker(costs: list[float], q: multiprocessing.Queue) -> None:
    q.put(sum(costs))


def multiprocess_sum(devices: list[dict], num_processes: int = 2) -> float:
    """Демонстрація multiprocessing.Process + Queue."""
    if not devices:
        return 0.0
    costs = [d["cost"] for d in devices]
    chunk_size = max(1, len(costs) // num_processes)
    chunks = [costs[i : i + chunk_size] for i in range(0, len(costs), chunk_size)]
    q: multiprocessing.Queue = multiprocessing.Queue()
    procs = [multiprocessing.Process(target=_process_sum_worker, args=(c, q)) for c in chunks]
    for p in procs:
        p.start()
    for p in procs:
        p.join()
    total = sum(q.get() for _ in procs)
    return round(total, 2)
