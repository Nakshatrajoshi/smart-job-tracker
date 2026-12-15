import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = "jobs.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # access columns by name: row["company"]
    conn.execute("PRAGMA foreign_keys = ON")  # off by default, per connection
    return conn


def init_db(db_path=DB_PATH):
    """Create tables if they do not exist (schema uses IF NOT EXISTS)."""
    schema = SCHEMA_PATH.read_text()
    with closing(get_connection(db_path)) as conn:
        conn.executescript(schema)
