
from fastapi import FastAPI
from app.api.routes import router
from app.database.sqlite_db import initialize_database

app = FastAPI(
    title="AI Knowledge Assistant",
    description="Personal AI knowledge assistant using RAG, Gemini and MCP",
    version="1.0.0"
)

initialize_database()

app.include_router(router, prefix="/api")


@app.get("/")
def home():
    return {
        "message": "AI Knowledge Assistant API is running",
        "docs": "/docs"
    }
