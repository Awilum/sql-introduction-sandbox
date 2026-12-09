# Architecture

The Sandbox is a small Textual application wrapped around SQLite. It is
deliberately boring: no server, no database driver beyond the standard library,
no background daemons and no network calls.

## Package layout

```text
src/sql_intro_sandbox/
├── __init__.py          identity and version
├── __main__.py          CLI: --help, --version, --reset, launch
├── app.py               Textual App, tabs, bindings, workers, reset flow
├── config.py            asset discovery, platform dirs, settings
├── database.py          workspace lifecycle, SQL execution, introspection
├── examples.py          bundled example discovery and statement splitting
├── models.py            QueryResult, ColumnInfo, DatabaseStats, Example
├── queries.py           SQL constants and column descriptions
├── assets/
│   ├── database/        synchronized SQLite database
│   ├── examples/        synchronized SQL example files
│   └── database-manifest.json
├── screens/             Overview, Browse, Console, Examples, Schema,
│                        Confirm (modal), Help (modal)
└── widgets/             SqlEditor, ResultTable, SchemaView, PlayerDetails,
                         StatusBar
```

`screens/*` modules are tab panes, not separate modal screens; `confirm.py` and
`help.py` are modals. Screens talk to `self.app.database` and never embed SQL —
statements live in `queries.py` and data files live in `assets/`.

## Asset discovery

`config.py` resolves the assets directory in this order:

1. `SQL_INTRO_SANDBOX_ASSETS`, for maintainers pointing at a working copy,
2. the installed package's `assets/` directory via `importlib.resources`,
3. `assets/` next to the module, for a plain source checkout.

`Settings` holds every resolved path once per run: the bundled database, the
examples directory, the workspace database, the log directory, the row limit
and the dataset version read from the manifest. Nothing assumes the current
working directory.

## Database model

- The bundled `assets/database/sql-introduction.sqlite` file is **read-only**.
- On first launch it is copied to `workspace.sqlite` in the platform data
  directory. All queries run there.
- Connections are opened per operation and closed immediately, so the UI's
  worker thread never shares a connection with the main thread.
- `PRAGMA foreign_keys = ON` and `PRAGMA integrity_check` are used for
  predictable behaviour and workspace health checks.
- Reset copies the bundled file over the workspace atomically (`copyfile` to a
  temporary name, then `os.replace`). A corrupt workspace is reported, not
  deleted.

`Database.execute` accepts exactly one statement. `SELECT` and `PRAGMA` return
columns and rows with a truncation flag; DML commits and returns the affected
row count; DDL confirms success. SQLite errors become `QueryError` with a
single readable line.

## UI concurrency

Queries run in a Textual thread worker (`@work(thread=True, exclusive=True)`).
The worker sends results back with `call_from_thread`, so the event loop never
blocks. After a modifying statement, the app refreshes Overview, Browse and
Schema so counts and data stay in sync.

## Visual design

Screen colours come from the official brandbook and are declared once, in
`src/sql_intro_sandbox/theme.py` (Python constants and the Textual theme) and
mirrored in `src/sql_intro_sandbox/styles/brandbook.tcss` (Textual CSS custom
properties). Source of truth:

- <https://sergeyromanenko.com/about/brandbook/>

The palette is light-only and warm: paper `#f3f0eb` background, surface
`#faf7f2`, card `#fffefd`, ink `#302d29`, muted `#655d51`, label `#726857`,
line `#e4dcce`, rule `#cfc3ae`, terracotta `#9a5b3c` (primary interaction
accent), olive `#5f6647`, ochre `#a8863c`, stone `#b8a994`, hover wash
`#f1ebe1`, accent foreground `#fffaf5`. Typography roles (Instrument Serif,
Inter, IBM Plex Mono) are owned by the terminal emulator and are applied through
weight, italics and alignment inside the terminal.

## Testing

`tests/` needs no running terminal:

- `test_database.py` — workspace lifecycle, SQL execution, errors, reset.
- `test_queries.py` — dataset integrity and the book's known results.
- `test_examples.py` — metadata parsing and statement splitting.
- `test_assets.py` — manifest, checksums, provenance and self-containment.
- `test_app.py` — the real app with Textual's pilot: navigation, query results,
  DML/DDL, examples, reset, persistence, resizing and shortcuts.

Fixtures point `SQL_INTRO_SANDBOX_HOME` at a temporary directory, so the user's
real workspace is never touched.

## What is deliberately absent

No web server, no ORM, no Pandas, no browser runtime and no database download at
startup. Adding any of these would break the offline, single-package promise.

## Related

- [Database assets](database-assets.md) — how the bundle is built
- [Installation](installation.md)
- [Usage](usage.md)
