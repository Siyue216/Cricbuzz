"""Centralized SQLite connection manager with absolute path resolution."""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'cricbuzz.db')

def get_db_connection():
    """Returns a connection to the local SQLite database using absolute path."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    # Enable foreign key enforcement
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
