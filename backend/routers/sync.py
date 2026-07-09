"""Sync router — Trigger synchronization of local documents."""

from fastapi import APIRouter
from services.sync_service import sync_local_documents

router = APIRouter()

@router.post("/sync")
async def sync_documents():
    """Trigger a sync of the local documents directory."""
    try:
        results = sync_local_documents()
        return {"status": "success", "data": results}
    except Exception as e:
        return {"status": "error", "message": str(e)}
