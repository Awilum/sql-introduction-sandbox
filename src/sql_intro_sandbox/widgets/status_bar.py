"""One-line status strip shared by every screen."""

from __future__ import annotations

from rich.text import Text
from textual.widgets import Static

from .. import APP_NAME, __version__
from ..config import Settings


class StatusBar(Static):
    """Shows workspace state and the latest action result.

    Colours and tones come from ``styles/brandbook.tcss``.
    """

    def __init__(self, settings: Settings) -> None:
        super().__init__(id="status-bar")
        self.settings = settings

    def on_mount(self) -> None:
        self.set_message(f"{APP_NAME} {__version__} · workspace: {self.settings.workspace_db}")

    def set_message(self, message: str, tone: str = "info") -> None:
        self.remove_class("-error", "-success", "-busy")
        if tone in {"error", "success", "busy"}:
            self.add_class(f"-{tone}")
        self.update(Text(message, no_wrap=True, overflow="ellipsis"))
