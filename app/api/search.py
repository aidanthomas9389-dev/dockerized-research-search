import os
from openai import OpenAI
from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import cast
from sqlalchemy.orm import Session
from pgvector.sqlalchemy import Vector
from app.db.database import SessionLocal
from app.models.paper import Paper

# OpenAI setup
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
EMBEDDING_MODEL = "text-embedding-3-small"

# FastAPI router
router = APIRouter(prefix="/search", tags=["search"])

class SemanticSearchRequest(BaseModel):
    query: str
    k: int = 5

def semantic_search(query: str, k: int = 5):
    db: Session = SessionLocal()

    try:
        # 1. Embed the user query
        query_embedding = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=query
        ).data[0].embedding

        # 2. Run vector search using pgvector's <-> operator for cosine distance
        query_vector = cast(query_embedding, Vector(1536))
        results = (
            db.query(Paper)
            .order_by(Paper.embedding.op("<->")(query_vector))
            .limit(k)
            .all()
        )

        # 3. Convert results to dict
        return [
            {
                "id": paper.id,
                "title": paper.title,
                "abstract": paper.abstract,
                "authors": paper.authors,
            }
            for paper in results
        ]

    finally:
        db.close()


@router.post("/semantic")
def semantic_search_endpoint(request: SemanticSearchRequest):
    results = semantic_search(request.query, request.k)
    return {
        "query": request.query,
        "results": results
    }

