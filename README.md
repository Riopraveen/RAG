# Enterprise RAG

An enterprise-grade **Retrieval-Augmented Generation** system with a FastAPI backend and React frontend.

## Architecture

| Layer | Tech | Purpose |
|-------|------|---------|
| **Backend** | FastAPI + Python | REST API, document processing |
| **Embeddings** | ChromaDB | Vector storage & semantic search |
| **LLM** | Google Gemini | Answer generation from context |
| **Frontend** | React + Vite | Dashboard UI |

## Quick Start

### 1. Set your API key

Edit `.env` at the project root:
```
GEMINI_API_KEY=your-gemini-key-here
```

### 2. Start the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

### 3. Start the frontend

```bash
cd frontend
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload a document (PDF/DOCX/TXT) |
| GET | `/api/documents` | List uploaded documents |
| DELETE | `/api/documents/{name}` | Delete a document |
| GET | `/api/search?q=...` | Semantic search |
| POST | `/api/chat` | RAG-powered Q&A |
| GET | `/api/health` | Health check |

## Features

- **Document Upload** — drag-and-drop PDF, DOCX, TXT
- **Text Extraction** — automatic parsing with PyPDF / python-docx
- **Chunking** — recursive text splitting with configurable overlap
- **Semantic Search** — cosine similarity over ChromaDB embeddings
- **RAG Chat** — grounded answers with source citations
