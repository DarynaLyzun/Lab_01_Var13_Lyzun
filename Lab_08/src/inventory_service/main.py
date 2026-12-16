"""Точка входу для локального запуску REST API (uvicorn)."""

import uvicorn


def main() -> None:
    uvicorn.run("inventory_service.api:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
