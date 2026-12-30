
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.schemas import (
    QuestionRequest,
    NoteCreate
)

from app.services.ai_service import (
    ask_question,
    index_documents
)

from app.services.notes_service import (
    add_note,
    list_notes,
    search_notes,
    edit_note,
    remove_note
)

from app.database.sqlite_db import (
    initialize_database,
    add_document,
    list_documents,
    get_document_by_id,
    delete_document
)

router = APIRouter()

DOCUMENTS_PATH = Path("data/documents")
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}


@router.get("/health")
def health():
    return {"status": "healthy"}


@router.post("/ask")
def ask(request: QuestionRequest):
    try:
        return ask_question(request.question)
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/notes")
def create_note(request: NoteCreate):
    note_id = add_note(request.title, request.content)
    return {"id": note_id, "message": "Note created"}


@router.get("/notes")
def get_notes():
    return list_notes()


@router.get("/notes/search")
def find_notes(query: str):
    return search_notes(query)


@router.put("/notes/{note_id}")
def update_note(note_id: int, request: NoteCreate):
    updated = edit_note(note_id, request.title, request.content)

    if not updated:
        raise HTTPException(status_code=404, detail="Note not found")

    return {"message": "Note updated"}


@router.delete("/notes/{note_id}")
def delete_note(note_id: int):
    if not remove_note(note_id):
        raise HTTPException(status_code=404, detail="Note not found")

    return {"message": "Note deleted"}


@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and DOCX files are supported."
        )

    DOCUMENTS_PATH.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}{extension}"
    file_path = DOCUMENTS_PATH / stored_filename

    content = await file.read()
    file_path.write_bytes(content)

    initialize_database()
    document_id = add_document(file.filename, stored_filename)

    return {
        "id": document_id,
        "filename": file.filename,
        "message": "Document uploaded"
    }


@router.get("/documents")
def get_documents():
    initialize_database()
    return list_documents()


@router.delete("/documents/{document_id}")
def remove_document(document_id: int):
    document = get_document_by_id(document_id)

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = DOCUMENTS_PATH / document["stored_filename"]

    if file_path.exists():
        file_path.unlink()

    delete_document(document_id)

    return {"message": "Document deleted"}


@router.post("/documents/index")
def create_index():
    try:
        chunk_count = index_documents()
        return {
            "message": "Knowledge base built successfully",
            "chunks": chunk_count
        }
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
