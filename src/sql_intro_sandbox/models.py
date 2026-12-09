"""Plain data structures shared by the database layer and the UI."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, List, Optional


@dataclass(frozen=True)
class QueryResult:
    """Outcome of one SQL statement."""

    statement: str
    kind: str  # "select" | "change" | "ddl" | "pragma"
    columns: List[str] = field(default_factory=list)
    rows: List[tuple] = field(default_factory=list)
    rowcount: int = 0
    elapsed_ms: float = 0.0
    truncated: bool = False

    @property
    def returns_rows(self) -> bool:
        return bool(self.columns)


@dataclass(frozen=True)
class ColumnInfo:
    """One column of a table, from ``PRAGMA table_info``."""

    name: str
    type: str
    not_null: bool
    default: Optional[str]
    primary_key: bool
    description: str = ""

    @property
    def nullable(self) -> bool:
        return not self.not_null and not self.primary_key


@dataclass(frozen=True)
class DatabaseStats:
    """Live statistics for the Overview screen."""

    sqlite_version: str
    tables: List[str]
    players_count: Optional[int]
    column_count: int

    @property
    def table_count(self) -> int:
        return len(self.tables)


@dataclass(frozen=True)
class Example:
    """One individually runnable example from the bundled examples/ directory."""

    id: str
    title: str
    description: str
    objective: str
    expected: str
    sql: str
    topic_slug: str
    topic_name: str
    chapter: str
    level: str
    source: str
    number: int

    @property
    def slug(self) -> str:
        """Backwards-compatible alias for the stable example id."""
        return self.id

    @property
    def category(self) -> str:
        """Backwards-compatible alias for the topic display name."""
        return self.topic_name


@dataclass(frozen=True)
class Topic:
    """A chapter-aligned group of examples, backed by one SQL file."""

    slug: str
    name: str
    title: str
    description: str
    chapter: str
    level: str
    source: str
    examples: List[Example] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.examples)

    @property
    def count(self) -> int:
        return len(self.examples)


def _unused(value: Any) -> None:  # pragma: no cover - typing helper
    """Keep the Any import meaningful for type checkers."""
