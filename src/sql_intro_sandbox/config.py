"""Configuration, bundled assets and cross-platform paths.

The application ships its own database and examples as package assets, so it
never assumes a repository checkout, a working directory or a network
connection. Assets are located in this order:

1. ``SQL_INTRO_SANDBOX_ASSETS`` environment variable (a directory containing
   ``database/``, ``examples/`` and ``database-manifest.json``),
2. the installed package's ``assets/`` directory,
3. ``<package>/assets`` next to this module, for a plain source checkout.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Optional

from platformdirs import user_data_dir, user_log_dir

APP_DIR_SLUG = "sql-introduction-sandbox"
DEFAULT_ROW_LIMIT = 500
CANONICAL_DB_NAME = "sql-introduction.sqlite"
WORKSPACE_DB_NAME = "workspace.sqlite"
MANIFEST_NAME = "database-manifest.json"

_ENV_ASSETS = "SQL_INTRO_SANDBOX_ASSETS"
_ENV_HOME = "SQL_INTRO_SANDBOX_HOME"
_ENV_ROW_LIMIT = "SQL_INTRO_SANDBOX_ROW_LIMIT"


class ConfigError(RuntimeError):
    """Raised when the bundled assets cannot be located."""


def _package_assets() -> Optional[Path]:
    """Return the installed package's assets directory, when it exists."""
    try:
        root = resources.files("sql_intro_sandbox").joinpath("assets")
        path = Path(str(root))
    except (ModuleNotFoundError, TypeError):  # pragma: no cover - unusual installs
        path = Path(__file__).resolve().parent / "assets"
    return path if path.is_dir() else None


def _candidate_assets() -> list[Path]:
    candidates: list[Path] = []
    override = os.environ.get(_ENV_ASSETS)
    if override:
        candidates.append(Path(override).expanduser())
    package_assets = _package_assets()
    if package_assets is not None:
        candidates.append(package_assets)
    candidates.append(Path(__file__).resolve().parent / "assets")
    return list(dict.fromkeys(candidates))


def find_assets() -> Path:
    """Return the assets directory that contains the bundled database."""
    for candidate in _candidate_assets():
        if (candidate / "database" / CANONICAL_DB_NAME).is_file():
            return candidate
    searched = "\n  ".join(str(path) for path in _candidate_assets())
    raise ConfigError(
        "Could not find the bundled database "
        f"database/{CANONICAL_DB_NAME}.\nSearched:\n  {searched}\n\n"
        "Reinstall the package, or set "
        f"{_ENV_ASSETS} to a directory containing database/, examples/ "
        "and database-manifest.json.\n"
        "Maintainers can regenerate the bundle with:\n"
        "  python scripts/sync_database_assets.py"
    )


def app_data_dir() -> Path:
    """Return the writable application data directory."""
    override = os.environ.get(_ENV_HOME)
    if override:
        return Path(override).expanduser()
    return Path(user_data_dir(APP_DIR_SLUG))


def app_log_dir() -> Path:
    """Return the diagnostic log directory."""
    override = os.environ.get(_ENV_HOME)
    if override:
        return Path(override).expanduser() / "logs"
    return Path(user_log_dir(APP_DIR_SLUG))


def _row_limit() -> int:
    raw = os.environ.get(_ENV_ROW_LIMIT)
    if not raw:
        return DEFAULT_ROW_LIMIT
    try:
        value = int(raw)
    except ValueError:
        return DEFAULT_ROW_LIMIT
    return value if value > 0 else DEFAULT_ROW_LIMIT


def read_manifest(assets_root: Path) -> dict:
    """Read the generated asset manifest, tolerating a missing file."""
    path = assets_root / MANIFEST_NAME
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


@dataclass(frozen=True)
class Settings:
    """Resolved paths and display limits for one application run."""

    assets_root: Path
    canonical_db: Path
    data_dir: Path
    workspace_db: Path
    log_dir: Path
    row_limit: int = DEFAULT_ROW_LIMIT
    dataset_version: str = ""
    dataset_revision: str = ""

    @property
    def examples_dir(self) -> Path:
        return self.assets_root / "examples"

    @property
    def manifest_path(self) -> Path:
        return self.assets_root / MANIFEST_NAME

    @property
    def log_file(self) -> Path:
        return self.log_dir / "sql-introduction-sandbox.log"

    @classmethod
    def load(cls) -> "Settings":
        root = find_assets()
        manifest = read_manifest(root)
        return cls(
            assets_root=root,
            canonical_db=root / "database" / CANONICAL_DB_NAME,
            data_dir=app_data_dir(),
            workspace_db=app_data_dir() / WORKSPACE_DB_NAME,
            log_dir=app_log_dir(),
            row_limit=_row_limit(),
            dataset_version=str(manifest.get("dataset_version", "")),
            dataset_revision=str(manifest.get("source_revision", "")),
        )

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir.mkdir(parents=True, exist_ok=True)
