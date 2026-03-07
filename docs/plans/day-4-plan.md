# Day 4 Plan — Semantic Retrieval (Vector Search)

## Goal
Implement a semantic search endpoint that finds papers by meaning, not keywords.

## Tasks

### 1. Create `POST /search/semantic` endpoint
- File: `app/api/search.py`
- Request body: `{ "query": str, "k": int = 5 }`
- Steps inside the endpoint:
  1. Embed the user query using `text-embedding-3-small`
  2. Cast the embedding to `Vector(1536)` using SQLAlchemy `cast()`
  3. Query the DB using pgvector's `<->` cosine distance operator
  4. Return top-k papers ordered by distance

```python
from sqlalchemy import cast
from pgvector.sqlalchemy import Vector

query_vector = cast(query_embedding, Vector(1536))
results = db.query(Paper).order_by(Paper.embedding.op("<->")(query_vector)).limit(k).all()
```

> **Important:** Always use `cast(..., Vector(1536))` — passing a raw Python list to `.op("<->")` will cause a Postgres type error.

### 2. Add Pydantic schemas
- File: `app/schemas.py`
- Define `SemanticSearchRequest` (query, k) and response model

### 3. Register router in `main.py`
- Import and include the search router:
```python
from app.api.search import router as search_router
app.include_router(search_router)
```

## Verification
```bash
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "transformer attention mechanism", "k": 5}'
```
- Expect a JSON response with `query` and `results` array
- Results should be semantically relevant, not keyword matches
