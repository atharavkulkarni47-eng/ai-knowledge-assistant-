
from app.services.rag_pipeline import (
    answer_question,
    build_knowledge_base,
    faiss_index_exists
)


def ask_question(question, chat_history=None):
    """
    Send a question and previous conversation
    to the RAG pipeline.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    return answer_question(
        question,
        chat_history=chat_history
    )


def index_documents():
    """
    Build the FAISS knowledge base from uploaded documents.
    """

    return build_knowledge_base()


def knowledge_base_ready():
    """
    Check whether a FAISS index is available.
    """

    return faiss_index_exists()

