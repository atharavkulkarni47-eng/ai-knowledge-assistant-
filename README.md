
# AI Knowledge Assistant

A personal AI-powered knowledge assistant using Retrieval-Augmented Generation.

## Features

- Upload PDF, TXT and DOCX documents
- Build a FAISS vector index
- Semantic search using Hugging Face embeddings
- Ask questions using Gemini 2.5 Flash
- Display source filenames
- Create and search personal notes
- FastAPI backend
- Streamlit frontend
- MCP tool integration

## Technologies

- Python
- Streamlit
- FastAPI
- LangChain
- Google Gemini
- Hugging Face Sentence Transformers
- FAISS
- SQLite
- Model Context Protocol

## Run the application

Activate the virtual environment and install dependencies:

    python -m pip install -r requirements.txt

Start the frontend:

    python -m streamlit run app.py

Start the backend in a second terminal:

    python -m uvicorn app.main:app --reload

API documentation:

    http://127.0.0.1:8000/docs
