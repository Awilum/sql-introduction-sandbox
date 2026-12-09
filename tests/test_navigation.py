"""Navigation between the SQL Console and the Examples browser."""

from __future__ import annotations

from conftest import open_app, query_rows, render_text, run

from sql_intro_sandbox import queries
from sql_intro_sandbox.screens.examples import ExamplesPane
from sql_intro_sandbox.widgets.sql_editor import SqlEditor


def test_open_examples_button_switches_the_visible_tab(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-console")
            await pilot.pause()
            assert app.tabs.active == "tab-console"

            await pilot.click("#console-examples")
            await pilot.pause()

            assert app.tabs.active == "tab-examples"
            pane = app.query_one("#examples-pane")
            assert pane.display
            assert pane.region.width > 0
            # Focus must move too, otherwise Textual returns to the old pane.
            assert app.focused is app.query_one("#example-list")

    run(scenario())


def test_keyboard_opens_examples(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-console")
            await pilot.pause()
            await pilot.press("ctrl+e")
            await pilot.pause()
            assert app.tabs.active == "tab-examples"
            assert app.query_one("#examples-pane").region.width > 0

    run(scenario())


def test_tab_bar_keyboard_navigation_returns_to_the_console(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-console")
            await pilot.pause()
            await pilot.press("ctrl+e")
            await pilot.pause()

            tabs = app.query_one("ContentTabs")
            tabs.focus()
            await pilot.pause()
            await pilot.press("left")
            await pilot.pause()

            assert app.tabs.active == "tab-console"
            assert app.query_one("#console-pane").region.width > 0

    run(scenario())


def test_editor_text_survives_a_visit_to_examples(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-console")
            await pilot.pause()
            editor = app.query_one(SqlEditor)
            editor.text = "SELECT city FROM players WHERE guild IS NULL;"
            await pilot.pause()

            await pilot.click("#console-examples")
            await pilot.pause()
            assert editor.text == "SELECT city FROM players WHERE guild IS NULL;"

            app.navigate_to("tab-console")
            await pilot.pause()
            assert editor.text == "SELECT city FROM players WHERE guild IS NULL;"
            assert app.tabs.active == "tab-console"

    run(scenario())


def test_load_example_returns_to_the_console_with_exact_sql(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            pane = app.query_one(ExamplesPane)
            target = next(item for item in app.examples if item.id == "sort-by-rating-desc")
            pane.select_example(target.id)
            await pilot.pause()

            await pilot.click("#example-load")
            await pilot.pause()

            assert app.tabs.active == "tab-console"
            assert app.query_one("#console-pane").display
            assert app.query_one(SqlEditor).text == target.sql
            assert app.focused is app.query_one(SqlEditor)
            # Loading never runs the query.
            assert query_rows(app)[1] == 0

    run(scenario())


def test_console_starting_query_is_preserved_until_replaced(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-console")
            await pilot.pause()
            assert app.query_one(SqlEditor).text == queries.STARTING_QUERY
            app.show_examples()
            await pilot.pause()
            app.show_console()
            await pilot.pause()
            assert app.query_one(SqlEditor).text == queries.STARTING_QUERY

    run(scenario())


def test_examples_screen_reports_the_number_of_examples(settings):
    async def scenario():
        async with open_app(settings) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            from textual.widgets import ListView

            topics = app.query_one("#topic-list", ListView).children
            assert len(topics) == 6
            heading = render_text(app.query_one("#example-heading"))
            assert "EXAMPLES (4)" in heading

    run(scenario())
