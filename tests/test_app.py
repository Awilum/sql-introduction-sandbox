"""Behavioural tests for the Textual application (real DB, real widgets)."""

from __future__ import annotations

import hashlib

from conftest import open_app, query_rows, render_text, run, run_query

from sql_intro_sandbox.widgets.player_details import PlayerDetails
from sql_intro_sandbox.widgets.schema_view import SchemaView

TABS = {
    "tab-overview": "#overview-pane",
    "tab-browse": "#browse-pane",
    "tab-console": "#console-pane",
    "tab-examples": "#examples-pane",
    "tab-schema": "#schema-pane",
}

INSERT_SQL = (
    "INSERT INTO players (nickname, email, city, level, rating, registration_date) "
    "VALUES ('TerminalTester', 'terminal@example.com', 'Москва', 10, 1000, '2026-01-01')"
)


def test_app_starts(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            assert app.is_running
            assert app.tabs.active == "tab-overview"
            assert settings.workspace_db.is_file()
            await pilot.pause()

    run(scenario())


def test_all_main_sections_open(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            for tab_id, pane_selector in TABS.items():
                app.tabs.active = tab_id
                await pilot.pause()
                assert app.tabs.active == tab_id
                pane = app.query_one(pane_selector)
                assert pane.display, pane_selector
                assert pane.region.width > 0, pane_selector

    run(scenario())


def test_overview_reports_live_statistics(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            await pilot.pause()
            text = render_text(app.query_one("#overview-body"))
            assert "SQL Introduction Sandbox" in text
            assert "50" in text
            assert "14" in text
            assert "SQLite" in text
            assert "Dataset version" in text
            assert settings.dataset_version in text
            assert str(settings.workspace_db) in text

    run(scenario())


def test_browse_shows_the_real_rows(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-browse"
            await pilot.pause()
            assert query_rows(app, "#browse-table")[1] == 50
            count_text = render_text(app.query_one("#browse-count"))
            assert "50 players" in count_text

    run(scenario())


def test_row_selection_shows_player_details(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-browse"
            await pilot.pause()
            table = app.query_one("#browse-table")
            table.move_cursor(row=2)
            await pilot.pause()
            details = render_text(app.query_one(PlayerDetails))
            assert "ThunderStrike" in details
            assert "Новосибирск" in details
            assert "Diamond" in details

    run(scenario())


def test_browse_search_and_null_display(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-browse"
            await pilot.pause()
            from textual.widgets import Input

            app.query_one("#browse-search", Input).value = "Казань"
            await pilot.pause()
            assert query_rows(app, "#browse-table")[1] == 2
            count = render_text(app.query_one("#browse-count"))
            assert "2 of 50" in count

            app.query_one("#browse-search", Input).value = "no such player"
            await pilot.pause()
            assert query_rows(app, "#browse-table")[1] == 0
            assert "0 of 50" in render_text(app.query_one("#browse-count"))

    run(scenario())


def test_console_executes_select_and_shows_results(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(
                app,
                pilot,
                "SELECT nickname, rating FROM players ORDER BY rating DESC LIMIT 3",
            )
            columns, rows = query_rows(app)
            assert columns == ["nickname", "rating"]
            assert rows == 3
            status = render_text(app.query_one("#console-status"))
            assert "3 row(s)" in status
            assert "ms" in status

    run(scenario())


def test_invalid_sql_shows_a_useful_error(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(app, pilot, "SELEC * FROM players")
            status = render_text(app.query_one("#console-status"))
            assert "SQL error" in status
            assert "syntax error" in status
            assert "Traceback" not in status
            assert query_rows(app)[1] == 0

    run(scenario())


def test_insert_update_delete_in_workspace(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(app, pilot, INSERT_SQL)
            assert "1 row(s) affected" in render_text(app.query_one("#console-status"))
            assert app.database.execute("SELECT COUNT(*) FROM players").rows == [(51,)]

            await run_query(
                app,
                pilot,
                "UPDATE players SET level = 11 WHERE nickname = 'TerminalTester'",
            )
            assert app.database.execute(
                "SELECT level FROM players WHERE nickname = 'TerminalTester'"
            ).rows == [(11,)]

            await run_query(app, pilot, "DELETE FROM players WHERE nickname = 'TerminalTester'")
            assert app.database.execute("SELECT COUNT(*) FROM players").rows == [(50,)]

    run(scenario())


def test_create_table_and_ddl_feedback(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(app, pilot, "CREATE TABLE archive (id INTEGER PRIMARY KEY)")
            status = render_text(app.query_one("#console-status"))
            assert "executed successfully" in status
            assert "archive" in app.database.stats().tables

    run(scenario())


def test_schema_refresh_reflects_changes(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(app, pilot, "ALTER TABLE players ADD COLUMN arena TEXT")
            app.tabs.active = "tab-schema"
            await pilot.pause()
            schema = app.query_one(SchemaView)
            keys = [key.value for key in schema.rows.keys()]
            assert "arena" in keys
            assert "win_rate" in keys

    run(scenario())


def test_examples_load_from_the_bundled_sql_files(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-examples"
            await pilot.pause()
            from textual.widgets import ListView

            items = app.query_one("#topic-list", ListView).children
            assert len(items) == 6
            assert len(app.examples) == 26
            assert app.examples[0].title == "Select all players"

    run(scenario())


def test_example_query_executes(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-examples"
            await pilot.pause()
            await pilot.click("#example-run")
            await app.workers.wait_for_complete()
            await pilot.pause()
            assert app.tabs.active == "tab-examples"
            columns, rows = query_rows(app, "#example-results-table")
            assert rows == 50
            assert columns[0] == "id"

    run(scenario())


def test_reset_restores_the_dataset_and_leaves_bundled_file_untouched(settings):
    canonical_hash = hashlib.sha256(settings.canonical_db.read_bytes()).hexdigest()

    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(app, pilot, INSERT_SQL)
            app.action_reset_database()
            await pilot.pause()
            await pilot.click("#confirm-ok")
            await pilot.pause()
            assert app.database.execute("SELECT COUNT(*) FROM players").rows == [(50,)]
            assert app.database.execute(
                "SELECT nickname FROM players WHERE nickname = 'TerminalTester'"
            ).rows == []
            assert hashlib.sha256(settings.canonical_db.read_bytes()).hexdigest() == canonical_hash

    run(scenario())


def test_workspace_survives_a_restart(settings):
    async def first_run():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await run_query(app, pilot, INSERT_SQL)
            assert app.database.execute("SELECT COUNT(*) FROM players").rows == [(51,)]

    async def second_run():
        async with open_app(settings) as (app, pilot):
            await pilot.pause()
            assert app.database.execute("SELECT COUNT(*) FROM players").rows == [(51,)]

    run(first_run())
    run(second_run())

    import sqlite3

    connection = sqlite3.connect(settings.canonical_db)
    try:
        assert connection.execute("SELECT COUNT(*) FROM players").fetchone()[0] == 50
    finally:
        connection.close()


def test_ui_remains_usable_when_resized(settings):
    async def scenario():
        async with open_app(settings, size=(150, 45)) as (app, pilot):
            await pilot.resize_terminal(60, 22)
            await pilot.pause()
            assert app.size.width == 60
            app.tabs.active = "tab-console"
            await pilot.pause()
            await run_query(app, pilot, "SELECT nickname FROM players LIMIT 2")
            assert query_rows(app)[1] == 2

    run(scenario())


def test_shortcuts_do_not_break_editing(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await pilot.pause()
            from sql_intro_sandbox.widgets.sql_editor import SqlEditor

            editor = app.query_one(SqlEditor)
            editor.focus()
            await pilot.pause()
            await pilot.press("?")
            await pilot.press("q")
            await pilot.press("l")
            await pilot.pause()
            assert "?ql" in editor.text

            editor.text = "SELECT nickname FROM players LIMIT 1"
            await pilot.pause()
            await pilot.press("ctrl+enter")
            await app.workers.wait_for_complete()
            await pilot.pause()
            assert query_rows(app)[1] == 1
            assert app.is_running

    run(scenario())


def test_f5_runs_the_query(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.tabs.active = "tab-console"
            await pilot.pause()
            from sql_intro_sandbox.widgets.sql_editor import SqlEditor

            app.query_one(SqlEditor).text = "SELECT COUNT(*) AS total FROM players"
            await pilot.pause()
            await pilot.press("f5")
            await app.workers.wait_for_complete()
            await pilot.pause()
            assert query_rows(app)[1] == 1
            assert "1 row(s)" in render_text(app.query_one("#console-status"))

    run(scenario())


def test_help_screen_opens_and_closes(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            await pilot.press("f1")
            await pilot.pause()
            assert app.screen.__class__.__name__ == "HelpScreen"
            assert "Keyboard shortcuts" in render_text(app.screen.query_one("#help-title"))
            assert "Ctrl+Enter" in render_text(app.screen.query_one("#help-body"))
            await pilot.press("escape")
            await pilot.pause()
            assert app.screen.__class__.__name__ != "HelpScreen"

    run(scenario())
