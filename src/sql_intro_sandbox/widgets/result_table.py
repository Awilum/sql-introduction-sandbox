"""Result presentation for the SQL Console and the Examples screen."""

from __future__ import annotations

from typing import Any

from rich.text import Text
from textual.containers import Vertical
from textual.widgets import DataTable, Static

from ..models import QueryResult
from ..theme import MUTED, STONE


def format_cell(value: Any) -> Text | str:
    """Render SQLite values, including NULL and BLOB, clearly."""
    if value is None:
        return Text("NULL", style=f"italic {STONE}")
    if isinstance(value, bytes):
        return f"<BLOB {len(value)} bytes>"
    return str(value)


class ResultTable(Vertical):
    """A scrollable table plus its own empty state.

    Inner widget ids are derived from the instance id, so the console and the
    Examples screen can each own a result table.
    """

    def __init__(self, id: str | None = None) -> None:
        super().__init__(id=id)
        prefix = id or "results"
        self.table_id = f"{prefix}-table"
        self.empty_id = f"{prefix}-empty"

    def compose(self):
        yield DataTable(id=self.table_id, cursor_type="row", zebra_stripes=True)
        yield Static(
            "Run a query to see results here.",
            id=self.empty_id,
            classes="result-empty",
        )

    @property
    def table(self) -> DataTable:
        return self.query_one(f"#{self.table_id}", DataTable)

    @property
    def empty(self) -> Static:
        return self.query_one(f"#{self.empty_id}", Static)

    def clear(self, message: str = "Run a query to see results here.") -> None:
        table = self.table
        table.clear(columns=True)
        table.display = False
        empty = self.empty
        empty.update(Text(message, style=f"italic {MUTED}"))
        empty.display = True

    def show_result(self, result: QueryResult) -> None:
        table = self.table
        empty = self.empty
        table.clear(columns=True)

        if not result.returns_rows:
            table.display = False
            empty.display = True
            empty.update(self._summary(result))
            return

        if not result.rows:
            table.display = False
            empty.display = True
            empty.update(f"Query returned no rows. {self._timing(result)}")
            return

        empty.display = False
        table.display = True
        for column in result.columns:
            table.add_column(column, key=column)
        for row in result.rows:
            table.add_row(*[format_cell(value) for value in row])

    @staticmethod
    def _timing(result: QueryResult) -> str:
        return f"{result.elapsed_ms:.1f} ms"

    def _summary(self, result: QueryResult) -> str:
        if result.kind == "change":
            return f"{result.rowcount} row(s) affected · {self._timing(result)}"
        if result.kind == "pragma":
            return f"PRAGMA executed · {self._timing(result)}"
        return f"Statement executed successfully · {self._timing(result)}"

    def summary_line(self, result: QueryResult) -> str:
        """Text for a status line."""
        if result.returns_rows:
            text = f"{result.rowcount} row(s) · {result.elapsed_ms:.1f} ms"
            if result.truncated:
                text += " · output truncated"
            return text
        return self._summary(result)
