"""Демонстрація роботи ЛР №5 (Варіант 13)."""

from pathlib import Path

from inventory_service.config_loader import load_config
from inventory_service.exceptions import RecordValidationError
from inventory_service.importer import atomic_export_json, process_import, setup_loggers


def main() -> None:
    cfg = load_config(Path("config.yaml"))
    app_logger, err_logger = setup_loggers(Path("logs"))
    csv_path = Path("data/devices_raw.csv")
    out_path = Path("output/devices_valid.json")

    print("=== ЛР №5: Надійний імпорт/експорт обліку техніки (Варіант 13) ===")
    valid_records, stats = process_import(csv_path, cfg, app_logger, err_logger, mode="tolerant")
    atomic_export_json(valid_records, out_path)
    print(f"Tolerant mode: {stats}")
    print(f"Експортовано {len(valid_records)} валідних записів у {out_path}")

    # Перевірка strict mode
    try:
        process_import(csv_path, cfg, app_logger, err_logger, mode="strict")
    except RecordValidationError as err:
        print(f"Strict mode зупинився на першій помилці: {err}")

    print("\nВміст logs/errors.log:")
    print(Path("logs/errors.log").read_text(encoding="utf-8").strip())


if __name__ == "__main__":
    main()
