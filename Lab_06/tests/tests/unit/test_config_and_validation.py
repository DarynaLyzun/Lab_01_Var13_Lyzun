"""Unit-тести завантаження config.yaml та валідації записів."""

from pathlib import Path
import pytest

from inventory_service.config_loader import ImportConfig, load_config
from inventory_service.exceptions import ConfigError, RecordValidationError
from inventory_service.importer import validate_device_row


def test_load_valid_config(tmp_path: Path) -> None:
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(
        "allowed_types:\n  - Laptop\nallowed_manufacturers:\n  - Dell\nmode: strict\nmin_value: 100.0\n",
        encoding="utf-8",
    )
    cfg = load_config(cfg_file)
    assert cfg.allowed_types == {"Laptop"}
    assert cfg.allowed_manufacturers == {"Dell"}
    assert cfg.mode == "strict"
    assert cfg.min_value == 100.0


def test_load_missing_config_raises(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        load_config(tmp_path / "missing.yaml")


def test_load_malformed_config_raises(tmp_path: Path) -> None:
    bad = tmp_path / "bad.yaml"
    bad.write_text("mode: tolerant\n", encoding="utf-8")
    with pytest.raises(ConfigError):
        load_config(bad)


@pytest.mark.parametrize(
    "row",
    [
        {"inventory_number": "", "type": "Laptop", "manufacturer": "Dell", "model": "X", "value": "100"},
        {"inventory_number": "INV-1", "type": "Tablet", "manufacturer": "Dell", "model": "X", "value": "100"},
        {"inventory_number": "INV-1", "type": "Laptop", "manufacturer": "Unknown", "model": "X", "value": "100"},
        {"inventory_number": "INV-1", "type": "Laptop", "manufacturer": "Dell", "model": "", "value": "100"},
        {"inventory_number": "INV-1", "type": "Laptop", "manufacturer": "Dell", "model": "X", "value": "abc"},
        {"inventory_number": "INV-1", "type": "Laptop", "manufacturer": "Dell", "model": "X", "value": "-5"},
    ],
)
def test_validate_device_row_invalid_cases(row: dict[str, str]) -> None:
    cfg = ImportConfig({"Laptop"}, {"Dell"}, "tolerant", 0.0)
    with pytest.raises(RecordValidationError):
        validate_device_row(row, cfg)
