"""Schema table used by the Schema screen."""

from __future__ import annotations

from rich.text import Text
from textual.widgets import DataTable

from ..models import ColumnInfo
from ..theme import INK, STONE, TERRACOTTA


class SchemaView(DataTable):
    """Columns, types and constraints of the players table."""

    def __init__(self, id: str | None = None) -> None:
        super().__init__(id=id, cursor_type="row", zebra_stripes=True)

    def load(self, columns: list[ColumnInfo]) -> None:
        self.clear(columns=True)
        for header in ("Column", "Type", "Key", "Null", "Default", "Description"):
            self.add_column(header, key=header.lower())
        for column in columns:
            self.add_row(
                Text(column.name, style=f"bold {INK}"),
                column.type or Text("—", style=STONE),
                Text("PK", style=f"bold {TERRACOTTA}") if column.primary_key else "",
                "YES" if column.nullable else Text("NO", style=f"bold {INK}"),
                column.default if column.default is not None else Text("—", style=STONE),
                column.description,
                key=column.name,
            )
