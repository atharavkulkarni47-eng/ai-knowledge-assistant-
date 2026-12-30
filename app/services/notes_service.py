
from app.database.sqlite_db import (
    get_connection,
    save_note,
    list_saved_notes
)


def add_note(title, content):
    if not title.strip() or not content.strip():
        raise ValueError("Title and content cannot be empty.")

    return save_note(title.strip(), content.strip())


def list_notes():
    return list_saved_notes()


def get_note(note_id):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM notes WHERE id = ?",
            (note_id,)
        ).fetchone()
        return dict(row) if row else None


def search_notes(query):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM notes
            WHERE title LIKE ? OR content LIKE ?
            ORDER BY created_at DESC
            """,
            (f"%{query}%", f"%{query}%")
        ).fetchall()
        return [dict(row) for row in rows]


def edit_note(note_id, title, content):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE notes
            SET title = ?, content = ?
            WHERE id = ?
            """,
            (title.strip(), content.strip(), note_id)
        )
        connection.commit()
        return cursor.rowcount > 0


def remove_note(note_id):
    with get_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM notes WHERE id = ?",
            (note_id,)
        )
        connection.commit()
        return cursor.rowcount > 0
