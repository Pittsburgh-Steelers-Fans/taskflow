"""Application configuration loaded from TOML files."""

from pathlib import Path
from typing import Any, Dict, Optional

try:
    import tomllib                  # Python 3.11+
except ImportError:
    try:
        import tomli as tomllib     # type: ignore[no-redef]
    except ImportError:
        tomllib = None              # type: ignore[assignment]

_DEFAULTS: Dict[str, Any] = {
    "db_path": str(Path.home() / ".taskflow" / "tasks.db"),
    "default_priority": "medium",
    "auth": {"provider": "noop", "ldap": {"server": "", "base_dn": "", "bind_dn": "", "user_filter": "(uid={username})", "timeout": 10}},
    "display": {
        "show_done": False,
        "max_title_length": 80,
        "date_format": "%Y-%m-%d",
        "theme": "default",
    },
    "notifications": {
        "enabled": False,
        "overdue_check_interval": 3600,
    },
}

_SEARCH_PATHS = [
    Path.home() / ".taskflow" / "config.toml",
    Path(".taskflow.toml"),
    Path("taskflow.toml"),
]


class Config:
    """Read-only view of the merged application configuration."""

    def __init__(self, path: Optional[Path] = None) -> None:
        import copy
        self._data: Dict[str, Any] = copy.deepcopy(_DEFAULTS)
        resolved = path or self._locate()
        if resolved and resolved.is_file():
            self._load(resolved)

    @staticmethod
    def _locate() -> Optional[Path]:
        return next((p for p in _SEARCH_PATHS if p.is_file()), None)

    def _load(self, path: Path) -> None:
        if tomllib is None:
            return
        with open(path, "rb") as fh:
            overrides = tomllib.load(fh)
        _deep_merge(self._data, overrides)

    def get(self, dotted_key: str, default: Any = None) -> Any:
        node: Any = self._data
        for part in dotted_key.split("."):
            if not isinstance(node, dict):
                return default
            node = node.get(part, default)
        return node

    @property
    def db_path(self) -> Path:
        return Path(self.get("db_path", _DEFAULTS["db_path"]))


def _deep_merge(base: dict, overlay: dict) -> None:
    for key, value in overlay.items():
        if key in base and isinstance(base[key], dict) and isinstance(value, dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value


_instance: Optional[Config] = None


def get_config() -> Config:
    """Return the process-wide Config singleton."""
    global _instance
    if _instance is None:
        _instance = Config()
    return _instance
