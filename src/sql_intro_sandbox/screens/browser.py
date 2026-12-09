"""Browse screen: the players table with search and a detail panel."""

from __future__ import annotations

from typing import Any

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, DataTable, Input, Static

from ..theme import LABEL, TERRACOTTA
from ..widgets.player_details import PlayerDetails
from ..widgets.result_table import format_cell


class BrowsePane(Vertical):
    """Interactive table browser for the `players` table."""

    def __init__(self, id: str | None = None) -> None:
        super().__init__(id=id)
        self._columns: list[str] = []
        self._rows: list[tuple[Any, ...]] = []

    def compose(self) -> ComposeResult:
        yield Horizontal(
            Input(placeholder="Search nickname, city, guild, rank…", id="browse-search"),
            Button("Refresh", id="browse-refresh"),
            id="browse-toolbar",
        )
        yield Static("", id="browse-count")
        yield Horizontal(
            DataTable(id="browse-table", cursor_type="row", zebra_stripes=True),
            PlayerDetails(id="browse-details"),
            id="browse-body",
        )

    def on_mount(self) -> None:
        self.refresh_view()

    def focus_default(self) -> None:
        self.query_one("#browse-search", Input).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "browse-refresh":
            self.refresh_view()

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "browse-search":
            self.refresh_view(search=event.value)

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self._show_details(event.cursor_row)

    def on_data_table_row_highlighted(self, event: DataTable.RowHighlighted) -> None:
        self._show_details(event.cursor_row)

    def _show_details(self, index: int) -> None:
        if 0 <= index < len(self._rows):
            self.query_one(PlayerDetails).show_player(self._columns, self._rows[index])

    def refresh_view(self, search: str | None = None) -> None:
        details = self.query_one(PlayerDetails)
        count = self.query_one("#browse-count", Static)
        table = self.query_one("#browse-table", DataTable)

        if search is None:
            try:
                search = self.query_one("#browse-search", Input).value
            except Exception:  # noqa: BLE001 - during early mount
                search = ""

        try:
            columns, rows = self.app.database.players(search)
            total = self.app.database.stats().players_count or 0
        except Exception as exc:  # noqa: BLE001 - keep the UI alive
            table.clear(columns=True)
            count.update(Text(f"Could not read players: {exc}", style=f"bold {TERRACOTTA}"))
            details.show_empty()
            return

        self._columns, self._rows = columns, rows
        table.clear(columns=True)
        for column in columns:
            table.add_column(column, key=column)
        for row in rows:
            table.add_row(*[format_cell(value) for value in row])

        if search.strip():
            count.update(
                Text(
                    f"{len(rows)} of {total} players match “{search.strip()}”",
                    style=LABEL,
                )
            )
        else:
            count.update(Text(f"{len(rows)} players · {len(columns)} columns", style=LABEL))

        if rows:
            table.display = True
            table.move_cursor(row=0)
            self._show_details(0)
        else:
            table.display = False
            details.show_empty()

