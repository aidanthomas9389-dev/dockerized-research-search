# CLAUDE.md — Dockerized Research Search

## Project Overview

A Dockerized backend for searching arXiv academic papers via a FastAPI REST API, backed by PostgreSQL with pgvector for semantic (vector) search using OpenAI embeddings.

## Tech Stack

- **FastAPI** — API layer
- **PostgreSQL + pgvector** — storage and vector similarity search
- **Docker Compose** — containerized environment
- **OpenAI API** (`text-embedding-3-small`, 1536 dimensions) — generates paper embeddings
- **SQLAlchemy** — ORM
- **Python 3.12**

## Project Structure

```
app/
  main.py              # FastAPI app entry point, startup hooks
  schemas.py           # Pydantic response models (PaperResponse)
  models/
    paper.py           # SQLAlchemy Paper model (id, title, abstract, authors, published, embedding)
  db/
    database.py        # SQLAlchemy engine, Base, SessionLocal, get_db, enable_pgvector
  api/
    papers.py          # GET /papers, POST /papers, GET /search (keyword search)
    search.py          # POST /search/semantic (vector search via OpenAI + pgvector)
  services/
    embeddings.py      # embed_text() — wraps OpenAI embeddings API
    retrieval.py       # semantic_search() — raw SQL vector search (NOTE: may have import issues, see below)
  ingestion/
    ingest_arxiv.py    # Standalone script: fetches arXiv metadata and inserts into DB

ingest_arxiv.py        # Root-level ingestion script (primary)
docker-compose.yml     # Defines `api` and `db` services
Dockerfile             # Builds the FastAPI app image
.env                   # Environment variables (not committed)
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/papers` | List all papers |
| POST | `/papers` | Create a test paper |
| GET | `/search?q=<query>` | Keyword search (title + abstract) |
| POST | `/search/semantic` | Semantic search using embeddings |

### Semantic search request body
```json
{ "query": "transformer attention mechanism", "k": 5 }
```

## Environment Variables

Required in `.env`:
```
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
OPENAI_API_KEY=
DATABASE_URL=postgresql://<user>:<password>@db/<db>
```

## Running the Project

```bash
# Start all services
docker compose up --build

# Run ingestion script (after DB is up)
python ingest_arxiv.py

# API available at
http://localhost:8000
http://localhost:8000/docs   # Swagger UI
```

## Database

- Table: `papers`
- pgvector extension is enabled at startup via `enable_pgvector()` in `database.py`
- `embedding` column is `Vector(1536)` — matches OpenAI `text-embedding-3-small`

## Known Issues / Watch Out For

- `app/services/retrieval.py` imports from `app.db.session` which does not exist. The correct module is `app.db.database`. This file may be unused — the working semantic search logic is in `app/api/search.py`.
- The `api` service in `docker-compose.yml` has a hardcoded `sleep 10` to wait for the DB. This is fragile — consider `depends_on` with health checks in future.
- `app/services/retrieval.py` passes the embedding list directly to raw SQL without explicit casting, which may fail with pgvector.

## Branch Convention

The project is developed in day-based branches:
- `day-3-embeddings` — added pgvector + embedding support
- `day-4` (current) — semantic search endpoint

## Key Patterns

- DB sessions use `get_db` as a FastAPI dependency (`Depends(get_db)`) via `app.db.database`
- Pydantic schemas live in `app/schemas.py`, not co-located with routers
- Routers are registered in `main.py` via `app.include_router(...)`
