"""The SQL Introduction Sandbox application."""

from __future__ import annotations

import logging
from typing import Optional

from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.widgets import Footer, Header, TabbedContent, TabPane

from . import APP_NAME, DATABASE_NAME, __version__
from .config import Settings
from .database import Database, DatabaseError, QueryError
from .examples import ExamplesError, load_topics
from .models import QueryResult, Topic
from .screens.browser import BrowsePane
from .screens.confirm import ConfirmScreen
from .screens.console import ConsolePane
from .screens.examples import ExamplesPane
from .screens.help import HelpScreen
from .screens.overview import OverviewPane
from .screens.schema import SchemaPane
from .theme import BRAND_THEME, BRAND_THEME_NAME
from .widgets.result_table import ResultTable
from .widgets.status_bar import StatusBar

logger = logging.getLogger(__name__)

RESET_MESSAGE = (
    "This replaces the writable workspace with a clean copy of the bundled "
    "database.\n\n"
    "Custom tables, inserted records and every change you made in this "
    "workspace will be lost. The bundled database file is never modified."
)

#: The one table that maps a section to its tab pane and its child widget.
PANE_IDS = {
    "tab-overview": "#overview-pane",
    "tab-browse": "#browse-pane",
    "tab-console": "#console-pane",
    "tab-examples": "#examples-pane",
    "tab-schema": "#schema-pane",
}


class SqlIntroSandboxApp(App[None]):
    """A small terminal SQL IDE for the SQL Introduction Players database."""

    TITLE = APP_NAME
    SUB_TITLE = f"{DATABASE_NAME} · SQLite"
    ENABLE_COMMAND_PALETTE = True

    #: Every colour and layout rule lives in the brandbook stylesheet.
    CSS_PATH = "styles/brandbook.tcss"

    BINDINGS = [
        Binding("ctrl+q", "quit", "Quit", show=True),
        Binding("f5", "run_query", "Run", show=True, priority=False),
        Binding("ctrl+enter", "run_query", "Run", show=False),
        Binding("ctrl+l", "clear_editor", "Clear", show=False),
        Binding("ctrl+r", "refresh", "Refresh", show=True),
        Binding("ctrl+shift+r", "reset_database", "Reset", show=False),
        Binding("ctrl+e", "show_examples", "Examples", show=True, priority=True),
        Binding("f1", "help", "Help", show=True),
        Binding("question_mark", "help", "Help", show=False),
    ]

    def __init__(
        self,
        settings: Settings,
        database: Optional[Database] = None,
        examples: Optional[list] = None,
    ) -> None:
        super().__init__()
        self.settings = settings
        self.database = database or Database(settings)
        self._topics: Optional[list[Topic]] = None
        self._examples_error: Optional[str] = None
        self.register_theme(BRAND_THEME)
        self.theme = BRAND_THEME_NAME

    # ------------------------------------------------------------------
    # Composition
    # ------------------------------------------------------------------
    def compose(self) -> ComposeResult:
        yield Header(show_clock=False)
        with TabbedContent(initial="tab-overview", id="tabs"):
            with TabPane("Overview", id="tab-overview"):
                yield OverviewPane(id="overview-pane")
            with TabPane("Browse", id="tab-browse"):
                yield BrowsePane(id="browse-pane")
            with TabPane("SQL Console", id="tab-console"):
                yield ConsolePane(id="console-pane")
            with TabPane("Examples", id="tab-examples"):
                yield ExamplesPane(id="examples-pane")
            with TabPane("Schema", id="tab-schema"):
                yield SchemaPane(id="schema-pane")
        yield StatusBar(self.settings)
        yield Footer()

    def on_mount(self) -> None:
        self.sub_title = f"{DATABASE_NAME} · SQLite · v{__version__}"
        try:
            created = self.database.ensure_workspace()
        except DatabaseError as exc:
            self.status_bar.set_message(str(exc).splitlines()[0], "error")
            logger.error("Workspace unavailable: %s", exc)
            return
        self._refresh_data_views()
        state = "new workspace created" if created else "workspace ready"
        self.status_bar.set_message(f"Database: {state} · {self.database.workspace_path}")

    # ------------------------------------------------------------------
    # Shared accessors
    # ------------------------------------------------------------------
    @property
    def status_bar(self) -> StatusBar:
        return self.query_one(StatusBar)

    @property
    def topics(self) -> list[Topic]:
        """Every bundled topic, parsed once per run."""
        if self._topics is None:
            try:
                self._topics = [topic for topic in load_topics(self.settings.examples_dir) if topic.examples]
                self._examples_error = None
            except ExamplesError as exc:
                self._examples_error = str(exc)
                logger.warning("Examples unavailable: %s", exc)
                self._topics = []
        return self._topics

    @property
    def examples(self) -> list:
        """Every individual example, in topic order."""
        return [example for topic in self.topics for example in topic.examples]

    @property
    def examples_error(self) -> Optional[str]:
        return self._examples_error

    @property
    def tabs(self) -> TabbedContent:
        return self.query_one("#tabs", TabbedContent)

    # ------------------------------------------------------------------
    # Navigation: one mechanism for every screen
    # ------------------------------------------------------------------
    def navigate_to(self, tab_id: str) -> None:
        """Show *tab_id* and move focus into that pane.

        Moving focus matters. Textual's TabbedContent follows the pane that
        contains the focused widget, so switching tabs without focusing the
        new pane lets the previously focused widget send the app back.
        """
        selector = PANE_IDS.get(tab_id)
        if selector is None:
            logger.warning("Unknown tab id %r", tab_id)
            return
        if self.tabs.active != tab_id:
            self.tabs.active = tab_id
        pane = self.query_one(selector)
        focus_default = getattr(pane, "focus_default", None)
        try:
            if focus_default is not None:
                focus_default()
        except Exception:  # noqa: BLE001 - navigation must never break
            logger.exception("Could not focus %s", selector)

    def show_examples(self) -> None:
        self.navigate_to("tab-examples")

    def show_console(self) -> None:
        self.navigate_to("tab-console")

    def action_show_examples(self) -> None:
        self.show_examples()

    def load_example(self, sql: str) -> None:
        """Put *sql* into the console editor without running it."""
        self.navigate_to("tab-console")
        self.query_one(ConsolePane).set_sql(sql)
        self.status_bar.set_message("Loaded into the SQL Console — press Ctrl+Enter to run it")

    # ------------------------------------------------------------------
    # Query execution
    # ------------------------------------------------------------------
    def action_run_query(self) -> None:
        pane = self.query_one(ConsolePane)
        sql = pane.current_sql().strip()
        if not sql:
            pane.show_error("Nothing to run — the SQL editor is empty.")
            return
        self.navigate_to("tab-console")
        pane.show_busy()
        self.status_bar.set_message("Running query…", "busy")
        self._execute_query(sql, "console")

    def run_example(self, sql: str) -> None:
        """Run one example against the workspace, with its own result panel."""
        statement = sql.strip()
        if not statement:
            self.query_one(ExamplesPane).show_error("This example contains no SQL.")
            return
        pane = self.query_one(ExamplesPane)
        pane.show_busy()
        self.status_bar.set_message("Running example…", "busy")
        self._execute_query(statement, "examples")

    @work(thread=True, exclusive=True, group="sql")
    def _execute_query(self, sql: str, target: str = "console") -> None:
        try:
            result = self.database.execute(sql, limit=self.settings.row_limit)
        except QueryError as exc:
            message = str(exc)
            self.call_from_thread(self._query_failed, message, target)
            return
        except Exception as exc:  # noqa: BLE001 - never crash the UI
            logger.exception("Unexpected query failure")
            self.call_from_thread(self._query_failed, f"Unexpected error: {exc}", target)
            return
        self.call_from_thread(self._query_succeeded, result, target)

    def _query_succeeded(self, result: QueryResult, target: str = "console") -> None:
        if target == "examples":
            self.query_one(ExamplesPane).show_result(result)
        else:
            self.query_one(ConsolePane).show_result(result)
        if not result.returns_rows:
            self._refresh_data_views()

    def _query_failed(self, message: str, target: str = "console") -> None:
        if target == "examples":
            self.query_one(ExamplesPane).show_error(message)
        else:
            self.query_one(ConsolePane).show_error(message)

    def action_clear_editor(self) -> None:
        self.query_one(ConsolePane).clear_editor()

    def action_refresh(self) -> None:
        active = self.tabs.active
        selector = PANE_IDS.get(active)
        if not selector:
            return
        pane = self.query_one(selector)
        refresh = getattr(pane, "refresh_view", None)
        try:
            if refresh is not None:
                refresh()
            self.status_bar.set_message("View refreshed")
        except Exception as exc:  # noqa: BLE001 - keep the UI alive
            logger.exception("Refresh failed")
            self.status_bar.set_message(f"Could not refresh: {exc}", "error")

    def action_help(self) -> None:
        self.push_screen(HelpScreen())

    def action_reset_database(self) -> None:
        def handle(confirmed: Optional[bool]) -> None:
            if confirmed:
                self._perform_reset()

        self.push_screen(
            ConfirmScreen(
                "Reset the workspace database?",
                RESET_MESSAGE,
                confirm_label="Reset database",
            ),
            handle,
        )

    def _perform_reset(self) -> None:
        try:
            self.database.reset_workspace()
        except DatabaseError as exc:
            logger.error("Reset failed: %s", exc)
            self.status_bar.set_message(str(exc).splitlines()[0], "error")
            self.notify(str(exc), title="Reset failed", severity="error")
            return
        self._refresh_data_views()
        self.status_bar.set_message("Workspace restored from the bundled database")
        self.notify("Workspace database restored.", title="Reset complete", severity="information")

    def _refresh_data_views(self) -> None:
        for pane in (
            self.query_one(OverviewPane),
            self.query_one(BrowsePane),
            self.query_one(SchemaPane),
        ):
            try:
                pane.refresh_view()
            except Exception:  # noqa: BLE001 - keep the UI alive
                logger.exception("Could not refresh %s", pane)

    # ------------------------------------------------------------------
    # Tab events
    # ------------------------------------------------------------------
    @on(TabbedContent.TabActivated)
    def _on_tab_activated(self, event: TabbedContent.TabActivated) -> None:
        try:
            self.action_refresh()
        except Exception:  # noqa: BLE001 - navigation must never break
            logger.exception("Could not refresh the active tab")
