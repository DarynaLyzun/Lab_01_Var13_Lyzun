"""Утиліти профілювання: timeit, perf_counter, cProfile та tracemalloc."""

import cProfile
import io
import pstats
import time
import timeit
import tracemalloc
from typing import Any, Callable


def benchmark_timeit(fn: Callable[..., Any], *args: Any, repeats: int = 3) -> float:
    """Вимірює середній час виконання (мс) через модуль timeit."""
    elapsed_s = timeit.timeit(lambda: fn(*args), number=repeats)
    return round((elapsed_s / repeats) * 1000, 2)


def profile_function(fn: Callable[..., Any], *args: Any) -> dict[str, Any]:
    pr = cProfile.Profile()
    tracemalloc.start()
    t0 = time.perf_counter()
    pr.enable()
    result = fn(*args)
    pr.disable()
    elapsed_ms = (time.perf_counter() - t0) * 1000
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    sio = io.StringIO()
    pstats.Stats(pr, stream=sio).sort_stats("tottime").print_stats(5)
    return {
        "result": result,
        "elapsed_ms": round(elapsed_ms, 2),
        "peak_kb": round(peak_bytes / 1024, 2),
        "cprofile": sio.getvalue().strip(),
    }
