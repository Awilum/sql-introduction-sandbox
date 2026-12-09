"""Detail panel for the selected player."""

from __future__ import annotations

from typing import Any, Sequence

from rich.table import Table
from rich.text import Text
from textual.widgets import Static

from ..theme import INK, LABEL, MUTED
from .result_table import format_cell


class PlayerDetails(Static):
    """Read-only key/value view of one player row."""

    def show_empty(self) -> None:
        self.update(Text("Select a row to see the full player profile.", style=f"italic {MUTED}"))

    def show_player(self, columns: Sequence[str], row: Sequence[Any]) -> None:
        table = Table.grid(padding=(0, 2))
        table.add_column(style=f"italic {LABEL}", no_wrap=True)
        table.add_column(style=INK)
        for name, value in zip(columns, row):
            table.add_row(name, format_cell(value))
        self.update(table)
