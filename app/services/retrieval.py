from app.services.embeddings import embed_text
from app.db.database import get_db

def semantic_search(query: str, k: int):
    embedding = embed_text(query)
    db = get_db()

    sql = """
        SELECT id, title, abstract,
               embedding <-> :embedding AS distance
        FROM papers
        ORDER BY distance
        LIMIT :k;
    """

    results = db.execute(
        sql,
        {"embedding": embedding, "k": k}
    ).fetchall()

    return [
        {
            "id": r.id,
            "title": r.title,
            "abstract": r.abstract,
            "score": float(r.distance)
        }
        for r in results
    ]

