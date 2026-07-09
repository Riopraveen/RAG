"""One-time re-indexing script.

Clears the existing ChromaDB collection and re-processes every document
in the uploads/ directory with the enhanced metadata (document_type,
section-aware chunks).

Usage:
    cd backend
    python reindex.py
"""

import os
import sys

# Ensure the backend package is on the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import settings
from services.document_processor import extract_text
from services.embedding_service import collection, store_embeddings
from utils.chunker import chunk_text
from utils.cleaner import clean_text

DOCUMENT_TYPE_MAP = {
    "Employee_Directory": "employee_directory",
    "Leave_Policy": "leave_policy",
    "HR_Policy": "hr_policy",
    "Medical_Insurance": "medical_insurance",
    "Travel_Expense": "travel_expense",
    "Onboarding_SOP": "onboarding_sop",
    "Procurement_SOP": "procurement_sop",
    "IT_Security": "it_security",
    "Product_Release": "product_release",
    "Refund_Returns": "refund_returns",
}

def classify_document_type(filename: str) -> str:
    name_no_ext = os.path.splitext(filename)[0]
    for pattern, doc_type in DOCUMENT_TYPE_MAP.items():
        if pattern.lower() in name_no_ext.lower():
            return doc_type
    return "general"


def reindex_all():
    """Delete all existing chunks and re-ingest every uploaded document."""
    upload_dir = settings.UPLOAD_DIR

    # 1. List documents
    files = [
        f for f in os.listdir(upload_dir)
        if os.path.isfile(os.path.join(upload_dir, f)) and not f.startswith(".")
    ]
    if not files:
        print("⚠️  No documents found in", upload_dir)
        return

    print(f"📂  Found {len(files)} documents in {upload_dir}")
    print("─" * 60)

    # 2. Clear existing collection
    existing = collection.count()
    if existing > 0:
        print(f"🗑️  Clearing {existing} existing chunks from ChromaDB…")
        # Get all IDs and delete in batches
        all_data = collection.get()
        if all_data["ids"]:
            collection.delete(ids=all_data["ids"])
        print(f"   ✅ Cleared.")
    else:
        print("ℹ️  Collection is already empty.")

    print("─" * 60)

    # 3. Re-process each document
    total_chunks = 0
    for i, filename in enumerate(sorted(files), 1):
        file_path = os.path.join(upload_dir, filename)
        ext = os.path.splitext(filename)[1].lower()
        doc_type = classify_document_type(filename)

        print(f"\n[{i}/{len(files)}] {filename}")
        print(f"         Type: {doc_type} | Extension: {ext}")

        try:
            raw_pages = extract_text(file_path)
            for page in raw_pages:
                page["content"] = clean_text(page["content"])
            chunks = chunk_text(raw_pages)

            metadata = {
                "filename": filename,
                "file_type": ext,
                "document_type": doc_type,
            }
            ids = store_embeddings(chunks, metadata)
            total_chunks += len(ids)
            print(f"         ✅ {len(ids)} chunks indexed")
        except Exception as e:
            print(f"         ❌ ERROR: {e}")

    print("\n" + "═" * 60)
    print(f"✅  Re-indexing complete!  {total_chunks} total chunks across {len(files)} documents.")
    print(f"    Collection now has {collection.count()} chunks.")
    print("═" * 60)


if __name__ == "__main__":
    reindex_all()
