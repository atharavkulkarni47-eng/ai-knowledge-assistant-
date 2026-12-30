
from pydantic import BaseModel, Field


class QuestionRequest(BaseModel):
    question: str = Field(min_length=1)


class QuestionResponse(BaseModel):
    answer: str
    sources: list[str] = []


class NoteCreate(BaseModel):
    title: str = Field(min_length=1)
    content: str = Field(min_length=1)


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str


class DocumentResponse(BaseModel):
    id: int
    filename: str
    stored_filename: str
