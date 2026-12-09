#!/usr/bin/env python3
"""Regenerate the documentation screenshots with Textual's SVG export.

    python scripts/capture_screenshots.py

The script launches the real application headlessly, visits every section and
writes ``docs/images/*.svg``. It uses a temporary application home, so the
user's workspace is never touched.
"""

from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "docs" / "images"
SIZE = (120, 40)

SECTIONS = (
    ("overview", "tab-overview"),
    ("browse", "tab-browse"),
    ("console", "tab-console"),
    ("examples", "tab-examples"),
    ("schema", "tab-schema"),
)


async def capture() -> None:
    os.environ["SQL_INTRO_SANDBOX_HOME"] = str(Path(tempfile.mkdtemp()) / "appdata")
    sys.path.insert(0, str(ROOT / "src"))

    from sql_intro_sandbox.app import SqlIntroSandboxApp
    from sql_intro_sandbox.config import Settings
    from sql_intro_sandbox.screens.examples import ExamplesPane

    settings = Settings.load()
    settings.ensure_directories()
    IMAGES.mkdir(parents=True, exist_ok=True)

    app = SqlIntroSandboxApp(settings)
    async with app.run_test(size=SIZE) as pilot:
        await pilot.pause()

        for name, tab_id in SECTIONS:
            app.navigate_to(tab_id)
            await pilot.pause()
            if tab_id == "tab-console":
                await run_console_query(app, pilot)
            if tab_id == "tab-examples":
                await show_example(app, pilot, ExamplesPane)
            (IMAGES / f"{name}.svg").write_text(app.export_screenshot(), encoding="utf-8")
            print(f"wrote docs/images/{name}.svg")


async def run_console_query(app, pilot) -> None:
    from sql_intro_sandbox.screens.console import ConsolePane

    app.query_one(ConsolePane).set_sql(
        "SELECT nickname, city, level, rating\nFROM players\nORDER BY rating DESC\nLIMIT 6;"
    )
    await pilot.pause()
    app.action_run_query()
    await app.workers.wait_for_complete()
    await pilot.pause()


async def show_example(app, pilot, pane_type) -> None:
    pane = app.query_one(pane_type)
    pane.select_example("group-having-more-than-ten")
    await pilot.pause()
    app.run_example(pane._selected.sql)
    await app.workers.wait_for_complete()
    await pilot.pause()


if __name__ == "__main__":
    asyncio.run(capture())
