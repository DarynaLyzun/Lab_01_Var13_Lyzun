"""Репозиторій та реєстр комп'ютерної техніки."""

from collections.abc import Iterator

from inventory_service.interfaces import InMemoryRepository
from inventory_service.models import Device


class InventoryRegistry:
    """Реєстр обліку комп'ютерної техніки (композиція над Generic-сховищем)."""

    def __init__(self) -> None:
        self._repo: InMemoryRepository[Device] = InMemoryRepository()

    def register(self, device: Device) -> None:
        if self._repo.get(device.inventory_number) is not None:
            raise ValueError(f"Дублікат інвентарного номера: {device.inventory_number}")
        self._repo.add(device.inventory_number, device)

    def find_by_inventory_number(self, inventory_number: str) -> Device | None:
        return self._repo.get(inventory_number)

    def filter_by_manufacturer(self, manufacturer_name: str) -> list[Device]:
        target = manufacturer_name.strip().lower()
        return [d for d in self._repo.all() if d.manufacturer.name.lower() == target]

    def list_all(self) -> list[Device]:
        return self._repo.all()

    def __len__(self) -> int:
        return len(self._repo)

    def __iter__(self) -> Iterator[Device]:
        return iter(self._repo.all())
