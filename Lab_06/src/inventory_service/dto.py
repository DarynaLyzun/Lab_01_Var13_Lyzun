"""DTO та TypedDict для зовнішніх структур даних."""

from typing import TypedDict


class DevicePayload(TypedDict):
    """Зовнішній словник (DTO) для передачі даних про пристрій."""

    inventory_number: str
    device_type: str
    manufacturer: str
    model: str
    cost: float
