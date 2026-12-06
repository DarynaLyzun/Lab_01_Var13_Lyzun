"""Завантаження YAML-конфігурації без жорсткої прив'язки до зовнішніх пакетів."""

from dataclasses import dataclass
from pathlib import Path

from inventory_service.exceptions import ConfigError


@dataclass(frozen=True)
class ImportConfig:
    allowed_types: set[str]
    allowed_manufacturers: set[str]
    mode: str
    min_value: float


def _parse_simple_yaml(text: str) -> dict:
    """Простий парсер YAML для списків та скалярів (fallback, якщо PyYAML відсутній)."""
    data: dict = {}
    current_key: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("- ") and current_key is not None:
            data.setdefault(current_key, []).append(line[2:].strip())
        elif ":" in line:
            key, val = line.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val == "":
                current_key = key
                data[key] = []
            else:
                current_key = None
                data[key] = val
    return data


def load_config(path: str | Path) -> ImportConfig:
    cfg_path = Path(path)
    if not cfg_path.exists():
        raise ConfigError(f"Файл конфігурації не знайдено: {cfg_path}")
    try:
        raw_text = cfg_path.read_text(encoding="utf-8")
        try:
            import yaml  # type: ignore
            parsed = yaml.safe_load(raw_text)
        except ImportError:
            parsed = _parse_simple_yaml(raw_text)

        return ImportConfig(
            allowed_types=set(parsed["allowed_types"]),
            allowed_manufacturers=set(parsed["allowed_manufacturers"]),
            mode=str(parsed.get("mode", "tolerant")),
            min_value=float(parsed.get("min_value", 0.0)),
        )
    except (KeyError, ValueError, TypeError) as err:
        raise ConfigError(f"Некоректна структура config.yaml: {err}") from err
