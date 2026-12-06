"""Декоратори та замикання для аналітики обладнання."""

import functools
import time
from typing import Any, Callable


def measure_time(func: Callable[..., Any]) -> Callable[..., Any]:
    """Декоратор вимірювання часу виконання функції."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        wrapper.last_elapsed_ms = elapsed_ms  # type: ignore[attr-defined]
        return result

    wrapper.last_elapsed_ms = 0.0  # type: ignore[attr-defined]
    return wrapper


def make_cost_threshold_filter(min_cost: float) -> Callable[[dict], bool]:
    """Замикання (closure), яке формує предикат фільтрації за мінімальною вартістю."""

    def predicate(device: dict) -> bool:
        return device["cost"] >= min_cost

    return predicate
