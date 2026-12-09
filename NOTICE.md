# License scope and attribution

This repository contains application code, a synchronized data bundle and
documentation. They are not all licensed the same way.

## MIT License

The [MIT License](LICENSE) covers:

- the Python application in `src/sql_intro_sandbox/` (excluding `assets/`),
- the scripts in `scripts/`,
- the tests in `tests/`.

## Bundled data

The files under `src/sql_intro_sandbox/assets/` are synchronized from
[SQL Introduction Database](https://github.com/Awilum/sql-introduction-database)
and are MIT licensed:

- `database/sql-introduction.sqlite` — the educational Players database,
- `examples/*.sql` — the educational SQL examples,
- `database-manifest.json` — generated provenance metadata.

They are copies, not an independently maintained dataset. Changes belong in the
Database repository and arrive here through `scripts/sync_database_assets.py`.

## Documentation and screenshots

The prose in `docs/` and the README files describes material from the
**SQL Introduction** book and is © Sergey Romanenko, distributed under
**CC BY-NC 4.0**, the same license as the book. The screenshots in
`docs/images/` show this application and are covered by the same terms.

## The book

The SQL Introduction book is a separate project:
https://github.com/Awilum/sql-introduction

Its text and publication files are not part of this repository.

## Third-party software

Runtime dependencies are Textual (MIT) with its optional syntax extra, and
platformdirs (MIT). SQLite is in the public domain; Python's standard `sqlite3`
module is used for all database access. Tests use pytest (MIT).

## Attribution

Author: **Sergey Romanenko**

- Website: https://sergeyromanenko.com/
- GitHub: https://github.com/Awilum
- Telegram: https://awilum.t.me
