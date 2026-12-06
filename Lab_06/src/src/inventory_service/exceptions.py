"""Ієрархія власних винятків (custom exceptions)."""


class InventoryError(Exception):
    """Базовий виняток системи обліку техніки."""


class ConfigError(InventoryError):
    """Помилка конфігурації (YAML)."""


class RecordValidationError(InventoryError):
    """Помилка валідації запису про пристрій."""


class ExportError(InventoryError):
    """Помилка серіалізації або запису вихідного файлу."""
