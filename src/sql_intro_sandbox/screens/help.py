"""Keyboard help."""

from __future__ import annotations

from rich.table import Table
from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static

from ..theme import INK, LABEL, MUTED, TERRACOTTA

SHORTCUTS = (
    ("Ctrl+Enter / F5", "Run the current SQL query"),
    ("Ctrl+L", "Clear the SQL editor"),
    ("Ctrl+E", "Open the Examples browser"),
    ("Ctrl+R", "Refresh the current view"),
    ("Ctrl+Shift+R", "Reset the workspace database"),
    ("F1 / ?", "Show this help"),
    ("Tab / Shift+Tab", "Move focus between controls"),
    ("Ctrl+P", "Command palette"),
    ("Ctrl+Q", "Quit"),
)

EXAMPLES_KEYS = (
    ("↑ / ↓", "Move through topics, then examples"),
    ("Enter", "Select the highlighted item"),
    ("Ctrl+E", "Jump to Examples from anywhere"),
    ("Tab", "Reach the example actions"),
)


class HelpScreen(ModalScreen[None]):
    """A compact keyboard reference."""

    BINDINGS = [
        Binding("escape", "close", "Close"),
        Binding("f1", "close", "Close", show=False),
        Binding("question_mark", "close", "Close", show=False),
    ]

    def compose(self) -> ComposeResult:
        table = Table.grid(padding=(0, 2))
        table.add_column(style=f"bold {TERRACOTTA}", no_wrap=True)
        table.add_column(style=MUTED)
        for keys, action in SHORTCUTS:
            table.add_row(keys, action)

        examples = Table.grid(padding=(0, 2))
        examples.add_column(style=f"bold {TERRACOTTA}", no_wrap=True)
        examples.add_column(style=MUTED)
        for keys, action in EXAMPLES_KEYS:
            examples.add_row(keys, action)

        yield Vertical(
            Static(Text("Keyboard shortcuts", style=f"bold {INK}"), id="help-title"),
            Static(table, id="help-body"),
            Static(Text("Examples browser", style=f"italic {LABEL}")),
            Static(examples),
            Button("Close", id="help-close"),
        )

    def on_mount(self) -> None:
        self.query_one("#help-close", Button).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "help-close":
            self.dismiss(None)

    def action_close(self) -> None:
        self.dismiss(None)
