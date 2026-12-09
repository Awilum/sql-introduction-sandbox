"""Button and layout checks at the terminal sizes the book recommends."""

from __future__ import annotations

import pytest
from conftest import open_app, run

from textual.widgets import Button

from sql_intro_sandbox.theme import PAPER, TERRACOTTA

SIZES = [(80, 24), (100, 30), (120, 40)]
TABS = ["tab-overview", "tab-browse", "tab-console", "tab-examples", "tab-schema"]


def _visible_buttons(app):
    return [button for button in app.query(Button) if button.display and button.region.width > 0]


@pytest.mark.parametrize("size", SIZES)
def test_visible_buttons_fit_their_labels(settings, size):
    async def scenario():
        async with open_app(settings, size=size) as (app, pilot):
            for tab_id in TABS:
                app.navigate_to(tab_id)
                await pilot.pause()
                buttons = _visible_buttons(app)
                if tab_id != "tab-schema":
                    assert buttons, tab_id
                for button in buttons:
                    label = str(button.label)
                    assert button.region.width > 0, (tab_id, button.id)
                    # Border and line padding aside, the whole label must fit.
                    assert button.content_region.width >= len(label), (
                        tab_id,
                        button.id,
                        label,
                        button.content_region.width,
                    )
                    assert button.region.right <= app.size.width, (tab_id, button.id)

    run(scenario())


@pytest.mark.parametrize("size", SIZES)
def test_buttons_are_centered(settings, size):
    async def scenario():
        async with open_app(settings, size=size) as (app, pilot):
            for tab_id in TABS:
                app.navigate_to(tab_id)
                await pilot.pause()
                for button in _visible_buttons(app):
                    assert button.styles.content_align[0] == "center", (tab_id, button.id)
                    assert button.styles.text_align == "center", (tab_id, button.id)

    run(scenario())


def test_no_pane_overflows_the_terminal(settings):
    async def scenario():
        async with open_app(settings, size=(80, 24)) as (app, pilot):
            for tab_id in TABS:
                app.navigate_to(tab_id)
                await pilot.pause()
                pane = app.query_one(f"#{tab_id.replace('tab-', '')}-pane")
                assert pane.region.width <= app.size.width
                assert pane.region.height > 0

    run(scenario())


def test_examples_actions_stay_reachable_at_80_columns(settings):
    async def scenario():
        async with open_app(settings, size=(80, 24)) as (app, pilot):
            app.navigate_to("tab-examples")
            await pilot.pause()
            for selector in ("#example-run", "#example-load", "#example-copy", "#example-load-topic"):
                button = app.query_one(selector)
                assert button.display
                assert button.region.height == 3, selector
                assert button.region.width > 0, selector

    run(scenario())


def test_brandbook_palette_is_applied(settings):
    async def scenario():
        async with open_app(settings, size=(120, 40)) as (app, pilot):
            app.navigate_to("tab-console")
            await pilot.pause()
            assert app.screen.styles.background.hex.lower() == PAPER
            assert app.query_one("#console-run").styles.background.hex.lower() == TERRACOTTA
            # Only the primary action is filled with terracotta.
            assert app.query_one("#console-clear").styles.background.hex.lower() != TERRACOTTA

    run(scenario())
