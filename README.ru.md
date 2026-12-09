# SQL Introduction Sandbox

**Бесплатная офлайн-песочница SQL для терминала на Python, Textual и SQLite.**

Настоящая учебная база из 50 игроков, редактор SQL с подсветкой синтаксиса,
таблица результатов, просмотр схемы и примеры из книги
[«SQL Введение»](https://github.com/Awilum/sql-introduction). Устанавливается
одной командой, не требует сервера MySQL, браузера и интернета, а ваши
эксперименты хранятся в отдельной рабочей копии.

```text
Overview | Browse | SQL Console | Examples | Schema
```

## Зачем устанавливать

- **Реальная база, а не игрушечный пример.** Таблица `players`: 50 записей,
  14 столбцов, NULL, даты, звания и процент побед — те же данные, что в книге
  и бесплатном курсе.
- **Полностью офлайн.** База и примеры входят в пакет. Нет сервера, загрузки
  при запуске и телеметрии.
- **Безопасные эксперименты.** Любой запрос выполняется в рабочей копии;
  сброс возвращает чистую базу, а встроенный файл никогда не изменяется.
- **Управление с клавиатуры.** Пять экранов, понятные сочетания клавиш,
  палитра команд, время выполнения и ограничение вывода.
- **Мало зависимостей.** Python 3.9+, `textual[syntax]` и `platformdirs`;
  SQL выполняется стандартным модулем `sqlite3`.

## Возможности

- **SQL Console** — редактор с подсветкой и номерами строк, запуск по
  `Ctrl+Enter` или `F5`, время выполнения, число затронутых строк и понятные
  ошибки без трассировок.
- **Browse** — все 50 игроков в таблице с поиском; выбранная строка
  раскрывается в карточку, `NULL` показан явно.
- **Examples** — интерактивный браузер шести тем книги: выбор темы, отдельный
  запрос, запуск, загрузка в SQL Console, копирование или загрузка всей темы.
- **Schema** — типы, первичный ключ, NULL, значения по умолчанию, описания и
  настоящий `CREATE TABLE` из SQLite.
- **Overview** — актуальные счётчики, версии SQLite и набора данных, путь
  рабочей копии и навигация.
- **Рабочая копия и сброс** — личная копия базы, сохраняется между запусками,
  сброс только после подтверждения.
- **DML и DDL** — `INSERT`, `UPDATE`, `DELETE`, `CREATE`, `ALTER`, `DROP` и
  `PRAGMA`.
- **Ограничение вывода** — 500 строк по умолчанию с пометкой об усечении.

## Быстрый старт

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

Запуск без console script:

```bash
python -m sql_intro_sandbox
```

Параметры:

```bash
sql-introduction-sandbox --help
sql-introduction-sandbox --version
sql-introduction-sandbox --reset        # спрашивает подтверждение
```

**Требования:** Python 3.9+ (рекомендуется 3.11+), терминал с 256 цветами,
около 20 МБ диска. Поддерживаются macOS, Linux и Windows. Сервер MySQL,
браузер и интернет после установки не нужны.

## Первый запуск

Экран **Overview** подтверждает, что база загружена, и показывает версию
набора данных. Первый запрос:

```sql
SELECT nickname, city, level, rating
FROM players
WHERE level > 40
ORDER BY rating DESC
LIMIT 8;
```

Нажмите `Ctrl+Enter` — консоль покажет строки, время выполнения и количество.

## Пять экранов

| Экран | Назначение |
|---|---|
| **Overview** | Версия набора, статистика, путь рабочей копии, подсказки |
| **Browse** | Таблица всех игроков с поиском и карточкой |
| **SQL Console** | Редактор, запуск, статус и результаты |
| **Examples** | Интерактивный браузер: темы, отдельные запросы, запуск / загрузка / копирование |
| **Schema** | Метаданные столбцов и `CREATE TABLE` |

## Горячие клавиши

| Клавиши | Действие |
|---|---|
| `Ctrl+Enter` / `F5` | Выполнить запрос |
| `Ctrl+E` | Открыть браузер примеров |
| `Ctrl+L` | Очистить редактор |
| `Ctrl+R` | Обновить текущий экран |
| `Ctrl+Shift+R` | Сбросить рабочую копию |
| `F1` / `?` | Справка |
| `Tab` / `Shift+Tab` | Перемещение фокуса |
| `Ctrl+P` | Палитра команд |
| `Ctrl+Q` | Выход |

## Рабочая копия и сброс

Встроенная база неизменяема. При первом запуске она копируется в:

| ОС | Рабочая копия |
|---|---|
| macOS | `~/Library/Application Support/sql-introduction-sandbox/workspace.sqlite` |
| Linux | `~/.local/share/sql-introduction-sandbox/workspace.sqlite` |
| Windows | `%LOCALAPPDATA%\sql-introduction-sandbox\workspace.sqlite` |

Изменения сохраняются между запусками. **Reset database** (кнопка на Overview
или `Ctrl+Shift+R`) спрашивает подтверждение и восстанавливает чистую копию.
То же из командной строки: `sql-introduction-sandbox --reset`.

Переменная `SQL_INTRO_SANDBOX_HOME` переносит рабочую копию и логи в другое
место.

## Совместимость с базой данных

Песочница содержит **SQL Introduction Database 1.0.0**: таблицу `players` с
50 записями и шесть учебных примеров. Источник истины —
[SQL Introduction Database](https://github.com/Awilum/sql-introduction-database).

Сведения о встроенных данных записаны в
`src/sql_intro_sandbox/assets/database-manifest.json`: версия набора, репозиторий
и ревизия источника, SHA-256 файла SQLite, количество записей и столбцов,
список примеров с контрольными суммами.

Обновление ассетов для сопровождающих:

```bash
python scripts/sync_database_assets.py
python scripts/sync_database_assets.py --database-repo /path/to/sql-introduction-database
python scripts/sync_database_assets.py --check
```

Скрипт проверяет исходную базу (одна таблица `players`, 50 строк, 14
столбцов, integrity check), детерминированно копирует примеры и завершается
ошибкой до записи, если что-то не так. Ассеты входят и в wheel, и в sdist.

## Разработка

```bash
python -m pip install -e ".[dev]"
python -m pytest              # 61 тест: база, примеры, ассеты, TUI
python scripts/sync_database_assets.py --check
```

Тесты запускают настоящее приложение через Textual pilot, выполняют реальные
запросы во временной рабочей копии и проверяют навигацию, результаты, ошибки,
DML, DDL, примеры, сброс, сохранение данных, изменение размера, горячие
клавиши и контрольные суммы ассетов.

## Документация

- [Установка](docs/installation.md)
- [Использование](docs/usage.md)
- [Горячие клавиши](docs/keyboard-shortcuts.md)
- [Архитектура](docs/architecture.md)
- [Ассеты базы данных](docs/database-assets.md)
- [Решение проблем](docs/troubleshooting.md)
- [English README](README.md)

## Учебная экосистема

| Проект | Что даёт |
|---|---|
| [SQL Introduction](https://github.com/Awilum/sql-introduction) — [читать онлайн](https://sql.sergeyromanenko.com/books/sql-introduction/) | Бесплатная книга по SQL и реляционным базам с нуля |
| [SQL Introduction Database](https://github.com/Awilum/sql-introduction-database) | Набор данных «Игроки», скрипты MySQL и SQLite, примеры — источник данных приложения |
| **SQL Introduction Sandbox** (этот репозиторий) | Офлайн-песочница SQL для терминала |
| [Сайт SQL](https://sql.sergeyromanenko.com/) | Песочница в браузере, бесплатные игры, инструменты и курс |

Нужен браузер? Откройте [онлайн-песочницу](https://sql.sergeyromanenko.com/sandbox/).
Книга и [бесплатный курс](https://sql.sergeyromanenko.com/courses/sql-introduction/)
используют MySQL, а песочницы — SQLite: учебные запросы работают одинаково,
функции дат и строк могут отличаться.

## Лицензия и авторство

**Код приложения:** MIT — см. [LICENSE](LICENSE).
**Встроенная база и примеры SQL:** MIT, синхронизированы из SQL Introduction
Database.
**Документация и скриншоты:** © Сергей Романенко, CC BY-NC 4.0.
Точные границы — в [NOTICE.md](NOTICE.md).

Автор: **Сергей Романенко** — [сайт](https://sergeyromanenko.com/) ·
[GitHub](https://github.com/Awilum) · [Telegram](https://awilum.t.me)
