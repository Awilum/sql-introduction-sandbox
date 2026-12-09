# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0] — 2026-12-09

First public release of SQL Introduction Sandbox.

### Added

- Standalone Python package, `sql-introduction-sandbox`, with the
  `sql-introduction-sandbox` console script and support for
  `python -m sql_intro_sandbox`.
- Textual terminal application with five main sections: Overview, Browse,
  SQL Console, Examples and Schema.
- SQL editor with syntax highlighting, line numbers and asynchronous query
  execution.
- Query results displayed in tables with execution timings, row limits and
  user-friendly error messages.
- Searchable player browser with a profile panel and explicit `NULL` value
  display.
- Database schema browser with column descriptions and actual `CREATE TABLE`
  definitions.
- Interactive Examples browser with six topics, example counts, individually
  selectable queries and a details panel.
- Per-example actions: **Run example**, **Load into SQL Console** and
  **Copy SQL**, as well as the option to load all examples from a topic.
- Centralized navigation through `App.navigate_to`, shared by screen actions.
- Writable per-user workspace database with a reset workflow and confirmation
  dialog.
- Bundled database assets synchronized from SQL Introduction Database 1.0.0,
  including `scripts/sync_database_assets.py` and a checksum manifest.
- Documentation and terminal screenshots.

### Compatibility

- Supports Python 3.9 and newer.
- Runs on macOS, Linux and Windows.
- Multi-statement SQL errors are normalized across Python versions.

### Testing

- Automated tests cover the database layer, examples, asset provenance and
  the actual Textual user interface.

### Notes

- This project was extracted from the SQL Introduction Database repository,
  where the application previously shipped alongside the dataset.
- Database ownership now lives entirely in the SQL Introduction Database
  repository. SQL Introduction Sandbox consumes a synchronized snapshot,
  keeping application functionality separate from database maintenance.
