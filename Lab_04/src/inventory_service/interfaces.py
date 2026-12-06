"""Структурні інтерфейси (Protocol) та Generic-репозиторій."""

from typing import Generic, Protocol, TypeVar

from inventory_service.models import Device

T = TypeVar("T")


class RepositoryProtocol(Protocol[T]):
    """Structural interface (Protocol) для репозиторію."""

    def add(self, item: T) -> None: ...
    def get_by_id(self, key: str) -> T | None: ...
    def list_all(self) -> list[T]: ...


class NotifierProtocol(Protocol):
    """Protocol для сервісу сповіщень про технічне обслуговування."""

    def notify(self, message: str) -> None: ...


class InMemoryRepository(Generic[T]):
    """Узагальнений (Generic) репозиторій у пам'яті."""

    def __init__(self) -> None:
        self._storage: dict[str, T] = {}

    def add(self, key: str, item: T) -> None:
        self._storage[key] = item

    def get(self, key: str) -> T | None:
        return self._storage.get(key)

    def all(self) -> list[T]:
        return list(self._storage.values())

    def __len__(self) -> int:
        return len(self._storage)
