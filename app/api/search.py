from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.retrieval import semantic_search

router = APIRouter(prefix="/search", tags=["search"])


class SemanticSearchRequest(BaseModel):
    query: str
    k: int = 5


@router.post("/semantic")
def semantic_search_endpoint(request: SemanticSearchRequest, db: Session = Depends(get_db)):
    results = semantic_search(request.query, request.k, db)
    return {
        "query": request.query,
        "results": [
            {
                "id": paper.id,
                "title": paper.title,
                "abstract": paper.abstract,
                "authors": paper.authors,
            }
            for paper in results
        ]
    }
