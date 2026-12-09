"""Discover and parse the bundled educational SQL examples.

The ``assets/examples/`` directory is the single source of truth; the UI never
duplicates SQL strings. Each file describes one topic and holds many examples:

    -- SQL Introduction Database — examples: Basic SELECT
    -- topic: SELECT
    -- title: Basic SELECT
    -- description: ...
    -- chapter: 04-querying-data
    -- level: beginner

    -- example: select-all-players
    -- title: Select all players
    -- description: ...
    -- objective: ...
    -- expected: ...
    SELECT * FROM players;

One example is one statement, so it can be run on its own. Metadata comments
are separated from the SQL: a comment is metadata only while the example body
still has no SQL, so comments inside a query stay part of the query.

The files are synchronized from the SQL Introduction Database repository by
``scripts/sync_database_assets.py``.
"""

from __future__ import annotations

import logging
from pathlib import Path

from .models import Example, Topic

logger = logging.getLogger(__name__)

TOPIC_KEYS = ("topic", "title", "description", "chapter", "level")
EXAMPLE_KEYS = ("title", "description", "objective", "expected", "level", "chapter")
EXAMPLE_MARKER = "-- example:"


class ExamplesError(RuntimeError):
    """The bundled examples directory is missing or unreadable."""


def _metadata(line: str, keys: tuple[str, ...]) -> tuple[str, str] | None:
    """Return ``(key, value)`` when *line* is a known metadata comment."""
    stripped = line.strip()
    if not stripped.startswith("--") or ":" not in stripped:
        return None
    body = stripped[2:].strip()
    key, value = body.split(":", 1)
    key = key.strip().lower()
    if key not in keys:
        return None
    return key, value.strip()


def _parse_topic(path: Path) -> Topic:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:  # pragma: no cover - unreadable file
        raise ExamplesError(f"Could not read {path}: {exc}") from exc

    header: dict[str, str] = {}
    examples: list[Example] = []
    current_id: str | None = None
    current_meta: dict[str, str] = {}
    body: list[str] = []

    def flush() -> None:
        if current_id is None:
            return
        sql = "\n".join(body).strip()
        if not sql:
            logger.warning("Skipping example %r in %s: empty SQL", current_id, path.name)
            return
        number = len(examples) + 1
        examples.append(
            Example(
                id=current_id,
                title=current_meta.get("title", current_id.replace("-", " ").title()),
                description=current_meta.get("description", ""),
                objective=current_meta.get("objective", ""),
                expected=current_meta.get("expected", ""),
                sql=sql,
                topic_slug=path.stem,
                topic_name=header.get("topic", path.stem.replace("-", " ").title()),
                chapter=current_meta.get("chapter") or header.get("chapter", ""),
                level=current_meta.get("level") or header.get("level", ""),
                source=str(path),
                number=number,
            )
        )

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith(EXAMPLE_MARKER):
            flush()
            current_id = stripped[len(EXAMPLE_MARKER) :].strip() or None
            current_meta = {}
            body = []
            if current_id is None:
                logger.warning("Example without an id in %s", path.name)
            continue

        if current_id is None:
            parsed = _metadata(line, TOPIC_KEYS)
            if parsed and parsed[0] not in header:
                header[parsed[0]] = parsed[1]
            continue

        if not any(part.strip() for part in body):
            parsed = _metadata(line, EXAMPLE_KEYS)
            if parsed is not None:
                if parsed[0] not in current_meta:
                    current_meta[parsed[0]] = parsed[1]
                continue
            if not stripped:
                continue
        body.append(line)

    flush()

    return Topic(
        slug=path.stem,
        name=header.get("topic", path.stem.replace("-", " ").title()),
        title=header.get("title", path.stem.replace("-", " ").title()),
        description=header.get("description", ""),
        chapter=header.get("chapter", ""),
        level=header.get("level", ""),
        source=str(path),
        examples=examples,
    )


def load_topics(directory: Path) -> list[Topic]:
    """Read every ``.sql`` file in *directory*, sorted by filename."""
    if not directory.is_dir():
        raise ExamplesError(
            f"Examples directory not found: {directory}\n"
            "Reinstall the package to restore its bundled examples."
        )

    topics: list[Topic] = []
    for path in sorted(directory.glob("*.sql")):
        topic = _parse_topic(path)
        if not topic.examples:
            logger.warning("No examples found in %s", path.name)
        topics.append(topic)
    return topics


def load_examples(directory: Path) -> list[Example]:
    """Return every example of every topic, in source order."""
    return [example for topic in load_topics(directory) for example in topic.examples]


def example_statements(example: Example) -> list[str]:
    """Return the runnable statements of one example."""
    return split_statements(example.sql)


def primary_statement(example: Example) -> str:
    """Return the first statement of an example, or an empty string."""
    statements = example_statements(example)
    return statements[0] if statements else ""


def _terminated(sql: str) -> str:
    statement = sql.strip()
    return statement if statement.endswith(";") else f"{statement};"


def topic_script(topic: Topic) -> str:
    """Build one commented script holding every example of *topic*.

    The script is only text for the editor; it is never executed as a whole.
    """
    lines = [
        f"-- {topic.name} — {len(topic.examples)} examples"
        + (f" from chapter {topic.chapter}" if topic.chapter else ""),
        "-- One statement per run: put the cursor in a statement, then press Ctrl+Enter.",
        "",
    ]
    for example in topic.examples:
        lines.append(f"-- {example.number}. {example.title}")
        if example.description:
            lines.append(f"-- {example.description}")
        lines.append(_terminated(example.sql))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def split_statements(sql: str) -> list[str]:
    """Split a commented SQL script into individual statements.

    Comments are removed, while semicolons inside string literals and inside
    comments are ignored. Used by the Examples screen and the tests so every
    query runs on its own.
    """
    statements: list[str] = []
    buffer: list[str] = []
    in_string = False
    index = 0
    length = len(sql)

    while index < length:
        char = sql[index]

        if in_string:
            if char == "'":
                if index + 1 < length and sql[index + 1] == "'":
                    buffer.append("''")
                    index += 2
                    continue
                in_string = False
            buffer.append(char)
            index += 1
            continue

        if char == "'":
            in_string = True
            buffer.append(char)
            index += 1
            continue

        if char == "-" and sql.startswith("--", index):
            newline = sql.find("\n", index)
            if newline == -1:
                break
            buffer.append("\n")
            index = newline + 1
            continue

        if char == "/" and sql.startswith("/*", index):
            end = sql.find("*/", index + 2)
            index = length if end == -1 else end + 2
            buffer.append("\n")
            continue

        if char == ";":
            statement = "".join(buffer).strip()
            if statement:
                statements.append(statement)
            buffer = []
            index += 1
            continue

        buffer.append(char)
        index += 1

    trailing = "".join(buffer).strip()
    if trailing:
        statements.append(trailing)
    return statements
