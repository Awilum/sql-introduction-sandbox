"""Command-line entry point: ``sql-introduction-sandbox`` / ``python -m sql_intro_sandbox``."""

from __future__ import annotations

import argparse
import logging
import logging.handlers
import sqlite3
import sys
from typing import Optional, Sequence

from . import APP_NAME, __version__
from .config import ConfigError, Settings
from .database import Database, DatabaseError, WorkspaceError

logger = logging.getLogger("sql_intro_sandbox")


def _configure_logging(settings: Settings) -> None:
    try:
        settings.log_dir.mkdir(parents=True, exist_ok=True)
        handler = logging.handlers.RotatingFileHandler(
            settings.log_file, maxBytes=512_000, backupCount=2, encoding="utf-8"
        )
    except OSError:
        return
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    )
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sql-introduction-sandbox",
        description=(
            "SQL Introduction Sandbox — a free, offline terminal SQL playground "
            "for the Players educational database, built with Textual and SQLite."
        ),
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="show the application, Python and SQLite versions and exit",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="replace the writable workspace with a clean copy of the bundled database",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="skip the confirmation prompt used by --reset",
    )
    return parser


def _confirm_reset(settings: Settings) -> bool:
    print("This will replace the writable workspace database:")
    print(f"  {settings.workspace_db}")
    print("with a clean copy of the bundled database.")
    print("Custom tables, inserted records and all modifications will be lost.")
    print("The bundled database file is not modified.\n")
    try:
        answer = input("Continue? [y/N] ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print()
        return False
    return answer in {"y", "yes"}


def _reset(settings: Settings, assume_yes: bool) -> int:
    if not assume_yes and not _confirm_reset(settings):
        print("Reset cancelled. Nothing was changed.")
        return 0
    database = Database(settings)
    try:
        # Create the workspace first when it does not exist yet, so that a
        # fresh install can be reset without an error.
        database.ensure_workspace()
        database.reset_workspace()
    except DatabaseError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"Workspace restored: {settings.workspace_db}")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print(f"{APP_NAME} {__version__}")
        print(f"Python {sys.version.split()[0]}")
        print(f"SQLite {sqlite3.sqlite_version}")
        return 0

    try:
        settings = Settings.load()
    except ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    _configure_logging(settings)

    if args.reset:
        return _reset(settings, assume_yes=args.yes)

    database = Database(settings)
    try:
        database.ensure_workspace()
    except WorkspaceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print(f"\nDiagnostics are written to: {settings.log_file}", file=sys.stderr)
        return 1

    try:
        from .app import SqlIntroSandboxApp
    except ImportError as exc:  # pragma: no cover - dependency problem
        print(
            "error: the terminal interface requires Textual.\n"
            f"Details: {exc}\n\n"
            "Install the project with:\n"
            "  python -m pip install -e .",
            file=sys.stderr,
        )
        return 1

    try:
        SqlIntroSandboxApp(settings, database).run()
    except Exception as exc:  # noqa: BLE001 - top-level recovery
        logger.exception("Fatal application error")
        print(f"\nerror: {exc}", file=sys.stderr)
        print(f"Diagnostics are written to: {settings.log_file}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
