"""Chat router — RAG-powered Q&A over uploaded documents."""

import re
from fastapi import APIRouter
from pydantic import BaseModel

from services.llm_service import generate_response
from services.search_service import semantic_search, targeted_search

router = APIRouter()

# Keyword mapping to document_type
KEYWORD_ROUTING = {
    "travel_expense": [r"\bhotel\b", r"\bflight\b", r"\bper diem\b", r"\bcar\b", r"\btransportation\b", r"\btravel\b", r"\btrip\b"],
    "employee_directory": [r"\bgrade\b", r"\bmanager\b", r"\bemail\b", r"\bdesignation\b", r"\bteam\b", r"\breporting\b"],
    "hr_policy": [r"\bprobation\b", r"\bresign\b", r"\bnotice period\b", r"\btermination\b", r"\bseparation\b", r"\bexit\b", r"\bsettlement\b", r"\bfnf\b", r"\bnotice\b"],
    "medical_insurance": [r"\bhealth\b", r"\bhospital\b", r"\bclaim\b", r"\bcoverage\b", r"\bmedical\b", r"\binsurance\b"],
    "onboarding_sop": [r"\bcore values\b", r"\bhire\b", r"\bjoining\b", r"\bonboarding\b", r"\btraining\b", r"\bnew employee\b"],
    "procurement_sop": [r"\bbuy\b", r"\bacquire\b", r"\bvendor\b", r"\bsupplier\b", r"\bquotes\b", r"\bapproval\b", r"\bprf\b", r"\bprocurement\b", r"\bpurchase\b"],
    "it_security": [r"\bpassword\b", r"\bvpn\b", r"\bphishing\b", r"\bdata\b", r"\bsecurity\b", r"\bit\b", r"\blaptop\b", r"\bdevice\b"],
    "product_release": [r"\bbug\b", r"\bacm\b", r"\bversion\b", r"\brelease\b", r"\bpatch\b", r"\bfix\b"],
    "refund_returns": [r"\brefund\b", r"\breturn\b", r"\bcancel\b", r"\bexchange\b"],
    "leave_policy": [r"\bleave\b", r"\bholiday\b", r"\bcl\b", r"\bsl\b", r"\bel\b", r"\bcasual\b", r"\bsick\b", r"\bearned\b"],
}

class ChatRequest(BaseModel):
    question: str
    n_context: int = 20


class ChatResponse(BaseModel):
    answer: str
    sources: list
    question: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Retrieve relevant context and generate a grounded answer."""
    question_lower = request.question.lower()
    n_context = request.n_context
    n_context = request.n_context

    try:
        results = semantic_search(request.question, n_results=n_context)
        existing_contents = {r["content"] for r in results if "content" in r}
        
        for doc_type, keywords in KEYWORD_ROUTING.items():
            for keyword in keywords:
                if re.search(keyword, question_lower, re.IGNORECASE):
                    forced_results = targeted_search(request.question, doc_type, n_results=3)
                    for fr in forced_results:
                        if fr.get("content") and fr["content"] not in existing_contents:
                            results.append(fr)
                            existing_contents.add(fr["content"])
                    break
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "ResourceExhausted" in error_msg or "quota" in error_msg.lower() or "503" in error_msg:
            # Rate limit hit during search (embedding generation)
            answer = (
                "✦ DIRECT ANSWER\n"
                "The Gemini API rate limit has been reached. Please wait a few seconds and try again.\n\n"
                "📋 DETAILS\n"
                "You are using the Free Tier of the Gemini API, which has a strict limit on requests per minute. "
                "Because of the extensive testing, this limit was temporarily hit.\n\n"
                "⚠️ CONDITIONS\n"
                "- Must wait 30-60 seconds before making the next request.\n\n"
                "🟢 CONFIDENCE: High"
            )
            return ChatResponse(
                answer=answer,
                sources=[],
                question=request.question,
            )
        else:
            raise e
    
    answer = generate_response(request.question, results)

    final_answer = answer
    final_results = results

    return ChatResponse(
        answer=final_answer,
        sources=final_results,
        question=request.question,
    )
