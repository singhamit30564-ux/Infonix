"""
Infonix database layer — SQLite persistence (stdlib only).
Replaces the previous in-memory store with durable storage so user accounts,
uploads, likes, saves, subscriptions and comments survive restarts.
"""
import json
import os
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone

DB_PATH = os.environ.get("INFONIX_DB", os.path.join(os.path.dirname(__file__), "infonix.db"))


def now_iso():
    return datetime.now(timezone.utc).isoformat()
_local = threading.local()

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT UNIQUE,
    name TEXT,
    password_hash TEXT,
    avatar TEXT,
    is_creator INTEGER DEFAULT 0,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    user_id TEXT,
    created_at TEXT,
    expires_at TEXT
);
CREATE TABLE IF NOT EXISTS channels (
    id TEXT PRIMARY KEY,
    name TEXT,
    owner_id TEXT,
    subscribers INTEGER DEFAULT 0,
    avatar TEXT,
    bio TEXT,
    handle TEXT,
    category TEXT,
    curated INTEGER DEFAULT 0,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS videos (
    id TEXT PRIMARY KEY,
    title TEXT,
    channel TEXT,
    description TEXT,
    tags TEXT,
    duration TEXT,
    thumb TEXT,
    views INTEGER DEFAULT 0,
    likes INTEGER DEFAULT 0,
    paper_id TEXT,
    type TEXT DEFAULT 'video',
    video_url TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS sparks (
    id TEXT PRIMARY KEY,
    title TEXT,
    creator TEXT,
    thumb TEXT,
    duration TEXT,
    video_id TEXT,
    tags TEXT,
    likes INTEGER DEFAULT 0,
    video_url TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS comments (
    id TEXT PRIMARY KEY,
    item_id TEXT,
    user_id TEXT,
    name TEXT,
    text TEXT,
    created_at TEXT
);
CREATE TABLE IF NOT EXISTS likes (
    user_id TEXT, kind TEXT, item_id TEXT,
    PRIMARY KEY (user_id, kind, item_id)
);
CREATE TABLE IF NOT EXISTS saves (
    user_id TEXT, kind TEXT, item_id TEXT,
    PRIMARY KEY (user_id, kind, item_id)
);
CREATE TABLE IF NOT EXISTS subscriptions (
    user_id TEXT, channel_id TEXT,
    PRIMARY KEY (user_id, channel_id)
);
"""


def _connect():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    return conn


def get_conn():
    """Thread-local connection for FastAPI's threadpool."""
    if not hasattr(_local, "conn"):
        _local.conn = _connect()
    return _local.conn


@contextmanager
def db():
    conn = get_conn()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise


def init_db():
    with db() as conn:
        conn.executescript(SCHEMA)
        # Lightweight migration: add video_url to sparks for pre-existing DBs.
        try:
            conn.execute("ALTER TABLE sparks ADD COLUMN video_url TEXT")
        except sqlite3.OperationalError:
            pass  # column already exists


def row_to_dict(row):
    return dict(row) if row is not None else None


def rows_to_dicts(rows):
    return [dict(r) for r in rows]


def json_load(val, default=None):
    if val is None or val == "":
        return default
    try:
        return json.loads(val)
    except (ValueError, TypeError):
        return default
