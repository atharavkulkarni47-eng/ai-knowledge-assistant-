
import sqlite3
from pathlib import Path

from app.config import DATABASE_PATH


def get_connection():
    db_path = Path(DATABASE_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()


def add_document(filename, stored_filename):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO documents (filename, stored_filename) VALUES (?, ?)",
            (filename, stored_filename)
        )
        connection.commit()
        return cursor.lastrowid


def list_documents():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM documents ORDER BY uploaded_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def get_document_by_id(document_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM documents WHERE id = ?",
            (document_id,)
        ).fetchone()
        return dict(row) if row else None


def delete_document(document_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,)
        )
        connection.commit()


def save_note(title, content):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)",
            (title, content)
        )
        connection.commit()
        return cursor.lastrowid


def list_saved_notes():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT * FROM notes ORDER BY created_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]
