# Usage

```bash
sql-introduction-sandbox
```

The application opens on **Overview**. Five sections are available from the tab
bar: `Overview | Browse | SQL Console | Examples | Schema`.

## Overview

Shows the database name, the bundled dataset version, the SQLite version, the
number of tables, records and columns, the workspace path, a map of the
sections and the keyboard shortcuts. Every number is read from the workspace
database, so it stays correct after you modify data.

Buttons: **Refresh** and **Reset database**.

## Browse

A table of all players. The filter box searches nickname, email, city, country,
rank and guild; the count line reports how many rows match. Selecting a row —
with the mouse or the arrow keys — shows the full profile on the right. `NULL`
is displayed explicitly, so you can see which players have no guild.

**Refresh** reloads the table after your own `INSERT`, `UPDATE` or `DELETE`.

## SQL Console

The main screen. Write one SQL statement and press `Ctrl+Enter` or `F5`, or use
the **Run** button.

```sql
SELECT nickname, city, level, rating
FROM players
WHERE level > 40
ORDER BY rating DESC
LIMIT 8;
```

Results appear in a scrollable table with the row count and execution time.
`INSERT`, `UPDATE` and `DELETE` report how many rows changed. DDL statements
confirm success. Errors are one readable line, for example:

```text
SQL error: near "SELEC": syntax error
```

The console runs **one statement per run**. Remove extra statements or run them
one at a time. Output is capped at 500 rows by default; set
`SQL_INTRO_SANDBOX_ROW_LIMIT` to change it. A truncated result is labelled in
the status line.

Buttons: **Run**, **Clear**, **Open examples**.

### Trying changes

Every statement runs against the writable workspace, so it is safe to change
data:

```sql
INSERT INTO players (nickname, email, city, level, rating, registration_date)
VALUES ('NewPlayer', 'new@example.com', 'Москва', 1, 500, '2026-06-22');

UPDATE players SET level = level + 1 WHERE city = 'Москва';

DELETE FROM players WHERE nickname = 'NewPlayer';
```

You can also create your own tables:

```sql
CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT);
INSERT INTO notes (body) VALUES ('joined the SQL course');
SELECT * FROM notes;
```

## Examples

Six topics that follow the book chapters:

| Topic | Chapter |
|---|---|
| Basic SELECT, DISTINCT | 04 — Querying data |
| ORDER BY | 05 — Sorting data |
| WHERE, AND/OR, IN, IS NULL | 06 — Filtering data |
| Column and table aliases | 07 — Aliases |
| GROUP BY, HAVING | 08 — Grouping data |
| COUNT, SUM, AVG, MIN, MAX | 09 — Aggregate functions |

Select a topic to see how many examples it holds, then pick one query from the
list. The details panel shows the title, description, book chapter, learning
objective, SQL and expected result for the selected query.

The selected example has four actions:

- **Run example** — executes it against the writable workspace and shows the
  result table with row count and execution time. The SQL Console editor is not
  touched.
- **Load into SQL Console** — puts the exact SQL into the console editor and
  switches to the SQL Console. Nothing runs automatically; press `Ctrl+Enter` or
  `F5`.
- **Copy SQL** — copies the query to the clipboard.
- **Load all topic examples** — fills the console editor with every example of
  the topic as a commented script, in book order, without running anything.

The files are bundled assets synchronized from SQL Introduction Database, so the
app works without that repository.

## Schema

Live introspection of `players`: column name, type, primary key, nullability,
default, an English description and the real `CREATE TABLE` statement read from
`sqlite_master`. Use **Refresh** (`Ctrl+R`) after `ALTER TABLE` to see changes.

## Workspace and reset

The bundled database is never modified. On first launch it is copied to:

| OS | Workspace |
|---|---|
| macOS | `~/Library/Application Support/sql-introduction-sandbox/workspace.sqlite` |
| Linux | `~/.local/share/sql-introduction-sandbox/workspace.sqlite` |
| Windows | `%LOCALAPPDATA%\sql-introduction-sandbox\workspace.sqlite` |

Changes persist between launches. **Reset database** on the Overview screen (or
`Ctrl+Shift+R`) explains what will be lost, asks for confirmation and restores a
clean copy. `sql-introduction-sandbox --reset` does the same from a terminal.

If the workspace is damaged, the app reports it and points to Reset as the
recovery path instead of silently deleting data.

## Environment variables

| Variable | Purpose |
|---|---|
| `SQL_INTRO_SANDBOX_HOME` | Directory for the workspace and logs |
| `SQL_INTRO_SANDBOX_ROW_LIMIT` | Maximum rows shown per query (default 500) |
| `SQL_INTRO_SANDBOX_ASSETS` | Alternative assets directory (maintainers) |

## Getting help

Press `F1` or `?` for the shortcut reference. Logs live in the platform log
directory; see [troubleshooting.md](troubleshooting.md).
