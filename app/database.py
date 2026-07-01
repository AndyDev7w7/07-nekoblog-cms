import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


DB_PATH = Path(os.getenv("NEKOBLOG_DB", Path(__file__).resolve().parents[1] / "data" / "nekoblog.db"))


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def init_db():
    with get_connection() as connection:
        connection.execute(
            '''
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                excerpt TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            '''
        )


def row_to_post(row):
    return dict(row) if row else None


def seed_posts():
    with get_connection() as connection:
        count = connection.execute("SELECT COUNT(*) FROM posts").fetchone()[0]
        if count:
            return
        seed_time = now_iso()
        connection.executemany(
            "INSERT INTO posts (title, excerpt, content, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    "Why tiny CMS demos still matter",
                    "A compact CRUD can show architecture, validation and taste.",
                    "This seed post explains why a small CMS is useful in a portfolio: it exposes routing, persistence, validation and product thinking.",
                    "portfolio,fastapi,sqlite",
                    seed_time,
                    seed_time,
                ),
                (
                    "Design notes from NekoBlog",
                    "Dark editorial UI, calm actions and clear feedback.",
                    "NekoBlog keeps the interface simple so the API and CRUD behavior are easy to evaluate.",
                    "design,docs",
                    seed_time,
                    seed_time,
                ),
            ],
        )


def list_posts():
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM posts ORDER BY created_at DESC").fetchall()
        return [row_to_post(row) for row in rows]


def get_post(post_id: int):
    with get_connection() as connection:
        return row_to_post(connection.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone())


def create_post(payload):
    timestamp = now_iso()
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO posts (title, excerpt, content, tags, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (payload.title, payload.excerpt, payload.content, payload.tags, timestamp, timestamp),
        )
        post_id = cursor.lastrowid
    return get_post(post_id)


def update_post(post_id: int, payload):
    timestamp = now_iso()
    with get_connection() as connection:
        connection.execute(
            "UPDATE posts SET title = ?, excerpt = ?, content = ?, tags = ?, updated_at = ? WHERE id = ?",
            (payload.title, payload.excerpt, payload.content, payload.tags, timestamp, post_id),
        )
    return get_post(post_id)


def delete_post(post_id: int):
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM posts WHERE id = ?", (post_id,))
        return cursor.rowcount > 0
