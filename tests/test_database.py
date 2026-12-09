"""Tests for workspace handling and SQL execution (no Textual required)."""

from __future__ import annotations

import dataclasses
import hashlib
import sqlite3

import pytest

from sql_intro_sandbox.database import Database, QueryError, WorkspaceError


def _canonical_rows(path):
    connection = sqlite3.connect(path)
    try:
        return connection.execute(
            "SELECT nickname, city, country, level, rating, guild FROM players ORDER BY id"
        ).fetchall()
    finally:
        connection.close()


def test_bundled_database_contains_50_rows(settings):
    assert settings.canonical_db.is_file()
    assert settings.assets_root in settings.canonical_db.parents
    rows = _canonical_rows(settings.canonical_db)
    assert len(rows) == 50
    assert rows[0][0] == "AlphaKnight"
    assert rows[-1][0] == "Lia"
    assert {row[2] for row in rows} == {"Россия"}


def test_first_launch_creates_workspace(settings, database):
    assert database.workspace_path.is_file()
    assert database.workspace_path != settings.canonical_db
    connection = sqlite3.connect(database.workspace_path)
    try:
        assert connection.execute("SELECT COUNT(*) FROM players").fetchone()[0] == 50
    finally:
        connection.close()


def test_existing_workspace_is_reused(settings):
    db = Database(settings)
    assert db.ensure_workspace() is True
    assert db.ensure_workspace() is False


def test_writes_never_touch_the_bundled_database(settings, database):
    before = hashlib.sha256(settings.canonical_db.read_bytes()).hexdigest()
    database.execute("DELETE FROM players")
    database.execute("CREATE TABLE scratch (id INTEGER)")
    after = hashlib.sha256(settings.canonical_db.read_bytes()).hexdigest()
    assert before == after
    assert len(_canonical_rows(settings.canonical_db)) == 50


def test_select_returns_columns_and_rows(database):
    result = database.execute("SELECT nickname, level FROM players WHERE id = 3")
    assert result.columns == ["nickname", "level"]
    assert result.rows == [("ThunderStrike", 89)]
    assert result.kind == "select"
    assert result.elapsed_ms >= 0


def test_result_truncation_respects_the_limit(database):
    result = database.execute("SELECT * FROM players", limit=10)
    assert len(result.rows) == 10
    assert result.truncated is True
    assert database.execute("SELECT * FROM players", limit=500).truncated is False


def test_insert_update_and_delete_affect_rows(database):
    inserted = database.execute(
        "INSERT INTO players (nickname, email, city, level, rating, registration_date) "
        "VALUES ('WorkspaceTester', 'tester@example.com', 'Москва', 7, 700, '2026-01-01')"
    )
    assert inserted.kind == "change"
    assert inserted.rowcount == 1

    updated = database.execute(
        "UPDATE players SET level = 8 WHERE nickname = 'WorkspaceTester'"
    )
    assert updated.rowcount == 1

    deleted = database.execute("DELETE FROM players WHERE nickname = 'WorkspaceTester'")
    assert deleted.rowcount == 1


def test_ddl_create_alter_and_drop(database):
    assert database.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT)").kind == "ddl"
    assert database.execute("ALTER TABLE notes ADD COLUMN author TEXT").kind == "ddl"
    result = database.execute("SELECT name FROM sqlite_master WHERE name = 'notes'")
    assert result.rows == [("notes",)]
    database.execute("INSERT INTO notes (body, author) VALUES ('hello', 'learner')")
    assert database.execute("SELECT body FROM notes").rows == [("hello",)]
    assert database.execute("DROP TABLE notes").kind == "ddl"
    assert database.execute(
        "SELECT name FROM sqlite_master WHERE name = 'notes'"
    ).rows == []


def test_pragma_returns_rows(database):
    result = database.execute("PRAGMA table_info(players)")
    assert result.kind == "pragma"
    assert len(result.rows) == 14


def test_invalid_sql_raises_a_friendly_error(database):
    with pytest.raises(QueryError) as excinfo:
        database.execute("SELEC * FROM players")
    message = str(excinfo.value)
    assert message.startswith("SQL error:")
    assert "syntax error" in message
    assert "Traceback" not in message


def test_multiple_statements_get_a_clear_message(database):
    with pytest.raises(QueryError) as excinfo:
        database.execute("SELECT 1; SELECT 2;")
    assert "one SQL statement at a time" in str(excinfo.value)


def test_empty_statement_is_rejected(database):
    with pytest.raises(QueryError, match="Nothing to run"):
        database.execute("   ")


def test_failed_change_rolls_back(database):
    with pytest.raises(QueryError):
        database.execute(
            "INSERT INTO players (nickname, email, city, level, rating, registration_date) "
            "VALUES ('Broken', 'broken@example.com', 'Москва', 1, 1, '2026-01-01'), "
            "('Broken2', 'broken2@example.com', 'Москва', 1, 1)"
        )
    assert database.execute(
        "SELECT COUNT(*) FROM players WHERE nickname LIKE 'Broken%'"
    ).rows == [(0,)]


def test_stats_read_from_sqlite(database):
    stats = database.stats()
    assert stats.tables == ["players"]
    assert stats.players_count == 50
    assert stats.column_count == 14
    assert stats.table_count == 1
    assert stats.sqlite_version


def test_column_metadata(database):
    columns = database.table_columns("players")
    assert [column.name for column in columns][:3] == ["id", "nickname", "email"]
    by_name = {column.name: column for column in columns}
    assert by_name["id"].primary_key is True
    assert by_name["guild"].nullable is True
    assert by_name["nickname"].nullable is False
    assert "Россия" in (by_name["country"].default or "")
    assert by_name["nickname"].description


def test_reset_restores_the_original_dataset(database):
    database.execute("DELETE FROM players")
    database.execute("CREATE TABLE extra (id INTEGER)")
    database.reset_workspace()
    assert database.execute("SELECT COUNT(*) FROM players").rows == [(50,)]
    assert database.execute(
        "SELECT name FROM sqlite_master WHERE name = 'extra'"
    ).rows == []


def test_corrupted_workspace_is_reported_and_recoverable(settings):
    settings.ensure_directories()
    settings.workspace_db.write_bytes(b"not a sqlite database at all")
    db = Database(settings)
    with pytest.raises(WorkspaceError, match="damaged"):
        db.ensure_workspace()
    db.reset_workspace()
    assert db.ensure_workspace() is False
    assert db.execute("SELECT COUNT(*) FROM players").rows == [(50,)]


def test_missing_bundled_database_reports_a_useful_error(settings, tmp_path):
    broken = Database(
        dataclasses.replace(settings, canonical_db=tmp_path / "nope.sqlite")
    )
    with pytest.raises(WorkspaceError, match="bundled database is missing"):
        broken.ensure_workspace()
