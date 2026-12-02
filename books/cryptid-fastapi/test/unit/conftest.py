from contextlib import closing
from sqlite3 import connect

import pytest

from src.data import db_connect


@pytest.fixture
def creature_db(monkeypatch):
    with closing(connect(":memory:")) as conn:
        conn.execute("""
            CREATE TABLE creature (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                country TEXT NOT NULL,
                area TEXT NOT NULL,
                description TEXT NOT NULL,
                aka TEXT NOT NULL
            )
        """)
        monkeypatch.setattr(db_connect, "get_connection", lambda: conn)
        yield conn
