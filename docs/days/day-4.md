# Day 4 — Semantic Retrieval (Vector Search)

## Status
Done | Branch: `day-4`

## Summary

Replaced keyword search with meaning-based retrieval using pgvector and OpenAI embeddings.

- Added `app/api/search.py` with `POST /search/semantic` endpoint
- Endpoint embeds the incoming user query via OpenAI `text-embedding-3-small`
- Runs cosine similarity search using pgvector's `<->` operator via SQLAlchemy
- Returns top-k papers ranked by semantic distance
- Added `app/schemas.py` with Pydantic response models
- Registered search router in `app/main.py`
- Fixed broken import in `app/services/retrieval.py` (`app.db.session` → `app.db.database`)

### New files
| File | Purpose |
|------|---------|
| `app/api/search.py` | Semantic search router and endpoint logic |
| `app/schemas.py` | Pydantic response models |
| `app/services/embeddings.py` | `embed_text()` helper (also added in day-3) |
| `app/services/retrieval.py` | Dead code — do not use, logic lives in `search.py` |

## Troubleshooting

### Issue 1: pgvector type casting error
**Symptom:** `POST /search/semantic` returned a 500 error.

**Root cause:** SQLAlchemy's `.op("<->")` passes the query embedding as a raw Python list. PostgreSQL doesn't know how to cast it to `vector`, throwing:
```
operator does not exist: vector <-> double precision[]
```

**Fix:** Wrap the embedding with SQLAlchemy's `cast()` before passing to the query:
```python
from sqlalchemy import cast
from pgvector.sqlalchemy import Vector

query_vector = cast(query_embedding, Vector(1536))
results = db.query(Paper).order_by(Paper.embedding.op("<->")(query_vector)).limit(k).all()
```

### Issue 2: broken import in `retrieval.py`
**Symptom:** `from app.db.session import get_db` — module does not exist.

**Root cause:** Wrong module path. The correct module is `app.db.database`.

**Fix:** Updated import to `from app.db.database import get_db`. Note: this file is unused — all working search logic is in `app/api/search.py`.

### Issue 3: missing `.env` file
**Symptom:** `docker compose up` failed — `.env not found`.

**Root cause:** `.env` was deleted from disk at some point (the file was tracked as a deletion in git). `docker-compose.yml` references it via `env_file: .env`.

**Fix:** Copied `.env.local` to `.env` (`cp .env.local .env`). Also added `.env.local` to `.gitignore`.

## Retrospective

- Putting the full search logic directly in `search.py` rather than delegating to `retrieval.py` was pragmatic but left dead code behind — worth cleaning up in a future pass
- The pgvector casting issue is a common gotcha: SQLAlchemy doesn't automatically cast Python lists to the `vector` type; always use `cast(..., Vector(n))`
- Git hygiene matters: `.env` was briefly staged before being caught — rotating API keys after any accidental exposure is essential
