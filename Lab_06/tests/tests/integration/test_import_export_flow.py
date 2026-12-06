"""Integration-тести наскрізного імпорту, експорту, логування та main()."""

import json
from pathlib import Path
import pytest

from inventory_service.config_loader import load_config
from inventory_service.exceptions import ExportError, RecordValidationError
from inventory_service.importer import atomic_export_json, process_import, setup_loggers
from inventory_service.main import main as run_demo_main


def test_csv_import_tolerant_and_atomic_json_export(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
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


def test_csv_import_strict_stops_on_error(tmp_path: Path) -> None:
    cfg_file = tmp_path / "config.yaml"
    cfg_file.write_text(
        "allowed_types:\n  - Laptop\nallowed_manufacturers:\n  - Dell\nmode: strict\nmin_value: 0.0\n",
        encoding="utf-8",
    )
    csv_file = tmp_path / "in.csv"
    csv_file.write_text(
        "inventory_number,type,manufacturer,model,value\n"
        "INV-1,Laptop,Dell,Latitude,not_num\n",
        encoding="utf-8",
    )
    cfg = load_config(cfg_file)
    app_log, err_log = setup_loggers(tmp_path / "logs")
    with pytest.raises(RecordValidationError):
        process_import(csv_file, cfg, app_log, err_log)


def test_export_error_on_invalid_destination(tmp_path: Path) -> None:
    bad_dir = tmp_path / "file_not_dir"
    bad_dir.write_text("x", encoding="utf-8")
    with pytest.raises(ExportError):
        atomic_export_json([{"a": 1}], bad_dir / "out.json")


def test_main_entrypoint_integration() -> None:
    run_demo_main()
