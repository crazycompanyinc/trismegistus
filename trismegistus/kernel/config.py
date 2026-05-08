"""Configuration management."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


DEFAULT_CONFIG: dict[str, Any] = {
    "database": "trismegistus.db",
    "subsystems": {"enabled": "all"},
    "security": {"default_deny": True},
}


class Config:
    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self.data = {**DEFAULT_CONFIG, **(data or {})}

    @classmethod
    def load(cls, path: str | Path) -> "Config":
        config_path = Path(path)
        if not config_path.exists():
            return cls()
        return cls(yaml.safe_load(config_path.read_text()) or {})

    def save(self, path: str | Path) -> None:
        Path(path).write_text(yaml.safe_dump(self.data, sort_keys=True))

    def get(self, key: str, default: Any = None) -> Any:
        value: Any = self.data
        for part in key.split("."):
            if not isinstance(value, dict) or part not in value:
                return default
            value = value[part]
        return value
