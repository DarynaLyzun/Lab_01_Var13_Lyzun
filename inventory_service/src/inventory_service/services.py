"""Бізнес-логіка системи обліку комп'ютерної техніки."""

from inventory_service.models import Device


def find_by_inventory_number(
    devices: list[Device], inventory_number: str
) -> Device | None:
    """Пошук пристрою за інвентарним номером."""
    for device in devices:
        if device.inventory_number == inventory_number:
            return device
    return None


def filter_by_manufacturer(
    devices: list[Device], manufacturer: str
) -> list[Device]:
    """Фільтрація пристроїв за назвою виробника."""
    target = manufacturer.strip().lower()
    return [d for d in devices if d.manufacturer.lower() == target]


def calculate_total_cost(devices: list[Device]) -> float:
    """Обчислення загальної вартості всього обладнання."""
    return round(sum(d.cost for d in devices), 2)


def calculate_average_cost(devices: list[Device]) -> float:
    """Обчислення середньої вартості одиниці техніки."""
    if not devices:
        return 0.0
    return round(calculate_total_cost(devices) / len(devices), 2)


def find_most_expensive_device(devices: list[Device]) -> Device | None:
    """Визначення найдорожчого пристрою в реєстрі."""
    if not devices:
        return None
    return max(devices, key=lambda d: d.cost)
