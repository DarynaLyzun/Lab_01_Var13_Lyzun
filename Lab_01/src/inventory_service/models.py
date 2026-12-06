"""Моделі предметної області для обліку комп'ютерної техніки."""

from dataclasses import dataclass


@dataclass
class Device:
    """Представляє одиницю комп'ютерної техніки на балансі."""

    inventory_number: str
    device_type: str
    manufacturer: str
    model: str
    cost: float

    @property
    def label(self) -> str:
        return f"[{self.inventory_number}] {self.manufacturer} {self.model} ({self.device_type})"
