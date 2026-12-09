"""Shared fixtures for the SQL Introduction Sandbox test suite."""

from __future__ import annotations

import asyncio
import io
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator, Awaitable, TypeVar

import pytest
from rich.console import Console

from sql_intro_sandbox.config import Settings
from sql_intro_sandbox.database import Database

T = TypeVar("T")

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo_root() -> Path:
    return REPO_ROOT


@pytest.fixture
def settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Settings:
    """Isolated settings with a temporary workspace, never the user's app data."""
    monkeypatch.setenv("SQL_INTRO_SANDBOX_HOME", str(tmp_path / "appdata"))
    monkeypatch.delenv("SQL_INTRO_SANDBOX_ASSETS", raising=False)
    resolved = Settings.load()
    resolved.ensure_directories()
    return resolved


@pytest.fixture
def database(settings: Settings) -> Database:
    db = Database(settings)
    db.ensure_workspace()
    return db


def run(coroutine: Awaitable[T]) -> T:
    """Run a coroutine in a fresh event loop (no pytest-asyncio dependency)."""
    return asyncio.run(coroutine)  # type: ignore[arg-type]


@asynccontextmanager
async def open_app(settings: Settings, size: tuple[int, int] = (150, 45)) -> AsyncIterator:
    """Launch the Textual app headlessly and yield ``(app, pilot)``."""
    from sql_intro_sandbox.app import SqlIntroSandboxApp

    app = SqlIntroSandboxApp(settings)
    async with app.run_test(size=size) as pilot:
        await pilot.pause()
        yield app, pilot


async def run_query(app, pilot, sql: str) -> None:
    """Type a statement into the console, run it and wait for the worker."""
    from sql_intro_sandbox.screens.console import ConsolePane

    app.query_one(ConsolePane).set_sql(sql)
    await pilot.pause()
    app.action_run_query()
    await app.workers.wait_for_complete()
    await pilot.pause()


def render_text(widget) -> str:
    """Render any Static content (Text, Table, Group) to plain text."""
    output = io.StringIO()
    console = Console(
        file=output,
        width=200,
        force_terminal=False,
        color_system=None,
        legacy_windows=False,
    )
    console.print(widget.content)
    return output.getvalue()


def query_rows(app, selector: str = "#console-results-table"):
    """Read the visible result table: (column keys, row count)."""
    from textual.widgets import DataTable

    table = app.query_one(selector, DataTable)
    return [column.key.value for column in table.columns.values()], table.row_count
