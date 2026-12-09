"""Overview screen: identity, live statistics and orientation."""

from __future__ import annotations

from rich.console import Group
from rich.table import Table
from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, VerticalScroll
from textual.widgets import Button, Static

from .. import APP_NAME, DATABASE_NAME, __version__
from ..theme import INK, LABEL, MUTED, OCHRE, OLIVE, STONE, TERRACOTTA, label, marker, muted


class OverviewPane(VerticalScroll):
    """Welcome screen with statistics read from SQLite, never hardcoded."""

    def compose(self) -> ComposeResult:
        yield Static(id="overview-body")
        yield Horizontal(
            Button("Refresh", id="overview-refresh"),
            Button("Reset database", id="overview-reset", variant="error"),
            id="overview-actions",
        )

    def on_mount(self) -> None:
        self.refresh_view()

    def focus_default(self) -> None:
        self.query_one("#overview-refresh", Button).focus()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "overview-refresh":
            self.app.action_refresh()
        elif event.button.id == "overview-reset":
            self.app.action_reset_database()

    def refresh_view(self) -> None:
        body = self.query_one("#overview-body", Static)
        try:
            stats = self.app.database.stats()
        except Exception as exc:  # noqa: BLE001 - keep the app usable
            body.update(Text(f"Could not read database statistics:\n{exc}", style=f"bold {TERRACOTTA}"))
            return

        dataset_version = self.app.settings.dataset_version or "unknown"
        title = Text(APP_NAME, style=f"bold {INK}")
        subtitle = Text(
            f"{DATABASE_NAME} · SQLite {stats.sqlite_version} · v{__version__}",
            style=f"italic {LABEL}",
        )

        facts = Table.grid(padding=(0, 3))
        facts.add_column(style=f"italic {LABEL}", no_wrap=True)
        facts.add_column(style=INK)
        facts.add_row("Database", DATABASE_NAME)
        facts.add_row("Dataset version", dataset_version)
        facts.add_row("Engine", f"SQLite {stats.sqlite_version}")
        facts.add_row("Tables", str(stats.table_count))
        facts.add_row("Records", str(stats.players_count if stats.players_count is not None else "—"))
        facts.add_row("Columns", str(stats.column_count))
        facts.add_row("Workspace", str(self.app.database.workspace_path))
        facts.add_row("Bundled database", f"{self.app.database.canonical_path} (read-only)")

        topics = self.app.topics
        example_count = sum(topic.count for topic in topics)

        sections = Table.grid(padding=(0, 2))
        sections.add_column(style=f"bold {OLIVE}", no_wrap=True)
        sections.add_column(style=MUTED)
        for name, purpose in (
            ("Browse", "Inspect all 50 players and their full profiles."),
            ("SQL Console", "Write SQL, run it, and see rows, messages or errors."),
            (
                "Examples",
                f"{example_count} runnable queries from the book, in {len(topics)} topics.",
            ),
            ("Schema", "Read the real table definition and column types."),
        ):
            sections.add_row(name, purpose)

        shortcuts = Table.grid(padding=(0, 2))
        shortcuts.add_column(style=f"bold {TERRACOTTA}", no_wrap=True)
        shortcuts.add_column(style=MUTED)
        for keys, action in (
            ("Ctrl+Enter / F5", "Run the current query"),
            ("Ctrl+L", "Clear the SQL editor"),
            ("Ctrl+E", "Open the Examples browser"),
            ("Ctrl+R", "Refresh the current view"),
            ("Ctrl+Shift+R", "Reset the workspace database"),
            ("F1 / ?", "Show help"),
            ("Ctrl+Q", "Quit"),
        ):
            shortcuts.add_row(keys, action)

        links = Text()
        for name, url in (
            ("Sandbox: ", "https://github.com/Awilum/sql-introduction-sandbox"),
            ("Book: ", "https://sql.sergeyromanenko.com/books/sql-introduction/"),
            ("Database: ", "https://github.com/Awilum/sql-introduction-database"),
            ("Browser sandbox: ", "https://sql.sergeyromanenko.com/sandbox/"),
        ):
            links.append(name, style=f"italic {LABEL}")
            links.append(f"{url}\n", style=MUTED)

        body.update(
            Group(
                title,
                subtitle,
                Text(""),
                Text(
                    "A visual identity of warm paper, terracotta and olive, after the "
                    "Sergey Romanenko brandbook.",
                    style=f"italic {STONE}",
                ),
                Text(""),
                facts,
                Text(""),
                muted(
                    f"The database contains {stats.players_count if stats.players_count is not None else 0} "
                    "players of an online gaming community:"
                ),
                muted("levels, ratings, ranks, guilds and win/loss statistics."),
                muted("Your SQL runs against a local copy — the bundled file is never modified."),
                Text(""),
                marker("SECTIONS"),
                sections,
                Text(""),
                marker("KEYBOARD"),
                shortcuts,
                Text(""),
                marker("LEARN MORE"),
                links,
                Text(""),
                Text(
                    "Brandbook · https://sergeyromanenko.com/about/brandbook/",
                    style=f"italic {OCHRE}",
                ),
            )
        )
