"""SQL Console: editor, actions, status line and results."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Static

from .. import queries
from ..models import QueryResult
from ..theme import MUTED, OCHRE, TERRACOTTA
from ..widgets.result_table import ResultTable
from ..widgets.sql_editor import SqlEditor


class ConsolePane(Vertical):
    """The core screen of the terminal sandbox."""

    def compose(self) -> ComposeResult:
        yield SqlEditor(id="sql-editor")
        yield Horizontal(
            Button("Run", id="console-run", variant="primary"),
            Button("Clear", id="console-clear"),
            Button("Open examples", id="console-examples"),
            Static("Ctrl+Enter runs the query", id="console-hint"),
            id="console-actions",
        )
        yield Static("", id="console-status")
        yield ResultTable(id="console-results")

    def on_mount(self) -> None:
        self.query_one("#console-results", ResultTable).clear()
        self.query_one(SqlEditor).text = queries.STARTING_QUERY

    def focus_default(self) -> None:
        self.query_one(SqlEditor).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "console-run":
            self.app.action_run_query()
        elif event.button.id == "console-clear":
            self.clear_editor()
        elif event.button.id == "console-examples":
            self.app.show_examples()

    def current_sql(self) -> str:
        return self.query_one(SqlEditor).text

    def set_sql(self, sql: str) -> None:
        editor = self.query_one(SqlEditor)
        editor.text = sql
        editor.focus()
        try:
            editor.move_cursor((0, 0))
        except Exception:  # noqa: BLE001 - cursor placement is cosmetic
            pass

    def clear_editor(self) -> None:
        self.set_sql("")
        self.query_one("#console-status", Static).update(Text("Editor cleared", style=MUTED))

    def show_busy(self, message: str = "Running query…") -> None:
        self.query_one("#console-status", Static).update(Text(message, style=OCHRE))

    def show_error(self, message: str) -> None:
        status = self.query_one("#console-status", Static)
        status.update(Text(message, style=f"bold {TERRACOTTA}"))
        self.query_one("#console-results", ResultTable).clear("Fix the statement and run it again.")
        self.app.status_bar.set_message(message, "error")

    def show_result(self, result: QueryResult) -> None:
        table = self.query_one("#console-results", ResultTable)
        table.show_result(result)
        self.query_one("#console-status", Static).update(
            Text(table.summary_line(result), style=MUTED)
        )
        self.app.status_bar.set_message(table.summary_line(result), "success")

