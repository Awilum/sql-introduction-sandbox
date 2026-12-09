"""The bundled database assets are complete, synchronized and self-contained."""

from __future__ import annotations

import hashlib
import json
import sqlite3


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest(settings):
    return json.loads(settings.manifest_path.read_text(encoding="utf-8"))


def test_manifest_is_present_and_versioned(settings):
    data = manifest(settings)
    assert data["schema_version"] == 1
    assert data["dataset_name"] == "Players"
    assert data["dataset_version"]
    assert data["dataset_version"] == settings.dataset_version
    assert data["source_repository"] == "https://github.com/Awilum/sql-introduction-database"
    assert data["record_count"] == 50
    assert data["column_count"] == 14


def test_bundled_database_matches_the_manifest_checksum(settings):
    data = manifest(settings)
    assert sha256(settings.canonical_db) == data["sqlite_sha256"]


def test_bundled_database_is_usable_without_the_database_repository(settings):
    connection = sqlite3.connect(f"file:{settings.canonical_db}?mode=ro", uri=True)
    try:
        assert connection.execute("SELECT COUNT(*) FROM players").fetchone()[0] == 50
        assert connection.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    finally:
        connection.close()

    # Assets live inside the installed package, not in a sibling checkout.
    assets = settings.assets_root
    assert (assets / "database" / "sql-introduction.sqlite").is_file()
    assert (assets / "examples").is_dir()
    assert assets.parent.name == "sql_intro_sandbox"


def test_every_manifest_example_is_bundled_and_current(settings):
    data = manifest(settings)
    assert [entry["file"] for entry in data["examples"]] == [
        "01-select.sql",
        "02-sorting.sql",
        "03-filtering.sql",
        "04-aliases.sql",
        "05-grouping.sql",
        "06-aggregate-functions.sql",
    ]
    for entry in data["examples"]:
        path = settings.examples_dir / entry["file"]
        assert path.is_file(), entry["file"]
        assert sha256(path) == entry["sha256"], entry["file"]


def test_manifest_has_provenance(settings):
    data = manifest(settings)
    assert data["source_revision"]
    assert isinstance(data["source_dirty"], bool)


def test_workspace_is_outside_the_package_assets(settings):
    assert settings.workspace_db.name == "workspace.sqlite"
    assert settings.assets_root not in settings.workspace_db.parents
