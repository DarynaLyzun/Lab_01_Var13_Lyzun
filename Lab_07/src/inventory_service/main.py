"""Демонстрація роботи ЛР №7 (Варіант 13)."""

import sqlite3

from inventory_service.database import get_connection, init_schema
from inventory_service.repositories import DeviceRepository, ManufacturerRepository


def main() -> None:
    conn = get_connection("inventory.db")
    init_schema(conn)
    mfg_repo = ManufacturerRepository(conn)
    dev_repo = DeviceRepository(conn)

    dell_id = mfg_repo.create("Dell", "USA")
    apple_id = mfg_repo.create("Apple", "USA")
    dev_repo.batch_register([
        ("INV-7001", "Laptop", dell_id, "Latitude 7440", 54000.0),
        ("INV-7002", "Workstation", dell_id, "Precision 3660", 89400.0),
        ("INV-7003", "Laptop", apple_id, "MacBook Pro 14", 94500.0),
    ])
    print("=== ЛР №7: SQLite та Repository Pattern (Варіант 13) ===")
    print("Статистика БД:", dev_repo.get_statistics())
    print("Фільтр Dell:", [d.model for d in dev_repo.filter_by_manufacturer("Dell")])
    try:
        dev_repo.batch_register([
            ("INV-7004", "Monitor", dell_id, "U2723QE", 24800.0),
            ("INV-7001", "Laptop", dell_id, "Duplicate", 1000.0),
        ])
    except sqlite3.IntegrityError as err:
        print(f"Rollback спрацював при дублікаті: {err}")
    print("INV-7004 після rollback:", dev_repo.get_by_inventory_number("INV-7004"))
    conn.close()


if __name__ == "__main__":
    main()
