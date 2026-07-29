"""SQLite connection and small query helpers."""
import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "database" / "4cast.db"
SCHEMA = DB_FILE.parent / "schema.sql"


def connect():
    """Open a connection whose rows behave like dictionaries."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init():
    """Create the tables if they don't exist yet."""
    with connect() as conn:
        conn.executescript(SCHEMA.read_text())


def query(sql, args=(), one=False):
    """Run a SELECT and return all rows, or just the first one."""
    with connect() as conn:
        rows = conn.execute(sql, args).fetchall()
    return (rows[0] if rows else None) if one else rows


def execute(sql, args=()):
    """Run an INSERT/DELETE/UPDATE and return the new row id."""
    with connect() as conn:
        return conn.execute(sql, args).lastrowid
