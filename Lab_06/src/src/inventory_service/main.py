"""Демонстрація роботи ЛР №4 (Варіант 13)."""

from inventory_service.dto import DevicePayload
from inventory_service.models import Computer, Manufacturer, Printer
from inventory_service.repository import InventoryRegistry
from inventory_service.services import ConsoleNotifier, MaintenanceReportingService


def main() -> None:
    dell = Manufacturer("Dell", "USA")
    hp = Manufacturer("HP", "USA")
    apple = Manufacturer("Apple", "USA")

    registry = InventoryRegistry()
    registry.register(Computer("INV-4001", dell, "Latitude 7440", 54000.0, cpu="Core i7-1365U", ram_gb=16))
    registry.register(Computer("INV-4002", apple, "MacBook Pro 14", 94500.0, cpu="Apple M3 Pro", ram_gb=18))
    registry.register(Printer("INV-4003", hp, "LaserJet Pro M404dn", 14200.0, is_color=False))

    payload: DevicePayload = {
        "inventory_number": "INV-4004",
        "device_type": "Computer",
        "manufacturer": "Dell",
        "model": "Precision 3660",
        "cost": 89400.0,
    }
    registry.register(Computer(payload["inventory_number"], dell, payload["model"], payload["cost"]))

    service = MaintenanceReportingService(registry=registry, notifier=ConsoleNotifier())
    print("=== ЛР №4: ООП та система типів Python (Варіант 13) ===")
    print(f"Усього пристроїв у реєстрі (__len__): {len(registry)}")
    print(f"Загальна вартість: {service.total_cost():.2f} грн")
    print(f"Середня вартість: {service.average_cost():.2f} грн")
    print(f"Найдорожчий пристрій: {service.most_expensive()}")
    print(f"Фільтр Dell: {[d.model for d in registry.filter_by_manufacturer('Dell')]}")
    service.schedule_maintenance("INV-4002")


if __name__ == "__main__":
    main()
