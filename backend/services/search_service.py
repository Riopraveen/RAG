"""Semantic search layer on top of the embedding service."""

from services.embedding_service import search_embeddings, search_by_document, search_by_filename


def _format_results(results: dict) -> list:
    """Convert raw ChromaDB results into a flat list of dicts."""
    formatted = []
    if results and results.get("documents"):
        for i, doc in enumerate(results["documents"][0]):
            formatted.append(
                {
                    "content": doc,
                    "metadata": results["metadatas"][0][i] if results.get("metadatas") else {},
                    "distance": results["distances"][0][i] if results.get("distances") else None,
                }
            )
    return formatted


QUERY_EXPANSION = {
    "procurement_sop": ["procurement", "purchase", "buy", "acquire", "vendor", "supplier", "quotes", "approval", "PRF"],
    "travel_expense": ["travel", "trip", "hotel", "flight", "per diem", "car", "transportation"],
    "leave_policy": ["leave", "holiday", "CL", "SL", "EL", "casual", "sick", "earned"],
    "hr_policy": ["notice", "resignation", "separation", "exit", "notice period", "settlement", "FnF", "probation"],
    "it_security": ["security", "IT", "password", "VPN", "phishing", "data"],
    "medical_insurance": ["medical", "insurance", "health", "hospital", "claim", "coverage"],
    "onboarding_sop": ["hire", "joining", "onboarding", "training", "new employee", "core values"]
}

def apply_boosting(results: list, query: str) -> list:
    """Boost scores for relevant documents based on query keywords by reducing distance by 33% (equivalent to +50% weight)."""
    query_lower = query.lower()
    boost_docs = set()
    for doc_type, keywords in QUERY_EXPANSION.items():
        if any(kw.lower() in query_lower for kw in keywords):
            boost_docs.add(doc_type)

    for res in results:
        if res["metadata"].get("document_type") in boost_docs and res.get("distance") is not None:
             res["distance"] *= 0.67  # Lower distance is better

    results.sort(key=lambda x: x.get("distance", float("inf")))
    return results

def semantic_search(query: str, n_results: int = 15) -> list:
    """Return formatted search results with content, metadata, and distance, with boosting applied."""
    results = search_embeddings(query, n_results)
    formatted = _format_results(results)
    return apply_boosting(formatted, query)


def targeted_search(query: str, document_type: str, n_results: int = 10) -> list:
    """Search within a specific document type (e.g. 'employee_directory')."""
    results = search_by_document(query, document_type, n_results)
    return _format_results(results)


def filename_search(query: str, filename: str, n_results: int = 10) -> list:
    """Search within a specific uploaded file."""
    results = search_by_filename(query, filename, n_results)
    return _format_results(results)
