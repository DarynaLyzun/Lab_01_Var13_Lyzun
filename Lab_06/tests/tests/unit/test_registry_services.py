"""Unit-тести InventoryRegistry, MaintenanceReportingService та AsyncMock."""

import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from inventory_service.async_provider import sync_device_price
from inventory_service.models import Computer, Manufacturer
from inventory_service.repository import InventoryRegistry
from inventory_service.services import ConsoleNotifier, MaintenanceReportingService


def test_registry_len_and_iter(sample_registry: InventoryRegistry) -> None:
    assert len(sample_registry) == 3
    ids = [d.inventory_number for d in sample_registry]
    assert ids == ["INV-101", "INV-102", "INV-103"]


def test_duplicate_inventory_number_raises(sample_registry: InventoryRegistry, device_factory) -> None:
    with pytest.raises(ValueError):
        sample_registry.register(device_factory(inventory_number="INV-101"))


def test_search_and_filter_by_manufacturer(sample_registry: InventoryRegistry) -> None:
    found = sample_registry.find_by_inventory_number("INV-102")
    assert found is not None and found.model == "Precision 3660"
    assert sample_registry.find_by_inventory_number("MISSING") is None
    assert len(sample_registry.filter_by_manufacturer("  dell ")) == 2


def test_empty_registry_aggregates() -> None:
    svc = MaintenanceReportingService(InventoryRegistry(), Mock())
    assert svc.total_cost() == 0.0
    assert svc.average_cost() == 0.0
    assert svc.most_expensive() is None


def test_aggregates_with_approx(sample_registry: InventoryRegistry) -> None:
    svc = MaintenanceReportingService(sample_registry, Mock())
    assert svc.total_cost() == pytest.approx(145600.0)
    assert svc.average_cost() == pytest.approx(48533.33, rel=1e-4)
    top = svc.most_expensive()
    assert top is not None and top.inventory_number == "INV-102"


def test_notifier_mock_interaction(sample_registry: InventoryRegistry) -> None:
    mock_notifier = Mock()
    mock_notifier.notify.return_value = None
    svc = MaintenanceReportingService(sample_registry, mock_notifier)
    assert svc.schedule_maintenance("INV-101") is True
    mock_notifier.notify.assert_called_once()


def test_notifier_missing_device(sample_registry: InventoryRegistry) -> None:
    mock_notifier = Mock()
    svc = MaintenanceReportingService(sample_registry, mock_notifier)
    assert svc.schedule_maintenance("INV-999") is False
    mock_notifier.notify.assert_called_once()


def test_notifier_side_effect(sample_registry: InventoryRegistry) -> None:
    mock_notifier = Mock()
    mock_notifier.notify.side_effect = RuntimeError("SMTP down")
    svc = MaintenanceReportingService(sample_registry, mock_notifier)
    with pytest.raises(RuntimeError):
        svc.schedule_maintenance("INV-101")


def test_console_notifier_prints() -> None:
    ConsoleNotifier().notify("Test maintenance")


def test_async_provider_with_async_mock() -> None:
    client = AsyncMock()
    client.fetch_device_price.return_value = 51999.995
    res = asyncio.run(sync_device_price(client, "INV-101"))
    assert res == {"inventory_number": "INV-101", "synced_price": 52000.0}
    client.fetch_device_price.assert_awaited_once_with("INV-101")
