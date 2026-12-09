"""The Examples browser: selection, running, loading, copying and topic scripts."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from conftest import open_app, query_rows, render_text, run

from sql_intro_sandbox import queries
from sql_intro_sandbox.config import Settings
from sql_intro_sandbox.examples import load_examples, primary_statement, topic_script
from sql_intro_sandbox.screens.examples import ExamplesPane
from sql_intro_sandbox.theme import TERRACOTTA
from sql_intro_sandbox.widgets.sql_editor import SqlEditor

ACTIONS = ("#example-run", "#example-load", "#example-copy", "#example-load-topic")


def _example(app, example_id: str):
    return next(item for item in app.examples if item.id == example_id)


def test_selecting_an_example_updates_the_details_panel(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()

            from textual.widgets import ListView

            examples = app.query_one("#example-list", ListView)
            examples.index = 1
            await pilot.pause()
            target = app.examples[1]

            detail = render_text(app.query_one("#example-detail"))
            assert target.title in detail
            assert target.description in detail
            assert target.objective in detail
            assert "SELECT" in detail.upper()
            assert app.query_one(ExamplesPane)._selected.id == target.id

    run(scenario())


def test_clicking_an_example_selects_it(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)
            items = app.query_one("#example-list").children
            await pilot.click(items[2])
            await pilot.pause()
            assert pane._selected.id == app.examples[2].id
            # The action buttons follow the newly selected example.
            assert not app.query_one("#example-run").disabled
            assert not app.query_one("#example-load").disabled
            assert not app.query_one("#example-copy").disabled

    run(scenario())


def test_switching_topics_changes_the_example_list(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)

            from textual.widgets import ListView

            example_list = app.query_one("#example-list", ListView)
            assert len(example_list.children) == 4

            app.query_one("#topic-list", ListView).index = 4
            await pilot.pause()
            assert len(example_list.children) == 7
            assert pane._selected.topic_name == "Grouping"
            assert "EXAMPLES (7)" in render_text(app.query_one("#example-heading"))

    run(scenario())


def test_selected_topic_and_example_are_highlighted(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            from textual.widgets import ListView

            topic_list = app.query_one("#topic-list", ListView)
            topic_list.index = 1
            await pilot.pause()
            topic_item = topic_list.highlighted_child
            assert topic_item is not None
            assert topic_item.has_class("-highlight")
            assert TERRACOTTA in app.export_screenshot()

            example_list = app.query_one("#example-list", ListView)
            await pilot.pause()
            example_item = example_list.highlighted_child
            assert example_item is not None
            assert example_item.has_class("-highlight")
            assert TERRACOTTA in app.export_screenshot()

            # Moving to another topic must move the example selection with it
            # and must never leave a stale highlight behind.
            topic_list.index = 3
            await pilot.pause()
            example_list = app.query_one("#example-list", ListView)
            new_example = example_list.highlighted_child
            assert new_example is not None
            assert new_example.has_class("-highlight")
            assert TERRACOTTA in app.export_screenshot()
            assert new_example.example.topic_slug == app.topics[3].slug

    run(scenario())


def test_selection_highlight_tracks_keyboard_mouse_and_focus(settings):
    async def scenario():
        async with open_app(settings, size=(120, 40)) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            from textual.widgets import Button, ListView

            topic_list = app.query_one("#topic-list", ListView)
            example_list = app.query_one("#example-list", ListView)
            pane = app.query_one(ExamplesPane)

            # Keyboard movement updates the highlight immediately.
            topic_list.focus()
            await pilot.pause()
            await pilot.press("down")
            await pilot.pause()
            assert topic_list.highlighted_child is not None
            assert topic_list.highlighted_child.has_class("-highlight")
            assert topic_list.index == 1

            example_list.focus()
            await pilot.pause()
            await pilot.press("down")
            await pilot.pause()
            keyboard_choice = example_list.highlighted_child
            assert keyboard_choice is not None
            assert keyboard_choice.has_class("-highlight")
            assert keyboard_choice.example.id == pane._selected.id

            # Mouse selection replaces it; details follow the highlighted item.
            first = example_list.children[0]
            await pilot.click(first)
            await pilot.pause()
            clicked = example_list.highlighted_child
            assert clicked is not None
            assert clicked.has_class("-highlight")
            assert clicked.example.id == pane._selected.id
            assert render_text(app.query_one("#example-detail")).count(pane._selected.title) >= 1

            # Selection survives focus moving to another control or back again.
            app.query_one("#example-run", Button).focus()
            await pilot.pause()
            assert topic_list.highlighted_child.has_class("-highlight")
            assert example_list.highlighted_child.has_class("-highlight")
            example_list.focus()
            await pilot.pause()
            assert topic_list.highlighted_child.has_class("-highlight")
            assert example_list.highlighted_child.has_class("-highlight")

    run(scenario())


def test_selection_is_remembered_per_topic(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)
            pane.select_example("select-distinct-cities")
            await pilot.pause()
            assert pane._selected.id == "select-distinct-cities"

            from textual.widgets import ListView

            app.query_one("#topic-list", ListView).index = 1
            await pilot.pause()
            app.query_one("#topic-list", ListView).index = 0
            await pilot.pause()
            assert pane._selected.id == "select-distinct-cities"

    run(scenario())


def test_run_example_shows_rows_without_touching_the_editor(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            app.query_one(ExamplesPane).select_example("select-all-players")
            await pilot.pause()

            await pilot.click("#example-run")
            await app.workers.wait_for_complete()
            await pilot.pause()

            assert app.tabs.active == "tab-examples"
            columns, rows = query_rows(app, "#example-results-table")
            assert rows == 50
            assert columns[0] == "id"
            status = render_text(app.query_one("#example-result-status"))
            assert "50 row(s)" in status
            assert "ms" in status
            # The console editor keeps exactly what the user typed.
            assert app.query_one(SqlEditor).text == queries.STARTING_QUERY

    run(scenario())


def test_run_example_reports_sql_errors(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            app.run_example("SELEC * FROM players")
            await app.workers.wait_for_complete()
            await pilot.pause()

            status = render_text(app.query_one("#example-result-status"))
            assert "SQL error" in status
            assert "Traceback" not in status

    run(scenario())


def test_copy_sql_puts_the_example_on_the_clipboard(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)
            pane.select_example("filter-without-guild")
            await pilot.pause()

            await pilot.click("#example-copy")
            await pilot.pause()

            target = _example(app, "filter-without-guild")
            assert app.clipboard == target.sql
            assert "copied" in render_text(app.query_one("#example-result-status")).lower()

    run(scenario())


def test_load_all_topic_examples_fills_the_editor_in_order(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)
            pane.select_topic("02-sorting")
            await pilot.pause()

            await pilot.click("#example-load-topic")
            await pilot.pause()

            assert app.tabs.active == "tab-console"
            text = app.query_one(SqlEditor).text
            topic = next(item for item in app.topics if item.slug == "02-sorting")
            assert text == topic_script(topic)
            positions = [text.index(example.title) for example in topic.examples]
            assert positions == sorted(positions)
            for example in topic.examples:
                assert primary_statement(example) in text
            # Loading a topic never runs it.
            assert query_rows(app)[1] == 0

    run(scenario())


def test_stale_selection_cannot_be_run_after_the_topic_changes(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)
            pane.select_example("select-all-players")
            await pilot.pause()

            from textual.widgets import ListView

            app.query_one("#topic-list", ListView).index = 5
            await pilot.pause()

            await pilot.click("#example-run")
            await app.workers.wait_for_complete()
            await pilot.pause()

            # The aggregate example returns one row, not the 50 players.
            assert query_rows(app, "#example-results-table")[1] == 1
            assert pane._selected.topic_slug == "06-aggregate-functions"

    run(scenario())


def test_actions_are_disabled_without_examples(tmp_path, monkeypatch, settings):
    assets = tmp_path / "assets"
    (assets / "database").mkdir(parents=True)
    shutil.copyfile(settings.canonical_db, assets / "database" / "sql-introduction.sqlite")
    (assets / "examples").mkdir()
    monkeypatch.setenv("SQL_INTRO_SANDBOX_ASSETS", str(assets))
    bare = Settings.load()

    async def scenario():
        async with open_app(bare) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            for selector in ACTIONS:
                assert app.query_one(selector).disabled, selector
            detail = render_text(app.query_one("#example-detail"))
            assert "No examples" in detail

    run(scenario())


def test_packaged_examples_match_the_source_assets(settings):
    examples = load_examples(settings.examples_dir)
    assert len(examples) == 26
    assert all(example.source.endswith(".sql") for example in examples)


def test_packaged_examples_match_the_database_repository(settings):
    """The bundled copies must not drift from the canonical SQL Introduction Database."""
    source_dir = (
        Path(__file__).resolve().parents[2] / "sql-introduction-database" / "examples"
    )
    if not source_dir.is_dir():
        pytest.skip("SQL Introduction Database checkout not available")

    packaged = {p.name: p.read_bytes() for p in sorted(settings.examples_dir.glob("*.sql"))}
    source = {p.name: p.read_bytes() for p in sorted(source_dir.glob("*.sql"))}
    assert set(packaged) == set(source)
    for name, content in source.items():
        assert packaged[name] == content, f"{name} drifted from the database repository"
