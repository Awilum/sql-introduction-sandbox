"""SQL editor built on Textual's TextArea with syntax highlighting."""

from __future__ import annotations

import logging

from textual.binding import Binding
from textual.widgets import TextArea

logger = logging.getLogger(__name__)

PLACEHOLDER = "SELECT * FROM players LIMIT 10;"

#: A light syntax theme, so the editor stays readable on warm paper.
SYNTAX_THEME = "github_light"


class SqlEditor(TextArea):
    """A TextArea that keeps normal editing keys and adds Run bindings.

    ``Ctrl+Enter`` and ``F5`` are bound both here and on the app so the
    shortcut works whether or not the editor has focus. Text editing itself
    is left entirely to TextArea. Colours come from ``styles/brandbook.tcss``.
    """

    BINDINGS = [
        Binding("ctrl+enter", "app.run_query", "Run query", priority=False),
        Binding("f5", "app.run_query", "Run query", show=False),
        Binding("ctrl+l", "app.clear_editor", "Clear editor", show=False),
    ]

    def __init__(self, id: str | None = None) -> None:
        try:
            super().__init__(
                text="",
                language="sql",
                theme=SYNTAX_THEME,
                show_line_numbers=True,
                id=id,
            )
        except Exception:  # pragma: no cover - syntax extra missing
            logger.warning("SQL syntax highlighting unavailable", exc_info=True)
            super().__init__(text="", show_line_numbers=True, id=id)
