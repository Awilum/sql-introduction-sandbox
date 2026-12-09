# SQL Introduction Sandbox

**A free, offline SQL playground for your terminal — built with Python, Textual
and SQLite.**

Browse a real 50-record database, write SQL with syntax highlighting, run it
with `Ctrl+Enter`, inspect results and the schema, and load the examples from
the [SQL Introduction](https://github.com/Awilum/sql-introduction) book. It
installs in one command, needs no MySQL server, no browser and no network
connection, and keeps your experiments in a private workspace.

```text
Overview | Browse | SQL Console | Examples | Schema
```

## Why install it

- **A real database, not a toy prompt.** A `players` table with 50 records,
  14 columns, NULLs, dates, ranks and win rates — the same data used in the
  book and the free course.
- **Offline by design.** The database and examples ship inside the package.
  There is no server, no download at startup and no telemetry.
- **Safe to experiment.** Every statement runs against a writable copy; Reset
  restores a clean database and the bundled file is never modified.
- **Keyboard-first.** Five screens, clear shortcuts, a command palette and a
  result table with timings and row limits.
- **Small dependency footprint.** Python 3.9+, `textual[syntax]` and
  `platformdirs`. SQL execution uses the standard-library `sqlite3` module.

Built for people learning SQL who prefer the terminal: students, Python
developers, teachers preparing exercises and anyone who wants a local SQL
scratchpad that works on a train.

## Features

- **SQL Console** — a syntax-highlighted editor with line numbers, `Ctrl+Enter`
  or `F5` to run, execution timings, affected-row feedback and one-line errors
  instead of tracebacks.
- **Browse** — all 50 players in a searchable table; selecting a row shows the
  full profile, including explicit `NULL` values.
- **Examples** — an interactive browser for the six curated book topics. Pick
  a topic, pick one individual query, run it, load it into the SQL Console,
  copy it, or load a whole topic as a commented script. The SQL files bundled in
  the package are the source of truth.
- **Schema** — types, primary key, nullability, defaults, English descriptions
  and the real `CREATE TABLE` statement read from SQLite.
- **Overview** — live record, column and table counts, SQLite and dataset
  versions, workspace path and orientation.
- **Workspace and Reset** — a per-user copy of the database, persistent between
  launches, with a confirmation dialog before resetting.
- **DML and DDL** — `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP` and
  `PRAGMA` all work in the workspace.
- **Result limits** — output is capped (500 rows by default) and the UI says
  when it was truncated.

## Quick start

```bash
git clone https://github.com/Awilum/sql-introduction-sandbox.git
cd sql-introduction-sandbox

python3 -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1

python -m pip install -e .
sql-introduction-sandbox
```

Windows (PowerShell):

```powershell
git clone https://github.com/Awilum/sql-introduction-sandbox.git
cd sql-introduction-sandbox

py -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -e .
sql-introduction-sandbox
```

If PowerShell blocks activation, run
`Set-ExecutionPolicy -Scope Process RemoteSigned` for the current session.

You can also launch the module directly:

```bash
python -m sql_intro_sandbox
```

Command-line options:

```bash
sql-introduction-sandbox --help
sql-introduction-sandbox --version
sql-introduction-sandbox --reset        # asks for confirmation
sql-introduction-sandbox --reset --yes
```

**Requirements:** Python 3.9 or newer (3.11+ recommended), a 256-colour
terminal, and roughly 20 MB of disk space. macOS, Linux and Windows are
supported. No MySQL server, browser or network connection is required after
installation.

## First launch

The Overview screen confirms the database is loaded and shows the dataset
version. On first launch the bundled database is copied to a per-user
workspace. A good first query:

```sql
SELECT nickname, city, level, rating
FROM players
WHERE level > 40
ORDER BY rating DESC
LIMIT 8;
```

Press `Ctrl+Enter`. The SQL Console shows the rows, the execution time and the
row count:

```text
nickname        city             level   rating
AdmiralB        Санкт-Петербург     91     3600
ThunderStrike   Новосибирск         89     3450
SiberianLion    Красноярск          82     3200
MountainQueen   Екатеринбург        77     3100
AltaiShaman     Барнаул             72     2980
ForestHunter    Хабаровск           70     2950
NightWolf       Казань              73     2900
BaikalSeal      Иркутск             68     2850
```

Try the other screens: **Browse** for the raw data, **Examples** for guided
queries, **Schema** when you forget a column.

## The five screens

| Screen | What it does |
|---|---|
| **Overview** | Identity, dataset version, live statistics, workspace path, shortcuts |
| **Browse** | Searchable table of all players with a profile panel |
| **SQL Console** | Editor, Run/Clear/Examples actions, status line, result table |
| **Examples** | Interactive browser: topics, individual queries, run / load / copy |
| **Schema** | Column metadata and the real `CREATE TABLE` statement |

## Keyboard shortcuts

| Keys | Action |
|---|---|
| `Ctrl+Enter` / `F5` | Run the current query |
| `Ctrl+E` | Open the Examples browser |
| `Ctrl+L` | Clear the SQL editor |
| `Ctrl+R` | Refresh the current view |
| `Ctrl+Shift+R` | Reset the workspace database |
| `F1` / `?` | Help |
| `Tab` / `Shift+Tab` | Move focus between controls |
| `Ctrl+P` | Command palette |
| `Ctrl+Q` | Quit |

Typing `?`, `q` or `l` inside the editor types characters; shortcuts only fire
with their modifiers. Standard editing keys (`Ctrl+A`, `Ctrl+C`, arrow keys,
`Home`, `End`) keep their normal behaviour.

## Workspace and reset

The bundled database is immutable. On first launch it is copied to:

| OS | Workspace |
|---|---|
| macOS | `~/Library/Application Support/sql-introduction-sandbox/workspace.sqlite` |
| Linux | `~/.local/share/sql-introduction-sandbox/workspace.sqlite` |
| Windows | `%LOCALAPPDATA%\sql-introduction-sandbox\workspace.sqlite` |

Your tables and rows persist there between launches. **Reset database** (the
Overview button or `Ctrl+Shift+R`) asks for confirmation, restores a clean copy
and refreshes every screen. `sql-introduction-sandbox --reset` does the same
from the command line.

Set `SQL_INTRO_SANDBOX_HOME` to keep the workspace and logs somewhere else —
useful for a USB stick or a classroom machine.

## Database compatibility

The Sandbox bundles **SQL Introduction Database 1.0.0**: the `players` table
with 50 records and the six educational examples. The dataset itself is
maintained in
[SQL Introduction Database](https://github.com/Awilum/sql-introduction-database),
which is the single source of truth.

Each release records what it bundles in
`src/sql_intro_sandbox/assets/database-manifest.json`:

| Field | Meaning |
|---|---|
| `dataset_version` | Version from the Database repository's `DATASET_VERSION` |
| `source_repository` | Canonical database repository |
| `source_revision` | Database commit the bundle was generated from |
| `sqlite_sha256` | SHA-256 checksum of the bundled SQLite file |
| `record_count`, `column_count` | 50 players, 14 columns |
| `examples` | Included files with their checksums |

Maintainers refresh the bundle from a sibling Database checkout:

```bash
python scripts/sync_database_assets.py
python scripts/sync_database_assets.py --database-repo /path/to/sql-introduction-database
python scripts/sync_database_assets.py --check   # verify without writing
```

The sync script validates the source database (one `players` table, 50 rows,
14 columns, integrity check), copies the examples deterministically and fails
before writing if anything is wrong. Bundled assets are part of both the wheel
and the source distribution, so `pip install` gives a complete, offline
application.

## Development

```bash
python -m pip install -e ".[dev]"
python -m pytest              # the full suite: database, examples, assets, TUI
python scripts/sync_database_assets.py --check
```

The suite launches the real application with Textual's pilot, runs real queries
against a temporary workspace and covers navigation, results, errors, DML, DDL,
examples, reset, persistence, resizing, keyboard shortcuts, the bundled asset
checksums and packaging expectations. It imports nothing from the Database
repository.

See [docs/architecture.md](docs/architecture.md) for the design.

## Documentation

- [Installation](docs/installation.md) — macOS, Linux, Windows, options
- [Usage](docs/usage.md) — screens, querying, examples, schema
- [Keyboard shortcuts](docs/keyboard-shortcuts.md)
- [Architecture](docs/architecture.md)
- [Database assets](docs/database-assets.md) — synchronization and releases
- [Troubleshooting](docs/troubleshooting.md)
- [Russian README](README.ru.md)

## Explore the SQL learning ecosystem

| Project | What it gives you |
|---|---|
| [SQL Introduction](https://github.com/Awilum/sql-introduction) — [read online](https://sql.sergeyromanenko.com/books/sql-introduction/) | A free book that teaches SQL and relational databases from scratch |
| [SQL Introduction Database](https://github.com/Awilum/sql-introduction-database) | The Players dataset, MySQL and SQLite scripts and SQL examples — the source of this app's data |
| **SQL Introduction Sandbox** (this repository) | This offline terminal SQL playground |
| [SQL Website](https://sql.sergeyromanenko.com/) | Browser SQL sandbox, free SQL games, tools, the free course and all materials |

Prefer the browser? Use the [online SQL sandbox](https://sql.sergeyromanenko.com/sandbox/)
for zero-install practice. The book and the [free course](https://sql.sergeyromanenko.com/courses/sql-introduction/)
use MySQL; this app and the browser sandbox use SQLite. The educational queries
behave the same, while date and string functions can differ.

## License and attribution

**Application code:** MIT — see [LICENSE](LICENSE).
**Bundled dataset and SQL examples:** MIT, synchronized from SQL Introduction
Database.
**Documentation and screenshots:** © Sergey Romanenko, CC BY-NC 4.0.
See [NOTICE.md](NOTICE.md) for the exact scope.

The SQL Introduction book is © Sergey Romanenko, CC BY-NC 4.0.

Author: **Sergey Romanenko** — [website](https://sergeyromanenko.com/) ·
[GitHub](https://github.com/Awilum) · [Telegram](https://awilum.t.me)
