"""Доменні сутності системи обліку комп'ютерної техніки."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class Manufacturer:
    """Immutable Value Object для виробника техніки."""

    name: str
    country: str = "Global"

    def __str__(self) -> str:
        return f"{self.name} ({self.country})"


class Device(ABC):
    """Абстрактний базовий клас комп'ютерного обладнання."""

    def __init__(
        self,
        inventory_number: str,
        manufacturer: Manufacturer,
        model: str,
        cost: float,
    ) -> None:
        self._inventory_number = inventory_number.strip()
        self._manufacturer = manufacturer
        self._model = model.strip()
        self._cost = 0.0
        self.cost = cost  # виклик setter із валідацією

    @property
    def inventory_number(self) -> str:
        return self._inventory_number

    @property
    def manufacturer(self) -> Manufacturer:
        return self._manufacturer

    @property
    def model(self) -> str:
        return self._model

    @property
    def cost(self) -> float:
        return self._cost

    @cost.setter
    def cost(self, value: float) -> None:
        if value < 0:
            raise ValueError(f"Вартість пристрою не може бути від'ємною: {value}")
        self._cost = round(float(value), 2)

    @abstractmethod
    def device_category(self) -> str:
        """Повертає тип пристрою."""

    def __str__(self) -> str:
        return f"[{self._inventory_number}] {self._manufacturer.name} {self._model} ({self.device_category()}) — {self._cost:.2f} грн"

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(inventory_number={self._inventory_number!r}, "
            f"model={self._model!r}, cost={self._cost!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Device):
            return NotImplemented
        return self._inventory_number == other._inventory_number


class Computer(Device):
    """Комп'ютер або робоча станція."""

    def __init__(
        self,
        inventory_number: str,
        manufacturer: Manufacturer,
        model: str,
        cost: float,
        cpu: str = "Intel Core i7",
        ram_gb: int = 16,
    ) -> None:
        super().__init__(inventory_number, manufacturer, model, cost)
        self.cpu = cpu
        self.ram_gb = ram_gb

    def device_category(self) -> str:
        return "Computer"


class Printer(Device):
    """Принтер або БФП."""

    def __init__(
        self,
        inventory_number: str,
        manufacturer: Manufacturer,
        model: str,
        cost: float,
        is_color: bool = False,
    ) -> None:
        super().__init__(inventory_number, manufacturer, model, cost)
        self.is_color = is_color

    def device_category(self) -> str:
        return "Printer"
