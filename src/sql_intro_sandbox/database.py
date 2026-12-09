"""SQLite access for the terminal sandbox.

The bundled database is treated as an immutable source: it is only ever read,
or copied into the user's writable workspace. Every modifying statement runs
against ``workspace.sqlite``.

Connections are short-lived and opened per operation, so the UI's worker
thread never shares a connection with the main thread.
"""

from __future__ import annotations

import logging
import os
import shutil
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Optional

from . import queries
from .config import Settings
from .models import ColumnInfo, DatabaseStats, QueryResult

logger = logging.getLogger(__name__)

CONNECTION_TIMEOUT = 5.0


class DatabaseError(RuntimeError):
    """Base class for friendly, user-facing database problems."""


class WorkspaceError(DatabaseError):
    """The writable workspace cannot be created or opened."""


class QueryError(DatabaseError):
    """A SQL statement failed."""


class Database:
    """Owns the bundled/workspace relationship and runs SQL."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    # ------------------------------------------------------------------
    # Workspace lifecycle
    # ------------------------------------------------------------------
    @property
    def canonical_path(self) -> Path:
        return self.settings.canonical_db

    @property
    def workspace_path(self) -> Path:
        return self.settings.workspace_db

    def ensure_workspace(self) -> bool:
        """Create the writable copy on first launch.

        Returns ``True`` when a fresh copy was created, ``False`` when an
        existing workspace was reused.
        """
        if not self.canonical_path.is_file():
            raise WorkspaceError(
                "The bundled database is missing:\n"
                f"{self.canonical_path}\n\n"
                "Reinstall the package, then try again."
            )
        self.settings.ensure_directories()

        if not self.workspace_path.exists():
            self._copy_canonical()
            return True

        if not self._is_healthy(self.workspace_path):
            raise WorkspaceError(
                "The workspace database is damaged:\n"
                f"{self.workspace_path}\n\n"
                "Use Reset Database (Ctrl+Shift+R) to restore a clean copy. "
                "Your changes in this workspace will be replaced."
            )
        return False

    def _copy_canonical(self) -> None:
        temporary = self.workspace_path.with_suffix(".tmp")
        try:
            shutil.copyfile(self.canonical_path, temporary)
            os.replace(temporary, self.workspace_path)
        except OSError as exc:
            temporary.unlink(missing_ok=True)
            raise WorkspaceError(
                f"Could not create the workspace database at {self.workspace_path}: {exc}"
            ) from exc

    @staticmethod
    def _is_healthy(path: Path) -> bool:
        try:
            connection = sqlite3.connect(path, timeout=CONNECTION_TIMEOUT)
            try:
                result = connection.execute("PRAGMA integrity_check").fetchone()
            finally:
                connection.close()
        except sqlite3.Error:
            return False
        return bool(result) and result[0] == "ok"

    def reset_workspace(self) -> None:
        """Replace the workspace with a clean copy of the bundled database."""
        if not self.canonical_path.is_file():
            raise WorkspaceError("The bundled database is missing; nothing to reset from.")
        self.settings.ensure_directories()
        self._copy_canonical()
        logger.info("Workspace reset from %s", self.canonical_path)

    # ------------------------------------------------------------------
    # Connections
    # ------------------------------------------------------------------
    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        """Open the workspace database with predictable pragmas."""
        if not self.workspace_path.exists():
            self.ensure_workspace()
        try:
            connection = sqlite3.connect(
                self.workspace_path, timeout=CONNECTION_TIMEOUT
            )
        except sqlite3.Error as exc:
            raise WorkspaceError(f"Could not open the workspace database: {exc}") from exc
        try:
            connection.row_factory = sqlite3.Row
            connection.execute("PRAGMA foreign_keys = ON")
            yield connection
        finally:
            connection.close()

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------
    def execute(self, sql: str, limit: int = 500) -> QueryResult:
        """Run exactly one SQL statement and return a display-ready result."""
        statement = sql.strip()
        if not statement:
            raise QueryError("Nothing to run — the SQL editor is empty.")

        started = time.perf_counter()
        with self.connect() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(statement)
                elapsed_ms = (time.perf_counter() - started) * 1000

                if cursor.description is not None:
                    columns = [column[0] for column in cursor.description]
                    fetched = cursor.fetchmany(limit + 1)
                    truncated = len(fetched) > limit
                    rows = [tuple(row) for row in fetched[:limit]]
                    kind = "pragma" if statement.lstrip().upper().startswith("PRAGMA") else "select"
                    return QueryResult(
                        statement=statement,
                        kind=kind,
                        columns=columns,
                        rows=rows,
                        rowcount=len(rows),
                        elapsed_ms=elapsed_ms,
                        truncated=truncated,
                    )

                connection.commit()
                kind = self._statement_kind(statement)
                rowcount = cursor.rowcount if cursor.rowcount >= 0 else 0
                return QueryResult(
                    statement=statement,
                    kind=kind,
                    rowcount=rowcount,
                    elapsed_ms=elapsed_ms,
                )
            except (sqlite3.ProgrammingError, sqlite3.Warning) as exc:
                # Python 3.9 raises sqlite3.Warning for multiple statements;
                # newer versions raise ProgrammingError. Both are handled the
                # same way so the message is stable across supported Python
                # versions.
                connection.rollback()
                message = str(exc)
                if "one statement at a time" in message:
                    raise QueryError(
                        "Run one SQL statement at a time. "
                        "Remove the extra statements, or run them separately."
                    ) from exc
                raise QueryError(f"SQL error: {message}") from exc
            except sqlite3.Error as exc:
                connection.rollback()
                logger.debug("Query failed: %s", statement, exc_info=True)
                raise QueryError(f"SQL error: {exc}") from exc

    @staticmethod
    def _statement_kind(statement: str) -> str:
        keyword = statement.split(None, 1)[0].upper()
        if keyword in {
            "INSERT",
            "UPDATE",
            "DELETE",
            "REPLACE",
        }:
            return "change"
        return "ddl"

    # ------------------------------------------------------------------
    # Introspection and browsing
    # ------------------------------------------------------------------
    def stats(self) -> DatabaseStats:
        with self.connect() as connection:
            tables = [
                row[0]
                for row in connection.execute(queries.LIST_TABLES).fetchall()
            ]
            players_count: Optional[int] = None
            column_count = 0
            if "players" in tables:
                players_count = connection.execute(queries.COUNT_PLAYERS).fetchone()[0]
                column_count = len(self.table_columns("players", connection))
            return DatabaseStats(
                sqlite_version=sqlite3.sqlite_version,
                tables=tables,
                players_count=players_count,
                column_count=column_count,
            )

    def table_columns(
        self, table: str = "players", connection: Optional[sqlite3.Connection] = None
    ) -> list[ColumnInfo]:
        def read(conn: sqlite3.Connection) -> list[ColumnInfo]:
            rows = conn.execute(
                f"PRAGMA table_info({queries.quote_identifier(table)})"
            ).fetchall()
            return [
                ColumnInfo(
                    name=row["name"],
                    type=row["type"] or "",
                    not_null=bool(row["notnull"]),
                    default=row["dflt_value"],
                    primary_key=bool(row["pk"]),
                    description=queries.COLUMN_DESCRIPTIONS.get(row["name"], ""),
                )
                for row in rows
            ]

        if connection is not None:
            return read(connection)
        with self.connect() as conn:
            return read(conn)

    def table_sql(self, table: str = "players") -> str:
        with self.connect() as connection:
            row = connection.execute(queries.TABLE_SQL, (table,)).fetchone()
        return row[0] if row and row[0] else "-- Table definition not found."

    def players(self, search: str = "") -> tuple[list[str], list[tuple[Any, ...]]]:
        """Return columns and rows for the Browse screen."""
        with self.connect() as connection:
            if search.strip():
                term = f"%{search.strip()}%"
                cursor = connection.execute(queries.SEARCH_PLAYERS, (term,) * 6)
            else:
                cursor = connection.execute(queries.BROWSE_PLAYERS)
            columns = [column[0] for column in cursor.description or []]
            rows = [tuple(row) for row in cursor.fetchall()]
        return columns, rows
