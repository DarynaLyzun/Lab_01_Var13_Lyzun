"""Точка входу застосунку обліку комп'ютерної техніки."""

from inventory_service.models import Device
from inventory_service.services import (
    calculate_average_cost,
    calculate_total_cost,
    filter_by_manufacturer,
    find_by_inventory_number,
    find_most_expensive_device,
)


def main() -> None:
    devices = [
        Device("INV-1001", "Laptop", "Lenovo", "ThinkPad X1 Carbon", 62500.00),
        Device("INV-1002", "Monitor", "Dell", "UltraSharp U2723QE", 24800.00),
        Device("INV-1003", "Printer", "HP", "LaserJet Pro M404dn", 14200.00),
        Device("INV-1004", "Workstation", "Dell", "Precision 3660", 89400.00),
        Device("INV-1005", "Laptop", "Apple", "MacBook Pro 14 M3", 94500.00),
    ]

    print("=== Система обліку комп'ютерної техніки (Lab 01, Варіант 13) ===")
    print(f"Кількість пристроїв: {len(devices)}")
    print(f"Загальна вартість: {calculate_total_cost(devices):.2f} грн")
    print(f"Середня вартість: {calculate_average_cost(devices):.2f} грн")

    top = find_most_expensive_device(devices)
    if top:
        print(f"Найдорожчий пристрій: {top.label} — {top.cost:.2f} грн")

    found = find_by_inventory_number(devices, "INV-1002")
    print(f"Пошук INV-1002: {found.label if found else 'Не знайдено'}")

    dell_devices = filter_by_manufacturer(devices, "Dell")
    print(f"Техніка Dell ({len(dell_devices)} шт.): {[d.model for d in dell_devices]}")


if __name__ == "__main__":
    main()
