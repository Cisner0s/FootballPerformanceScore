# database/__init__.py

from .database_connections import get_db_cursor, insert_league_data, insert_team_data

__all__ = [
    "get_db_cursor",
    "insert_league_data",
    "insert_team_data",
]