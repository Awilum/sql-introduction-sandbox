# Troubleshooting

## `sql-introduction-sandbox: command not found`

The virtual environment is not active, or the package is not installed. Check:

```bash
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -e .
```

You can always run the module directly:

```bash
python -m sql_intro_sandbox
```

## `Could not find the bundled database`

The installed package is incomplete, for example a wheel built without assets or
a partially extracted archive. Reinstall:

```bash
python -m pip install --force-reinstall .
```

Maintainers can point at a working assets directory:

```bash
SQL_INTRO_SANDBOX_ASSETS=/path/to/assets sql-introduction-sandbox
```

and regenerate a bundle with `python scripts/sync_database_assets.py`.

## Colours look wrong or the layout is broken

Use a 256-colour terminal. On Windows, prefer Windows Terminal over the legacy
console. The layout adapts down to about 60×20; below that, enlarge the window
or reduce the font size.

## SQL syntax highlighting is missing

The `syntax` extra did not install tree-sitter. Reinstall:

```bash
python -m pip install "textual[syntax]"
```

The editor keeps working without highlighting.

## `database is locked`

Another process is writing to `workspace.sqlite` — a SQLite GUI or a second copy
of the app. Close the other client and run the query again. If it persists,
Reset the workspace.

## The workspace is damaged

The app reports the problem and refuses to overwrite it silently. Reset with
**Reset database** on the Overview screen, `Ctrl+Shift+R`, or:

```bash
sql-introduction-sandbox --reset
```

Your workspace changes will be lost; the bundled database is not affected.

## I want to start over completely

```bash
sql-introduction-sandbox --reset --yes
```

To also discard logs, delete the application data directory for your OS:

| OS | Directory |
|---|---|
| macOS | `~/Library/Application Support/sql-introduction-sandbox/` |
| Linux | `~/.local/share/sql-introduction-sandbox/` |
| Windows | `%LOCALAPPDATA%\sql-introduction-sandbox\` |

Logs are in the platform log directory (macOS: `~/Library/Logs/`,
Linux: `~/.local/state/`, Windows: `%LOCALAPPDATA%`).

## `You can only execute one statement at a time`

The console runs one statement per Run. Select a single statement, or delete the
extra ones. The Examples screen runs one statement per **Run example**, places a
single example into the editor with **Load into SQL Console**, and turns
**Load all topic examples** into a commented script with one statement per run.

## Python version errors

Python 3.9 or newer is required. Check with `python --version`. If your system
Python is older, install a current version and recreate the virtual environment.

## Reporting a problem

Include the output of:

```bash
sql-introduction-sandbox --version
```

and the relevant lines from the log file. The version output lists the
application, Python and SQLite versions.
