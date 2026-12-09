"""Examples screen: browse topics, pick one example, act on it.

The SQL source stays in ``assets/examples/``. This screen only presents it:
topics on the left, the individual examples of the chosen topic in the middle
and the selected example with its actions on the right.
"""

from __future__ import annotations

from typing import Optional

from rich.console import Group
from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Label, ListItem, ListView, Static

from ..examples import primary_statement, topic_script
from ..models import Example, QueryResult, Topic
from ..theme import (
    INK,
    LABEL,
    MUTED,
    OLIVE,
    TERRACOTTA,
    label,
    marker,
    muted,
    sql as sql_block,
)
from ..widgets.result_table import ResultTable

ACTION_IDS = ("example-run", "example-load", "example-copy", "example-load-topic")


class TopicItem(ListItem):
    """A topic row that knows its topic and example count."""

    def __init__(self, topic: Topic) -> None:
        super().__init__(Label(f"{topic.name} ({topic.count})"))
        self.topic = topic


class ExampleItem(ListItem):
    """One individually selectable example."""

    def __init__(self, example: Example) -> None:
        super().__init__(Label(f"{example.number}. {example.title}"))
        self.example = example


class ExamplesPane(Vertical):
    """A three-part browser for the book's SQL examples."""

    def __init__(self, id: Optional[str] = None) -> None:
        super().__init__(id=id)
        self._topics: list[Topic] = []
        self._selected_topic: Optional[Topic] = None
        self._selected: Optional[Example] = None
        self._remembered: dict[str, str] = {}
        self._built = False

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def compose(self) -> ComposeResult:
        yield Horizontal(
            Vertical(
                Static(label("TOPICS"), id="topic-heading", classes="panel-heading"),
                ListView(id="topic-list"),
                id="topic-column",
            ),
            Vertical(
                Static(label("EXAMPLES"), id="example-heading", classes="panel-heading"),
                ListView(id="example-list"),
                id="example-column",
            ),
            Vertical(
                VerticalScroll(
                    Static(id="example-detail"),
                    id="example-detail-scroll",
                ),
                Vertical(
                    Button("Run example", id="example-run", variant="primary"),
                    Button("Load into console", id="example-load"),
                    Button("Copy SQL", id="example-copy"),
                    Button("Load all topic examples", id="example-load-topic"),
                    id="example-actions",
                ),
                id="example-detail-column",
            ),
            id="examples-body",
        )
        yield Vertical(
            Static("", id="example-result-status"),
            ResultTable(id="example-results"),
            id="example-result-panel",
        )

    def on_mount(self) -> None:
        self._set_actions_enabled(False)
        self.query_one("#example-result-panel", Vertical).display = False
        self.refresh_view()

    def on_resize(self, event) -> None:
        narrow = event.size.width < 100
        for selector in ("#topic-column", "#example-column"):
            self.query_one(selector).set_class(narrow, "-narrow")

    def focus_default(self) -> None:
        self.query_one("#example-list", ListView).focus()

    # ------------------------------------------------------------------
    # Data
    # ------------------------------------------------------------------
    def refresh_view(self, force: bool = False) -> None:
        """(Re)build the topic list once, then keep the current selection."""
        try:
            topics = self.app.topics
        except Exception as exc:  # noqa: BLE001 - keep the app usable
            self._show_message(f"Could not load examples: {exc}", error=True)
            return

        if self._built and not force:
            if self._selected is not None:
                self._render_detail(self._selected)
            return

        self._topics = topics
        self._built = True
        topic_list = self.query_one("#topic-list", ListView)
        topic_list.clear()
        for topic in topics:
            topic_list.append(TopicItem(topic))

        if not topics:
            message = self.app.examples_error or "No examples were found in the bundled assets."
            self._show_message(message, error=bool(self.app.examples_error))
            return

        topic_list.index = 0
        self._select_topic(topics[0])

    # ------------------------------------------------------------------
    # Topics and examples
    # ------------------------------------------------------------------
    def select_topic(self, slug: str, example_id: Optional[str] = None) -> None:
        """Select a topic by slug, optionally a specific example id."""
        for topic in self._topics:
            if topic.slug == slug:
                self._select_topic(topic, preferred=example_id)
                return

    def select_example(self, example_id: str) -> None:
        """Select an example by id, switching topic when needed."""
        for example in self.app.examples:
            if example.id == example_id:
                self._select_topic(
                    next(topic for topic in self._topics if topic.slug == example.topic_slug),
                    preferred=example_id,
                )
                return

    def _is_current(self, item: ListItem) -> bool:
        """True when *item* still belongs to the list on screen.

        Rebuilding a ListView can deliver a late highlight message for a row
        that has just been removed. Acting on it would select an example of
        the previous topic again, so those messages are dropped.
        """
        if isinstance(item, TopicItem):
            return any(topic.slug == item.topic.slug for topic in self._topics)
        if isinstance(item, ExampleItem):
            if self._selected_topic is None:
                return False
            return any(
                example.id == item.example.id for example in self._selected_topic.examples
            )
        return False

    @staticmethod
    def _is_live_highlight(event: ListView.Highlighted) -> bool:
        """True when the message describes the row that is highlighted now.

        Filling a ListView queues a highlight for its first row. That message
        can arrive after a later row was selected, so only the row at the
        current index is trusted.
        """
        index = event.list_view.index
        children = event.list_view.children
        if index is None or not (0 <= index < len(children)):
            return False
        return children[index] is event.item

    def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        """Arrow keys and the mouse move the highlight; follow it."""
        item = event.item
        if not self._is_live_highlight(event) or not self._is_current(item):
            return
        if isinstance(item, TopicItem):
            if self._selected_topic is not item.topic:
                self._select_topic(item.topic)
        elif isinstance(item, ExampleItem):
            self._select_example(item.example)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        """Enter on an item selects it explicitly."""
        item = event.item
        if not self._is_current(item):
            return
        if isinstance(item, TopicItem):
            self._select_topic(item.topic)
        elif isinstance(item, ExampleItem):
            self._select_example(item.example)

    def _select_topic(self, topic: Topic, preferred: Optional[str] = None) -> None:
        if (
            self._selected_topic is topic
            and getattr(self, "_loaded_topic", None) == topic.slug
            and preferred is None
        ):
            return

        self._selected_topic = topic
        heading = self.query_one("#example-heading", Static)
        heading.update(label(f"EXAMPLES ({topic.count})"))

        example_list = self.query_one("#example-list", ListView)
        rebuilt = getattr(self, "_loaded_topic", None) != topic.slug
        if rebuilt:
            example_list.clear()
            for example in topic.examples:
                example_list.append(ExampleItem(example))
            self._loaded_topic = topic.slug

        wanted = preferred or self._remembered.get(topic.slug)
        index = 0
        for position, example in enumerate(topic.examples):
            if example.id == wanted:
                index = position
                break

        if rebuilt:
            # Freshly appended rows are mounted asynchronously; (re)apply the
            # highlight once they are in place, and reset any stale state from
            # the previous topic's list.
            def _apply_after_rebuild(target: int = index) -> None:
                if example_list.index == target:
                    example_list.index = None
                example_list.index = target

            example_list.call_after_refresh(_apply_after_rebuild)
        elif example_list.index != index:
            example_list.index = index
        self._select_example(topic.examples[index])

    def _select_example(self, example: Example) -> None:
        if self._selected is not None and self._selected.id == example.id:
            self._set_actions_enabled(True)
            return
        self._selected = example
        self._remembered[example.topic_slug] = example.id
        self._render_detail(example)
        self._set_actions_enabled(True)

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------
    def _render_detail(self, example: Example) -> None:
        detail = self.query_one("#example-detail", Static)
        topic = self._selected_topic or next(
            (item for item in self._topics if item.slug == example.topic_slug), None
        )
        position = f"example {example.number}"
        if topic is not None:
            position += f" of {topic.count}"

        meta_bits = [example.topic_name, position]
        if example.chapter:
            meta_bits.append(f"chapter {example.chapter}")
        if example.level:
            meta_bits.append(example.level)

        parts: list = [
            Text(example.title, style=f"bold {INK}"),
            Text(" · ".join(meta_bits), style=f"italic {LABEL}"),
            Text(""),
            muted(example.description),
        ]
        if example.objective:
            parts.extend(
                [
                    Text(""),
                    marker("Learning objective"),
                    muted(example.objective),
                ]
            )
        parts.extend(
            [
                Text(""),
                label("SQL"),
                sql_block(example.sql),
            ]
        )
        if example.expected:
            parts.extend(
                [
                    Text(""),
                    Text("Expected result", style=f"bold {OLIVE}"),
                    muted(example.expected),
                ]
            )
        detail.update(Group(*parts))
        detail.scroll_home(animate=False)
        self.query_one("#example-detail-scroll", VerticalScroll).scroll_home(animate=False)

    def _show_message(self, message: str, error: bool = False) -> None:
        style = f"bold {TERRACOTTA}" if error else MUTED
        self.query_one("#example-detail", Static).update(Text(message, style=style))
        self.query_one("#example-heading", Static).update(label("EXAMPLES"))
        self._set_actions_enabled(False)

    def _set_actions_enabled(self, enabled: bool) -> None:
        for action_id in ACTION_IDS:
            self.query_one(f"#{action_id}", Button).disabled = not enabled

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id not in ACTION_IDS:
            return
        if self._selected is None:
            self.app.status_bar.set_message("Select an example first.", "error")
            return

        if event.button.id == "example-run":
            statement = primary_statement(self._selected)
            if not statement:
                self.show_error("This example contains no SQL.")
                return
            self._show_result_panel(True)
            self.query_one("#example-result-status", Static).update(
                Text(f"Running {self._selected.title}…", style=MUTED)
            )
            self.app.run_example(statement)
        elif event.button.id == "example-load":
            self.app.load_example(self._selected.sql)
        elif event.button.id == "example-copy":
            self._copy_sql(self._selected.sql)
        elif event.button.id == "example-load-topic":
            if self._selected_topic is not None:
                self.app.load_example(topic_script(self._selected_topic))

    def _copy_sql(self, text: str) -> None:
        try:
            self.app.copy_to_clipboard(text)
        except Exception as exc:  # noqa: BLE001 - clipboard support varies
            message = (
                "Clipboard unavailable in this terminal. "
                "Select the SQL in the panel above to copy it."
            )
            self.app.status_bar.set_message(message, "error")
            self.query_one("#example-result-status", Static).update(Text(message, style=TERRACOTTA))
            return

        if getattr(self.app, "_driver", None) is None:
            message = (
                "No terminal attached: the SQL was not sent to a clipboard. "
                "Select it in the panel above to copy it."
            )
            self.app.status_bar.set_message(message, "error")
            self.query_one("#example-result-status", Static).update(Text(message, style=MUTED))
            return

        message = "SQL copied to the clipboard (OSC 52). Paste it anywhere you like."
        self.app.status_bar.set_message(message, "success")
        self.query_one("#example-result-status", Static).update(Text(message, style=MUTED))

    def _show_result_panel(self, visible: bool) -> None:
        self.query_one("#example-result-panel", Vertical).display = visible

    def show_busy(self, message: str = "Running example…") -> None:
        self._show_result_panel(True)
        self.query_one("#example-result-status", Static).update(Text(message, style=MUTED))

    def show_error(self, message: str) -> None:
        self._show_result_panel(True)
        self.query_one("#example-result-status", Static).update(
            Text(message, style=f"bold {TERRACOTTA}")
        )
        table = self.query_one("#example-results", ResultTable)
        table.clear("Fix the example and run it again.")
        self.app.status_bar.set_message(message, "error")

    def show_result(self, result: QueryResult) -> None:
        self._show_result_panel(True)
        table = self.query_one("#example-results", ResultTable)
        table.show_result(result)
        summary = table.summary_line(result)
        title = self._selected.title if self._selected is not None else "Example"
        self.query_one("#example-result-status", Static).update(
            Text(f"{title} · {summary}", style=MUTED)
        )
        self.app.status_bar.set_message(f"{title} · {summary}", "success")

