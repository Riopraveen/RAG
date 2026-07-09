import os
from config import settings
from services.document_processor import extract_text
from utils.chunker import chunk_text
from services.embedding_service import store_embeddings, collection

def sync_local_documents():
    """Scan LOCAL_DOCS_DIR and index new files into ChromaDB."""
    if not os.path.exists(settings.LOCAL_DOCS_DIR):
        print(f"Creating local docs directory: {settings.LOCAL_DOCS_DIR}")
        os.makedirs(settings.LOCAL_DOCS_DIR, exist_ok=True)
    
    # Supported extensions
    exts = {".pdf", ".docx", ".txt"}
    
    local_files = []
    for root, _, files in os.walk(settings.LOCAL_DOCS_DIR):
        for f in files:
            if os.path.splitext(f)[1].lower() in exts:
                local_files.append(os.path.join(root, f))
                
    # Get currently indexed files
    all_docs = collection.get(include=["metadatas"])
    indexed_files = set()
    if all_docs and all_docs.get("metadatas"):
        for meta in all_docs["metadatas"]:
            if meta and "filename" in meta:
                indexed_files.add(meta["filename"])
                
    results = {"added": 0, "skipped": 0, "errors": []}
    
    for file_path in local_files:
        filename = os.path.basename(file_path)
        
        # Skip if already indexed by filename (simple check)
        if filename in indexed_files:
            results["skipped"] += 1
            continue
            
        try:
            pages = extract_text(file_path)
            chunks = chunk_text(pages)
            
            # Basic metadata
            metadata = {
                "filename": filename,
                "document_type": "general" 
            }
            
            store_embeddings(chunks, metadata)
            results["added"] += 1
            
        except Exception as e:
            results["errors"].append(f"{filename}: {str(e)}")
            
    return results
