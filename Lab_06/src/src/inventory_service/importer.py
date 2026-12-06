"""Потоковий імпорт, валідація, логування та атомарний JSON-експорт."""

from collections.abc import Iterator
import csv
import json
import logging
import os
from pathlib import Path
import tempfile

from inventory_service.config_loader import ImportConfig
from inventory_service.exceptions import ExportError, RecordValidationError


def setup_loggers(log_dir: Path) -> tuple[logging.Logger, logging.Logger]:
    log_dir.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

    app_logger = logging.getLogger("inventory_app")
    app_logger.setLevel(logging.INFO)
    app_logger.handlers.clear()
    fh_app = logging.FileHandler(log_dir / "import.log", encoding="utf-8")
    fh_app.setFormatter(fmt)
    app_logger.addHandler(fh_app)

    err_logger = logging.getLogger("inventory_errors")
    err_logger.setLevel(logging.ERROR)
    err_logger.handlers.clear()
    fh_err = logging.FileHandler(log_dir / "errors.log", encoding="utf-8")
    fh_err.setFormatter(fmt)
    err_logger.addHandler(fh_err)

    return app_logger, err_logger


def validate_device_row(row: dict[str, str], cfg: ImportConfig) -> dict:
    inv = (row.get("inventory_number") or "").strip()
    dev_type = (row.get("type") or "").strip()
    mfg = (row.get("manufacturer") or "").strip()
    model = (row.get("model") or "").strip()

    if not inv:
        raise RecordValidationError("Порожній inventory_number")
    if dev_type not in cfg.allowed_types:
        raise RecordValidationError(f"Недозволений тип '{dev_type}' для {inv}")
    if mfg not in cfg.allowed_manufacturers:
        raise RecordValidationError(f"Недозволений виробник '{mfg}' для {inv}")
    if not model:
        raise RecordValidationError(f"Порожня модель для {inv}")

    try:
        value = float(row["value"])
    except (KeyError, ValueError, TypeError) as err:
        raise RecordValidationError(f"Нечислова вартість '{row.get('value')}' для {inv}") from err

    if value < cfg.min_value:
        raise RecordValidationError(f"Вартість {value} < {cfg.min_value} для {inv}")

    return {
        "inventory_number": inv,
        "type": dev_type,
        "manufacturer": mfg,
        "model": model,
        "value": round(value, 2),
    }


def stream_csv(filepath: Path) -> Iterator[tuple[int, dict[str, str]]]:
    with filepath.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for line_no, row in enumerate(reader, start=2):
            yield line_no, row


def process_import(
    csv_path: Path,
    cfg: ImportConfig,
    app_logger: logging.Logger,
    err_logger: logging.Logger,
    mode: str | None = None,
) -> tuple[list[dict], dict[str, int]]:
    active_mode = mode or cfg.mode
    valid_records: list[dict] = []
    stats = {"total": 0, "valid": 0, "invalid": 0}

    for line_no, row in stream_csv(csv_path):
        stats["total"] += 1
        try:
            clean = validate_device_row(row, cfg)
            valid_records.append(clean)
            stats["valid"] += 1
        except RecordValidationError as err:
            stats["invalid"] += 1
            err_logger.error("Рядок %d: %s | cause=%r", line_no, err, err.__cause__)
            if active_mode == "strict":
                raise

    app_logger.info("Імпорт завершено (%s): %s", active_mode, stats)
    return valid_records, stats


def atomic_export_json(records: list[dict], out_path: Path) -> None:
    """Атомарний експорт JSON через тимчасовий файл та os.replace."""
    try:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(dir=out_path.parent, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
            json.dump(records, tmp_file, ensure_ascii=False, indent=2)
        os.replace(tmp_name, out_path)
    except OSError as err:
        raise ExportError(f"Не вдалося зберегти JSON у {out_path}") from err
