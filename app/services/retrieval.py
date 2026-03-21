from sqlalchemy import cast
from sqlalchemy.orm import Session
from pgvector.sqlalchemy import Vector

from app.services.embeddings import embed_text
from app.models.paper import Paper


def semantic_search(query: str, k: int, db: Session) -> list[Paper]:
    embedding = embed_text(query)
    query_vector = cast(embedding, Vector(1536))
    return (
        db.query(Paper)
        .filter(Paper.embedding.isnot(None))
        .order_by(Paper.embedding.op("<->")(query_vector))
        .limit(k)
        .all()
    )
