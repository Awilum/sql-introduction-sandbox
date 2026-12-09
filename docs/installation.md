# Installation

SQL Introduction Sandbox is a Python package with its database and examples
bundled inside. Installation needs no MySQL server and no network access after
the dependencies are fetched.

## Requirements

| Requirement | Details |
|---|---|
| Python | 3.9 or newer (3.11+ recommended) |
| Terminal | 256 colours: Terminal.app, iTerm2, Windows Terminal, GNOME Terminal, kitty, Alacritty |
| Disk | About 20 MB, including the virtual environment's dependencies |
| Network | Only while installing dependencies |

Dependencies: `textual[syntax]` (Textual plus tree-sitter SQL highlighting) and
`platformdirs`. SQL execution uses Python's standard `sqlite3` module.

## macOS and Linux

```bash
git clone https://github.com/Awilum/sql-introduction-sandbox.git
cd sql-introduction-sandbox

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -e .
sql-introduction-sandbox
```

## Windows (PowerShell)

```powershell
git clone https://github.com/Awilum/sql-introduction-sandbox.git
cd sql-introduction-sandbox

py -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install -e .
sql-introduction-sandbox
```

If PowerShell refuses to run the activation script, allow it for the current
session only:

```powershell
Set-ExecutionPolicy -Scope Process RemoteSigned
```

## Run without the console script

```bash
python -m sql_intro_sandbox
```

Both forms accept the same options:

```bash
sql-introduction-sandbox --help
sql-introduction-sandbox --version
sql-introduction-sandbox --reset        # asks for confirmation
sql-introduction-sandbox --reset --yes
```

`--version` prints the application, Python and SQLite versions, which is useful
in bug reports.

## Install from a wheel or source distribution

```bash
python -m build                # creates dist/*.whl and dist/*.tar.gz
python -m pip install dist/*.whl
```

Both artifacts include the database and examples, so an installed copy runs on
its own. Installing does not require the SQL Introduction Database repository.

## Where files go

| What | Location |
|---|---|
| Application code and bundled assets | Inside the installed package |
| Writable workspace | The platform data directory (`platformdirs`) |
| Diagnostic log | The platform log directory |

Set `SQL_INTRO_SANDBOX_HOME` to put the workspace and logs in one place:

```bash
SQL_INTRO_SANDBOX_HOME=/media/usb/sandbox sql-introduction-sandbox
```

The per-OS defaults are listed in [usage.md](usage.md#workspace-and-reset).

## Upgrading

```bash
git pull
python -m pip install -e .
```

Bundled assets change only when the package is rebuilt. Your workspace is kept;
use Reset if you want the dataset from the new bundle.
