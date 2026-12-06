"""Тестові дані обліку комп'ютерної техніки."""

from typing import NamedTuple


class DeviceSpec(NamedTuple):
    """Незмінний кортеж специфікації пристрою (tuple)."""

    device_type: str
    manufacturer: str
    model: str


INITIAL_DEVICES: list[dict] = [
    {"inventory_number": "INV-1001", "type": "Laptop", "manufacturer": "Lenovo", "model": "ThinkPad X1", "cost": 62500.0},
    {"inventory_number": "INV-1002", "type": "Monitor", "manufacturer": "Dell", "model": "U2723QE", "cost": 24800.0},
    {"inventory_number": "INV-1003", "type": "Printer", "manufacturer": "HP", "model": "LaserJet M404", "cost": 14200.0},
    {"inventory_number": "INV-1004", "type": "Workstation", "manufacturer": "Dell", "model": "Precision 3660", "cost": 89400.0},
    {"inventory_number": "INV-1005", "type": "Laptop", "manufacturer": "Apple", "model": "MacBook Pro 14", "cost": 94500.0},
    {"inventory_number": "INV-1006", "type": "Laptop", "manufacturer": "Dell", "model": "Latitude 7440", "cost": 54000.0},
    {"inventory_number": "INV-1007", "type": "Scanner", "manufacturer": "Canon", "model": "imageFORMULA", "cost": 18500.0},
    {"inventory_number": "INV-1008", "type": "Monitor", "manufacturer": "LG", "model": "27UP850", "cost": 19900.0},
]
