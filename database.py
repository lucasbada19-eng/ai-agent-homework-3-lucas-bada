import sqlite3
from typing import List, Tuple

DB_PATH = "data.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_note(content: str) -> int:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO notes (content) VALUES (?)", (content,))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def list_notes() -> List[Tuple[int, str, str]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, content, created_at FROM notes ORDER BY created_at DESC")
        return cur.fetchall()
    finally:
        conn.close()


def search_notes(keyword: str) -> List[Tuple[int, str, str]]:
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, content, created_at FROM notes WHERE content LIKE ? ORDER BY created_at DESC",
            (f"%{keyword}%",),
        )
        return cur.fetchall()
    finally:
        conn.close()
