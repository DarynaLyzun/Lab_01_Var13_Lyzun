"""Базові перевірки модуля обліку техніки."""

from inventory_service.models import Device
from inventory_service.services import calculate_average_cost, calculate_total_cost


def test_costs() -> None:
    items = [
        Device("INV-1", "Laptop", "Dell", "XPS 13", 50000.0),
        Device("INV-2", "Monitor", "Dell", "P2422H", 10000.0),
    ]
    assert calculate_total_cost(items) == 60000.0
    assert calculate_average_cost(items) == 30000.0
