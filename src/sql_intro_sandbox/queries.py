"""SQL statements and the educational data dictionary.

Keeping the queries here makes the database layer easy to test and keeps the
UI free of embedded SQL.
"""

from __future__ import annotations

LIST_TABLES = """
SELECT name
FROM sqlite_master
WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
ORDER BY name
"""

COUNT_PLAYERS = "SELECT COUNT(*) FROM players"

COUNT_ALL_ROWS = "SELECT COUNT(*) FROM {table}"

TABLE_SQL = "SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?"

BROWSE_PLAYERS = """
SELECT id, nickname, email, city, country, level, rating,
       rank_title, guild, wins, losses, win_rate, last_login, registration_date
FROM players
ORDER BY id
"""

SEARCH_PLAYERS = """
SELECT id, nickname, email, city, country, level, rating,
       rank_title, guild, wins, losses, win_rate, last_login, registration_date
FROM players
WHERE nickname LIKE ?
   OR email LIKE ?
   OR city LIKE ?
   OR country LIKE ?
   OR rank_title LIKE ?
   OR guild LIKE ?
ORDER BY id
"""

STARTING_QUERY = """-- Write SQL here, then press Ctrl+Enter (or F5) to run it.
SELECT nickname, city, level, rating
FROM players
WHERE level > 40
ORDER BY rating DESC;"""


#: English descriptions used by the Schema screen and the docs.
COLUMN_DESCRIPTIONS: dict[str, str] = {
    "id": "Unique player identifier (primary key).",
    "nickname": "In-game nickname.",
    "email": "Player's email address.",
    "city": "Russian city the player lives in.",
    "country": "Country; defaults to Россия (Russia).",
    "level": "Character level.",
    "rating": "Competitive rating.",
    "rank_title": "Rank: Bronze, Silver, Gold, Platinum, Diamond or Master.",
    "guild": "Guild or clan; NULL when the player has no guild.",
    "wins": "Number of wins.",
    "losses": "Number of losses.",
    "win_rate": "Win percentage (DECIMAL 5,2).",
    "last_login": "Date of the last login (YYYY-MM-DD).",
    "registration_date": "Account registration date (YYYY-MM-DD).",
}


def quote_identifier(name: str) -> str:
    """Quote a SQLite identifier, rejecting embedded quotes."""
    if '"' in name or "\x00" in name:
        raise ValueError(f"Invalid identifier: {name!r}")
    return f'"{name}"'
