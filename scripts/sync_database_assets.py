#!/usr/bin/env python3
"""Synchronize the bundled database and examples from SQL Introduction Database.

SQL Introduction Database is the single source of truth for the dataset. This
script copies a compatible snapshot into the Sandbox package and records its
provenance, so a release is reproducible and works offline.

    python scripts/sync_database_assets.py
    python scripts/sync_database_assets.py --database-repo /path/to/repo
    python scripts/sync_database_assets.py --check

The default source is a sibling checkout named ``sql-introduction-database``;
``SQL_INTRO_DATABASE_REPO`` overrides it. Every check runs against the source
before anything is written, so invalid assets never replace a good bundle.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = REPO_ROOT / "src" / "sql_intro_sandbox" / "assets"
DATABASE_ASSET = Path("database") / "sql-introduction.sqlite"
EXAMPLES_ASSET = Path("examples")
MANIFEST_NAME = "database-manifest.json"

EXPECTED_RECORDS = 50
EXPECTED_COLUMNS = 14
EXPECTED_EXAMPLES = (
    "01-select.sql",
    "02-sorting.sql",
    "03-filtering.sql",
    "04-aliases.sql",
    "05-grouping.sql",
    "06-aggregate-functions.sql",
)
SOURCE_REPOSITORY = "https://github.com/Awilum/sql-introduction-database"


class SyncError(RuntimeError):
    """The source repository or the resulting bundle is not valid."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_database_repo(explicit: Optional[str]) -> Path:
    """Resolve the Database checkout, failing with an actionable message."""
    candidates: list[Path] = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    env = os.environ.get("SQL_INTRO_DATABASE_REPO")
    if env:
        candidates.append(Path(env).expanduser())
    candidates.append(REPO_ROOT.parent / "sql-introduction-database")

    for candidate in candidates:
        if (candidate / "database" / "sqlite" / "sql-introduction.sqlite").is_file():
            return candidate.resolve()
    searched = "\n  ".join(str(path) for path in candidates)
    raise SyncError(
        "Could not find a SQL Introduction Database checkout.\n"
        f"Searched:\n  {searched}\n\n"
        "Pass one explicitly:\n"
        "  python scripts/sync_database_assets.py "
        "--database-repo /path/to/sql-introduction-database"
    )


def source_revision(repo: Path) -> tuple[str, bool]:
    """Return the commit id (or ``unversioned``) and whether the tree is dirty."""
    try:
        revision = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "--short", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return "unversioned", False
    return revision or "unversioned", bool(status.strip())


def validate_source(repo: Path) -> dict:
    """Validate the authoritative database and examples; return provenance."""
    db_path = repo / "database" / "sqlite" / "sql-introduction.sqlite"
    version_path = repo / "DATASET_VERSION"
    examples_dir = repo / "examples"

    if not db_path.is_file():
        raise SyncError(f"Missing canonical database: {db_path}")
    if not version_path.is_file():
        raise SyncError(
            f"Missing {version_path.name}. The Database repository must declare the "
            "dataset version that this bundle is compatible with."
        )
    version = version_path.read_text(encoding="utf-8").strip()
    if not version:
        raise SyncError(f"{version_path} is empty")

    if not examples_dir.is_dir():
        raise SyncError(f"Missing examples directory: {examples_dir}")
    example_files = sorted(examples_dir.glob("*.sql"))
    names = [path.name for path in example_files]
    if names != list(EXPECTED_EXAMPLES):
        raise SyncError(
            "Unexpected example set.\n"
            f"  expected: {', '.join(EXPECTED_EXAMPLES)}\n"
            f"  found:    {', '.join(names) or '(none)'}"
        )

    try:
        connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            tables = [
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table' "
                    "AND name NOT LIKE 'sqlite_%' ORDER BY name"
                )
            ]
            if tables != ["players"]:
                raise SyncError(f"Expected exactly one table (players), found {tables}")
            count = connection.execute("SELECT COUNT(*) FROM players").fetchone()[0]
            columns = connection.execute("PRAGMA table_info(players)").fetchall()
            integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        finally:
            connection.close()
    except sqlite3.Error as exc:
        raise SyncError(f"Could not read the canonical database: {exc}") from exc

    if count != EXPECTED_RECORDS:
        raise SyncError(f"Expected {EXPECTED_RECORDS} players, found {count}")
    if len(columns) != EXPECTED_COLUMNS:
        raise SyncError(f"Expected {EXPECTED_COLUMNS} columns, found {len(columns)}")
    if integrity != "ok":
        raise SyncError(f"SQLite integrity check failed: {integrity}")

    revision, dirty = source_revision(repo)
    return {
        "dataset_version": version,
        "sqlite_path": db_path,
        "sqlite_sha256": sha256_file(db_path),
        "record_count": count,
        "column_count": len(columns),
        "source_revision": revision,
        "source_dirty": dirty,
        "examples": example_files,
    }


def built_manifest(info: dict, timestamp: Optional[str]) -> dict:
    manifest = {
        "schema_version": 1,
        "dataset_name": "Players",
        "dataset_version": info["dataset_version"],
        "source_repository": SOURCE_REPOSITORY,
        "source_revision": info["source_revision"],
        "source_dirty": info["source_dirty"],
        "sqlite_sha256": info["sqlite_sha256"],
        "record_count": info["record_count"],
        "column_count": info["column_count"],
        "examples": [
            {"file": path.name, "sha256": sha256_file(path)}
            for path in info["examples"]
        ],
    }
    if timestamp:
        manifest["synced_at"] = timestamp
    return manifest


def read_manifest() -> dict:
    path = ASSETS_DIR / MANIFEST_NAME
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def check_bundle(info: dict) -> int:
    """Verify the bundled assets match the source without writing anything."""
    db_asset = ASSETS_DIR / DATABASE_ASSET
    manifest = read_manifest()
    problems: list[str] = []

    if not db_asset.is_file():
        problems.append(f"missing bundled database: {db_asset}")
    elif sha256_file(db_asset) != info["sqlite_sha256"]:
        problems.append("bundled database checksum does not match the source")

    if manifest.get("dataset_version") != info["dataset_version"]:
        problems.append(
            "manifest dataset_version is "
            f"{manifest.get('dataset_version')!r}, source is {info['dataset_version']!r}"
        )
    if manifest.get("sqlite_sha256") != info["sqlite_sha256"]:
        problems.append("manifest checksum does not match the source database")

    for path in info["examples"]:
        bundled = ASSETS_DIR / EXAMPLES_ASSET / path.name
        if not bundled.is_file():
            problems.append(f"missing bundled example: {path.name}")
        elif sha256_file(bundled) != sha256_file(path):
            problems.append(f"bundled example is stale: {path.name}")

    if problems:
        print("Asset bundle is out of sync:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 1
    print("Asset bundle matches SQL Introduction Database.")
    return 0


def sync(info: dict, timestamp: Optional[str]) -> None:
    """Copy validated assets and write the manifest."""
    (ASSETS_DIR / "database").mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / EXAMPLES_ASSET).mkdir(parents=True, exist_ok=True)

    target_db = ASSETS_DIR / DATABASE_ASSET
    temporary = target_db.with_suffix(".sqlite.tmp")
    shutil.copyfile(info["sqlite_path"], temporary)
    if sha256_file(temporary) != info["sqlite_sha256"]:
        temporary.unlink(missing_ok=True)
        raise SyncError("Copied database checksum does not match the source")
    temporary.replace(target_db)

    for path in info["examples"]:
        shutil.copyfile(path, ASSETS_DIR / EXAMPLES_ASSET / path.name)

    manifest = built_manifest(info, timestamp)
    (ASSETS_DIR / MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="sync_database_assets.py",
        description="Synchronize SQL Introduction Sandbox assets from SQL Introduction Database.",
    )
    parser.add_argument(
        "--database-repo",
        help="path to the sql-introduction-database checkout "
        "(default: a sibling checkout, or SQL_INTRO_DATABASE_REPO)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify that the bundled assets match the source without writing",
    )
    parser.add_argument(
        "--timestamp",
        action="store_true",
        help="record the current UTC time in the manifest (off by default for reproducibility)",
    )
    args = parser.parse_args(argv)

    try:
        repo = find_database_repo(args.database_repo)
        info = validate_source(repo)
    except SyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Source:  {repo}")
    print(f"Dataset: {info['dataset_version']} · {info['record_count']} players · "
          f"{info['column_count']} columns")
    print(f"Revision: {info['source_revision']}"
          + (" (dirty working tree)" if info["source_dirty"] else ""))

    if args.check:
        return check_bundle(info)

    timestamp = None
    if args.timestamp:
        from datetime import datetime, timezone

        timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    try:
        sync(info, timestamp)
    except (OSError, SyncError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {ASSETS_DIR.relative_to(REPO_ROOT)}/database/{DATABASE_ASSET.name}")
    print(f"Copied {len(info['examples'])} examples")
    print(f"Checksum: {info['sqlite_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
