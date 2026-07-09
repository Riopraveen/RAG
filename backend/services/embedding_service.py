"""ChromaDB-backed embedding storage and retrieval using Gemini Embeddings."""

import uuid
import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings
import google.generativeai as genai
from config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

class GeminiEmbeddingFunction(EmbeddingFunction):
    """Custom ChromaDB Embedding Function using Google Gemini."""
    
    def __init__(self):
        self._cache = {}

    def __call__(self, input: Documents) -> Embeddings:
        # Check cache for exact match of the input list
        cache_key = tuple(input)
        if cache_key in self._cache:
            return self._cache[cache_key]

        result = genai.embed_content(
            model="models/gemini-embedding-001",
            content=input
        )
        
        embeddings = result.get('embedding', [])
        # If a single document was passed, it might return a flat list. Wrap it.
        if isinstance(embeddings, list) and len(embeddings) > 0 and not isinstance(embeddings[0], list):
            embeddings = [embeddings]
        
        # Cache the result to save API quota
        self._cache[cache_key] = embeddings
        return embeddings

# Persistent ChromaDB client
_client = chromadb.PersistentClient(path=settings.CHROMA_DB_PATH)

# Use a new collection name to avoid dimension mismatches with the old failed default model
collection = _client.get_or_create_collection(
    name="documents_gemini",
    embedding_function=GeminiEmbeddingFunction(),
    metadata={"hnsw:space": "cosine"},
)


def store_embeddings(chunks: list, metadata: dict) -> list:
    """Embed and store text chunks with metadata. Returns chunk IDs.

    Each chunk can be a plain string or a dict with ``content``, ``section``,
    and ``page_no`` keys.
    """
    ids = []
    documents = []
    metadatas_list = []

    for chunk in chunks:
        if isinstance(chunk, dict):
            content = chunk["content"]
            section = chunk.get("section", "General")
            page = chunk.get("page_no", 1)
        else:
            content = chunk
            section = "General"
            page = 1

        chunk_id = str(uuid.uuid4())
        chunk_meta = {**metadata, "section": section, "page_no": page, "chunk_id": chunk_id}
        ids.append(chunk_id)
        documents.append(content)
        metadatas_list.append(chunk_meta)

    collection.add(documents=documents, ids=ids, metadatas=metadatas_list)
    return ids


def search_embeddings(query: str, n_results: int = 15) -> dict:
    """Semantic search — returns nearest-neighbour chunks."""
    return collection.query(query_texts=[query], n_results=n_results)


def search_by_document(query: str, document_type: str, n_results: int = 10) -> dict:
    """Targeted semantic search within a specific document type.

    Uses ChromaDB's ``where`` filter so only chunks from the requested
    document type are considered.
    """
    return collection.query(
        query_texts=[query],
        n_results=n_results,
        where={"document_type": document_type},
    )


def search_by_filename(query: str, filename: str, n_results: int = 10) -> dict:
    """Targeted semantic search within a specific file."""
    return collection.query(
        query_texts=[query],
        n_results=n_results,
        where={"filename": filename},
    )


def get_collection_stats() -> dict:
    """Return collection-level statistics."""
    return {"total_chunks": collection.count()}


def delete_document(filename: str) -> int:
    """Remove all chunks belonging to a specific document."""
    results = collection.get(where={"filename": filename})
    if results["ids"]:
        collection.delete(ids=results["ids"])
    return len(results["ids"])
