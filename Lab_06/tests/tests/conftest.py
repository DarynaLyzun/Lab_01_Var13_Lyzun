"""Спільні fixtures та fixture factory для pytest."""

from collections.abc import Iterator
import pytest

from inventory_service.models import Computer, Manufacturer, Printer
from inventory_service.repository import InventoryRegistry


@pytest.fixture
def dell() -> Manufacturer:
    return Manufacturer("Dell", "USA")


@pytest.fixture
def hp() -> Manufacturer:
    return Manufacturer("HP", "USA")


@pytest.fixture
def device_factory(dell: Manufacturer):
    def _create(
        *,
        inventory_number: str = "INV-900",
        model: str = "Latitude 5540",
        cost: float = 42000.0,
        manufacturer: Manufacturer | None = None,
    ) -> Computer:
        return Computer(inventory_number, manufacturer or dell, model, cost)
    return _create


@pytest.fixture
def sample_registry(dell: Manufacturer, hp: Manufacturer) -> Iterator[InventoryRegistry]:
    reg = InventoryRegistry()
    reg.register(Computer("INV-101", dell, "Latitude 5540", 42000.0))
    reg.register(Computer("INV-102", dell, "Precision 3660", 89400.0))
    reg.register(Printer("INV-103", hp, "LaserJet M404", 14200.0))
    yield reg
