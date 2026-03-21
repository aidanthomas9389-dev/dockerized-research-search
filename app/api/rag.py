from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from openai import APIError, RateLimitError

from app.db.database import get_db
from app.services.retrieval import semantic_search
from app.services.llm import generate_answer, build_prompt
from app.schemas import RAGRequest, RAGResponse, PaperResponse

router = APIRouter(prefix="/rag", tags=["rag"])

FALLBACK = "I don't have enough information to answer that based on the available papers."


@router.post("/query", response_model=RAGResponse)
def rag_query(request: RAGRequest, db: Session = Depends(get_db)):
    # 1. Retrieve top-k papers via semantic search
    try:
        papers = semantic_search(request.question, request.k, db)
    except Exception:
        raise HTTPException(status_code=503, detail="Database unavailable")

    # 2. If no papers found, skip LLM and return fallback
    if not papers:
        return RAGResponse(
            question=request.question,
            answer=FALLBACK,
            sources=[]
        )

    # 3. Build prompt and call LLM
    try:
        prompt = build_prompt(request.question, papers)
        answer = generate_answer(prompt)
    except (APIError, RateLimitError):
        raise HTTPException(status_code=503, detail="AI service temporarily unavailable")
    except Exception:
        raise HTTPException(status_code=503, detail="AI service temporarily unavailable")

    # 4. Return answer with sources
    return RAGResponse(
        question=request.question,
        answer=answer,
        sources=[PaperResponse.model_validate(p) for p in papers]
    )
