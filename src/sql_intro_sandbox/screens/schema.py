"""Schema screen: live introspection of the players table."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.widgets import Static

from ..theme import CARD, INK, LABEL, TERRACOTTA, sql as sql_block
from ..widgets.schema_view import SchemaView


class SchemaPane(Vertical):
    """Shows column types, constraints and the real CREATE TABLE statement."""

    def compose(self) -> ComposeResult:
        yield Static("", id="schema-title")
        yield SchemaView(id="schema-table")
        yield Static(id="schema-sql")

    def on_mount(self) -> None:
        self.refresh_view()

    def focus_default(self) -> None:
        self.query_one(SchemaView).focus()

    def refresh_view(self) -> None:
        title = self.query_one("#schema-title", Static)
        view = self.query_one(SchemaView)
        sql_text = self.query_one("#schema-sql", Static)

        try:
            columns = self.app.database.table_columns("players")
            definition = self.app.database.table_sql("players")
        except Exception as exc:  # noqa: BLE001 - keep the UI alive
            title.update(Text(f"Could not read the schema: {exc}", style=f"bold {TERRACOTTA}"))
            view.clear(columns=True)
            sql_text.update("")
            return

        title.update(
            Text.assemble(
                ("players", f"bold {INK}"),
                (f"  ·  {len(columns)} columns  ·  SQLite introspection", f"italic {LABEL}"),
            )
        )
        view.load(columns)
        sql_text.update(sql_block(definition, background=CARD))

