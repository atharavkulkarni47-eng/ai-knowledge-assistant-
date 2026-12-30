
from pathlib import Path

from langchain_community.document_loaders import (
    Docx2txtLoader,
    PyPDFLoader,
    TextLoader,
)
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import (
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    EMBEDDING_MODEL,
    FAISS_INDEX_PATH,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    RETRIEVER_TOP_K,
)


DOCUMENTS_PATH = Path("data/documents")
SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".txt", ".docx"}


def faiss_index_exists():
    """Return whether a complete local FAISS index is available."""
    index_path = Path(FAISS_INDEX_PATH)
    return (
        (index_path / "index.faiss").is_file()
        and (index_path / "index.pkl").is_file()
    )


def _load_document(file_path):
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        return PyPDFLoader(str(file_path)).load()
    if suffix == ".docx":
        return Docx2txtLoader(str(file_path)).load()
    if suffix == ".txt":
        return TextLoader(str(file_path), encoding="utf-8").load()

    raise ValueError(f"Unsupported document type: {suffix}")


def split_documents(documents):
    """Split documents into retriever-friendly chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    return splitter.split_documents(documents)


def _create_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def build_knowledge_base():
    """Build and persist a FAISS index from uploaded documents."""
    document_paths = sorted(
        path
        for path in DOCUMENTS_PATH.iterdir()
        if path.is_file()
        and path.suffix.lower() in SUPPORTED_DOCUMENT_EXTENSIONS
    ) if DOCUMENTS_PATH.exists() else []

    if not document_paths:
        raise ValueError("No supported documents found to index.")

    documents = []
    for document_path in document_paths:
        loaded_documents = _load_document(document_path)
        for document in loaded_documents:
            document.metadata.setdefault("source", document_path.name)
        documents.extend(loaded_documents)

    chunks = split_documents(documents)
    if not chunks:
        raise ValueError("The uploaded documents did not contain readable text.")

    vector_store = FAISS.from_documents(chunks, _create_embeddings())
    index_path = Path(FAISS_INDEX_PATH)
    index_path.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(index_path))
    return len(chunks)


def load_knowledge_base():
    """Load the persisted FAISS index."""
    if not faiss_index_exists():
        raise ValueError("Knowledge base has not been built.")

    return FAISS.load_local(
        FAISS_INDEX_PATH,
        _create_embeddings(),
        allow_dangerous_deserialization=True
    )


def answer_question(question, chat_history=None):
    """
    Answer questions using retrieved document context
    and previous conversation history.
    """

    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    vector_store = load_knowledge_base()

    chat_history = chat_history or []

    # Use recent conversation to understand follow-up questions.
    recent_history = chat_history[-6:]

    history_text = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in recent_history
    )

    # Create a contextual search query.
    retrieval_query = f"""
Previous conversation:
{history_text}

Current question:
{question}
"""

    # Retrieve relevant document chunks.
    retriever = vector_store.as_retriever(
        search_kwargs={"k": RETRIEVER_TOP_K}
    )

    relevant_docs = retriever.invoke(retrieval_query)

    if not relevant_docs:
        return {
            "answer": (
                "I could not find relevant information "
                "in your uploaded documents."
            ),
            "sources": []
        }

    # Prepare document context.
    context = "\n\n".join(
        f"Source: {doc.metadata.get('source', 'Unknown')}\n"
        f"Content: {doc.page_content}"
        for doc in relevant_docs
    )

    # Initialize Gemini.
    llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GEMINI_API_KEY,
        temperature=0.2
    )

    # Create prompt with conversation history.
    prompt = f"""
You are a helpful AI knowledge assistant.

Your job is to answer questions about the user's uploaded documents.

Instructions:

1. Answer using the supplied document context.
2. Use previous conversation to understand follow-up questions.
3. Do not treat previous assistant answers as verified facts.
4. Do not invent information.
5. If the documents do not contain the answer,
   clearly tell the user.
6. Give clear, natural and conversational answers.
7. Explain concepts in simple language when appropriate.

Previous conversation:
{history_text}

Document context:
{context}

Latest user question:
{question}

Answer:
"""

    # Generate answer.
    response = llm.invoke(prompt)

    # Extract readable answer.
    content = response.content

    if isinstance(content, str):
        answer = content

    elif isinstance(content, list):
        answer = "\n".join(
            block.get("text", "")
            if isinstance(block, dict)
            else str(block)
            for block in content
        )

    else:
        answer = str(content)

    # Collect source filenames.
    sources = list(dict.fromkeys(
        doc.metadata.get("source", "Unknown")
        for doc in relevant_docs
    ))

    return {
        "answer": answer,
        "sources": sources
    }
