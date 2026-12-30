
from app.services.notes_service import (
    add_note,
    list_notes,
    search_notes
)

from app.services.ai_service import ask_question


def create_note_tool(title: str, content: str):
    note_id = add_note(title, content)

    return {
        "success": True,
        "note_id": note_id
    }


def list_notes_tool():
    return list_notes()


def search_notes_tool(query: str):
    return search_notes(query)


def ask_knowledge_tool(question: str):
    return ask_question(question)
