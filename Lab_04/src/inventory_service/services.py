"""Сервіс аналітики та обслуговування (Dependency Injection)."""

from inventory_service.interfaces import NotifierProtocol
from inventory_service.models import Device
from inventory_service.repository import InventoryRegistry


class ConsoleNotifier:
    """Конкретна реалізація NotifierProtocol."""

    def notify(self, message: str) -> None:
        print(f"[NOTIFY] {message}")


class MaintenanceReportingService:
    """Application service, що отримує залежності через конструктор (DI)."""

    def __init__(self, registry: InventoryRegistry, notifier: NotifierProtocol) -> None:
        self._registry = registry
        self._notifier = notifier

    def total_cost(self) -> float:
        return round(sum(d.cost for d in self._registry), 2)

    def average_cost(self) -> float:
        items = self._registry.list_all()
        return round(self.total_cost() / len(items), 2) if items else 0.0

    def most_expensive(self) -> Device | None:
        items = self._registry.list_all()
        return max(items, key=lambda d: d.cost) if items else None

    def schedule_maintenance(self, inventory_number: str) -> bool:
        device = self._registry.find_by_inventory_number(inventory_number)
        if device is None:
            self._notifier.notify(f"Пристрій {inventory_number} не знайдено для ТО.")
            return False
        self._notifier.notify(f"Заплановано ТО для {device}")
        return True
