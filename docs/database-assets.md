# Database assets

SQL Introduction Sandbox ships a snapshot of the educational database so it can
run offline from a single install. The **source of truth** is
[SQL Introduction Database](https://github.com/Awilum/sql-introduction-database);
this repository never edits the dataset by hand.

## What is bundled

```text
src/sql_intro_sandbox/assets/
├── database/
│   └── sql-introduction.sqlite
├── examples/
│   ├── 01-select.sql
│   ├── 02-sorting.sql
│   ├── 03-filtering.sql
│   ├── 04-aliases.sql
│   ├── 05-grouping.sql
│   └── 06-aggregate-functions.sql
└── database-manifest.json
```

Both the wheel and the source distribution include these files
(`[tool.setuptools.package-data]` in `pyproject.toml`).

## The manifest

`database-manifest.json` records where the bundle came from:

| Field | Meaning |
|---|---|
| `schema_version` | Manifest format version (currently 1) |
| `dataset_name` | `Players` |
| `dataset_version` | Contents of the Database repository's `DATASET_VERSION` |
| `source_repository` | Canonical Database repository URL |
| `source_revision` | Short git revision of the source checkout, or `unversioned` |
| `source_dirty` | Whether the source working tree had uncommitted changes |
| `sqlite_sha256` | SHA-256 of the bundled SQLite file |
| `record_count`, `column_count` | 50 players, 14 columns |
| `examples` | Every bundled example with its SHA-256 |

The manifest is written by the sync script; do not edit it by hand. With
`--timestamp`, a `synced_at` field is added; it is omitted by default so the
bundle stays reproducible.

## Synchronizing

Default source: a sibling checkout named `sql-introduction-database`. Override
with an argument or the `SQL_INTRO_DATABASE_REPO` environment variable.

```bash
# Generate or refresh the bundled assets
python scripts/sync_database_assets.py
python scripts/sync_database_assets.py --database-repo /path/to/sql-introduction-database

# Verify the bundle matches the source (no writes, exits non-zero on mismatch)
python scripts/sync_database_assets.py --check
```

The script validates **before writing anything**:

1. `DATASET_VERSION` exists and is not empty.
2. The SQLite file opens read-only and passes `PRAGMA integrity_check`.
3. Exactly one non-internal table, `players`, exists.
4. It contains 50 records and 14 columns.
5. The six expected example files are present with no extras.

It then copies the database through a temporary file, verifies the checksum of
the copy, copies the examples deterministically, and writes the manifest. If any
step fails, the existing valid bundle is left untouched.

## Version compatibility

- Database releases own the canonical dataset.
- Each Sandbox release bundles one identified dataset version.
- The Overview screen displays the bundled version.
- `docs/installation.md` and the README state the compatible version.

There is no runtime resolver and no download at startup: an installed Sandbox
always has everything it needs. Updating the dataset means rebuilding the
bundle, bumping the Sandbox version and shipping a new release.

## Release checklist

```bash
git -C ../sql-introduction-database status      # source state is intentional
python scripts/sync_database_assets.py
python scripts/sync_database_assets.py --check
python -m build
python -m pytest
```

Then inspect the README screenshots, confirm the dataset version in the
manifest, and publish only with explicit authorization.

## Tests

`tests/test_assets.py` asserts that the manifest exists, the version matches
`Settings`, the bundled file matches `sqlite_sha256`, every example matches its
checksum, the database opens read-only and all assets live inside the installed
package rather than a sibling checkout.
