"""Тести сервісного шару для ЛР №9."""

from unittest.mock import Mock
from inventory_service.models import Computer, Manufacturer
from inventory_service.repository import InventoryRegistry
from inventory_service.services import MaintenanceReportingService


def test_reporting_service_totals() -> None:
    reg = InventoryRegistry()
    dell = Manufacturer("Dell", "USA")
    reg.register(Computer("INV-1", dell, "Latitude", 40000.0))
    reg.register(Computer("INV-2", dell, "Precision", 80000.0))
    svc = MaintenanceReportingService(reg, Mock())
    assert svc.total_cost() == 120000.0
    assert svc.average_cost() == 60000.0
    top = svc.most_expensive()
    assert top is not None and top.inventory_number == "INV-2"
