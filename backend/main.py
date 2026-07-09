"""FastAPI application entry point for the Enterprise RAG system."""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from routers import chat, sync

# Ensure required directories exist
os.makedirs(settings.LOCAL_DOCS_DIR, exist_ok=True)
os.makedirs(settings.CHROMA_DB_PATH, exist_ok=True)

app = FastAPI(
    title="Enterprise RAG API",
    description="Retrieval-Augmented Generation system for enterprise documents",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router, prefix="/api", tags=["Chat"])
app.include_router(sync.router, prefix="/api", tags=["Sync"])


@app.get("/")
async def root():
    return {"message": "Enterprise RAG API", "status": "running"}


@app.get("/api/health")
async def health():
    return {"status": "healthy"}
