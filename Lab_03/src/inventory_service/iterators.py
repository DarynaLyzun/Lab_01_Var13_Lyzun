"""Власний клас-ітератор та пакетне групування (batching)."""

from collections.abc import Iterable, Iterator
from itertools import islice
from typing import TypeVar

T = TypeVar("T")


class DeviceBatchIterator:
    """Власний ітератор (__iter__ / __next__), що повертає записи батчами."""

    def __init__(self, source: Iterable[T], batch_size: int = 3) -> None:
        if batch_size <= 0:
            raise ValueError("batch_size must be positive")
        self._iterator: Iterator[T] = iter(source)
        self._batch_size = batch_size

    def __iter__(self) -> "DeviceBatchIterator":
        return self

    def __next__(self) -> list[T]:
        batch = list(islice(self._iterator, self._batch_size))
        if not batch:
            raise StopIteration
        return batch
