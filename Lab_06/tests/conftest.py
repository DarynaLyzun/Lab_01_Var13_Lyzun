"""Спільні fixtures для pytest."""

import pytest
from inventory_service.models import Computer, Manufacturer, Printer
from inventory_service.repository import InventoryRegistry


@pytest.fixture
def dell() -> Manufacturer:
    return Manufacturer("Dell", "USA")


@pytest.fixture
def sample_registry(dell: Manufacturer) -> InventoryRegistry:
    reg = InventoryRegistry()
    reg.register(Computer("INV-101", dell, "Latitude 5540", 42000.0))
    reg.register(Computer("INV-102", dell, "Precision 3660", 89400.0))
    reg.register(Printer("INV-103", Manufacturer("HP", "USA"), "LaserJet M404", 14200.0))
    yield reg
