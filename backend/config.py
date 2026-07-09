"""Application configuration - loads from .env file."""

import os
import sys
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

# Determine the project root dynamically
# If we are in backend/ (local dev), the root is one level up.
# If we are in the root itself (e.g. docker context root), we use current dir.
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.basename(CURRENT_DIR) == "backend":
    PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
else:
    PROJECT_ROOT = CURRENT_DIR

load_dotenv(os.path.join(PROJECT_ROOT, ".env"))

def get_abs_path(env_key: str, default: str) -> str:
    val = os.getenv(env_key, default)
    if os.path.isabs(val):
        return val
    if val.startswith("./"):
        val = val[2:]
    return os.path.join(PROJECT_ROOT, val)

class Settings(BaseSettings):
    """Central configuration for the Enterprise RAG system."""

    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    CHROMA_DB_PATH: str = get_abs_path("CHROMA_DB_PATH", "chroma_db")
    LOCAL_DOCS_DIR: str = get_abs_path("LOCAL_DOCS_DIR", "local_docs")

    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    EMBEDDING_MODEL: str = "text-embedding-ada-002"
    LLM_MODEL: str = "gemini-2.5-flash"
    MAX_RESULTS: int = 5

settings = Settings()
