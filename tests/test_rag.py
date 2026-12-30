
from app.services.rag_pipeline import (
    faiss_index_exists,
    split_documents
)
from langchain_core.documents import Document


def test_faiss_check():
    assert isinstance(faiss_index_exists(), bool)


def test_document_splitting():
    documents = [
        Document(page_content="This is a sample document. " * 100)
    ]

    chunks = split_documents(documents)

    assert len(chunks) > 0
