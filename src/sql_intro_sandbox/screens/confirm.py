"""Confirmation dialog for destructive actions."""

from __future__ import annotations

from rich.text import Text
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Static

from ..theme import INK, MUTED


class ConfirmScreen(ModalScreen[bool]):
    """Ask before replacing the writable workspace database."""

    BINDINGS = [Binding("escape", "cancel", "Cancel")]

    def __init__(self, title: str, message: str, confirm_label: str = "Reset database") -> None:
        super().__init__()
        self.dialog_title = title
        self.dialog_message = message
        self.confirm_label = confirm_label

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static(Text(self.dialog_title, style=f"bold {INK}")),
            Static(Text(self.dialog_message, style=MUTED), id="confirm-message"),
            Horizontal(
                Button("Cancel", id="confirm-cancel"),
                Button(self.confirm_label, id="confirm-ok", variant="error"),
            ),
        )

    def on_mount(self) -> None:
        self.query_one("#confirm-cancel", Button).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "confirm-ok")

    def action_cancel(self) -> None:
        self.dismiss(False)
