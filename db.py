"""
db.py - tiny helper layer around sqlite3.
Always pass user input as '?' parameters (never build SQL with f-strings) to prevent SQL injection.
"""
import sqlite3
from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row            # rows behave like dictionaries
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


def query(sql, args=(), one=False):
    cur = get_db().execute(sql, args)
    rows = cur.fetchall()
    cur.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, args=()):
    conn = get_db()
    cur = conn.execute(sql, args)
    conn.commit()
    return cur.lastrowid


def init_db():
    """(Re)creates all tables from schema.sql - this DELETES existing data."""
    with current_app.open_resource("schema.sql") as f:
        get_db().executescript(f.read().decode("utf-8"))


def ensure_db():
    """Create tables automatically on first run."""
    try:
        get_db().execute("SELECT 1 FROM users LIMIT 1")
    except sqlite3.OperationalError:
        init_db()
