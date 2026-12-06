"""Unit та integration тести системи обліку комп'ютерної техніки (Варіант 13)."""

import asyncio
import json
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from inventory_service.async_provider import sync_device_price
from inventory_service.config_loader import ImportConfig, load_config
from inventory_service.exceptions import RecordValidationError
from inventory_service.importer import atomic_export_json, process_import, setup_loggers
from inventory_service.models import Computer, Manufacturer, Printer
from inventory_service.repository import InventoryRegistry
from inventory_service.services import MaintenanceReportingService


def test_create_computer_and_printer(dell: Manufacturer) -> None:
    pc = Computer("INV-1", dell, "XPS 15", 65000.0, cpu="i7", ram_gb=32)
    pr = Printer("INV-2", Manufacturer("HP"), "LaserJet", 12000.0, is_color=True)
    assert pc.device_category() == "Computer"
    assert pr.device_category() == "Printer"
    assert pc.cost == 65000.0


@pytest.mark.parametrize("bad_cost", [-0.01, -100.0, -9999.5])
def test_invalid_cost_raises(dell: Manufacturer, bad_cost: float) -> None:
    with pytest.raises(ValueError):
        Computer("INV-BAD", dell, "Model", bad_cost)


def test_boundary_zero_cost(dell: Manufacturer) -> None:
    pc = Computer("INV-ZERO", dell, "Donated PC", 0.0)
    assert pc.cost == 0.0


def test_duplicate_inventory_number_raises(sample_registry: InventoryRegistry, dell: Manufacturer) -> None:
    with pytest.raises(ValueError):
        sample_registry.register(Computer("INV-101", dell, "Duplicate", 1000.0))


def test_search_and_filter(sample_registry: InventoryRegistry) -> None:
    found = sample_registry.find_by_inventory_number("INV-102")
    assert found is not None and found.model == "Precision 3660"
    assert sample_registry.find_by_inventory_number("MISSING") is None
    assert len(sample_registry.filter_by_manufacturer("Dell")) == 2


def test_financial_aggregates_and_empty_registry() -> None:
    empty = InventoryRegistry()
    svc_empty = MaintenanceReportingService(empty, Mock())
    assert svc_empty.total_cost() == 0.0
    assert svc_empty.average_cost() == 0.0
    assert svc_empty.most_expensive() is None


def test_aggregates_with_approx(sample_registry: InventoryRegistry) -> None:
    svc = MaintenanceReportingService(sample_registry, Mock())
    assert svc.total_cost() == pytest.approx(145600.0)
    assert svc.average_cost() == pytest.approx(48533.33, rel=1e-4)
    top = svc.most_expensive()
    assert top is not None and top.inventory_number == "INV-102"


def test_notifier_mock_interaction(sample_registry: InventoryRegistry) -> None:
    mock_notifier = Mock()
    mock_notifier.notify.return_value = None
    svc = MaintenanceReportingService(sample_registry, mock_notifier)
    assert svc.schedule_maintenance("INV-101") is True
    mock_notifier.notify.assert_called_once()


def test_notifier_side_effect(sample_registry: InventoryRegistry) -> None:
    mock_notifier = Mock()
    mock_notifier.notify.side_effect = RuntimeError("SMTP down")
    svc = MaintenanceReportingService(sample_registry, mock_notifier)
    with pytest.raises(RuntimeError):
        svc.schedule_maintenance("INV-101")


def test_csv_import_and_json_export_tmp_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(
        "allowed_types:\n  - Laptop\nallowed_manufacturers:\n  - Dell\nmode: tolerant\nmin_value: 0.0\n",
        encoding="utf-8",
    )
    csv_file = tmp_path / "in.csv"
    csv_file.write_text(
        "inventory_number,type,manufacturer,model,value\n"
        "INV-1,Laptop,Dell,Latitude,45000\n"
        "INV-2,Laptop,BadBrand,Model,1000\n",
        encoding="utf-8",
    )
    monkeypatch.setenv("INV_ENV", "test")
    cfg = load_config(cfg_file)
    app_log, err_log = setup_loggers(tmp_path / "logs")
    valid, stats = process_import(csv_file, cfg, app_log, err_log)
    assert stats == {"total": 2, "valid": 1, "invalid": 1}
    out_json = tmp_path / "out.json"
    atomic_export_json(valid, out_json)
    loaded = json.loads(out_json.read_text(encoding="utf-8"))
    assert len(loaded) == 1 and loaded[0]["inventory_number"] == "INV-1"


def test_async_provider_with_async_mock() -> None:
    client = AsyncMock()
    client.fetch_device_price.return_value = 51999.995
    res = asyncio.run(sync_device_price(client, "INV-101"))
    assert res == {"inventory_number": "INV-101", "synced_price": 52000.0}
    client.fetch_device_price.assert_awaited_once_with("INV-101")
