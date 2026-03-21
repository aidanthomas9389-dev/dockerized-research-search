# CLAUDE.md — Dockerized Research Search

## Business Purpose

Build a production-style Retrieval-Augmented Generation (RAG) system where users ask natural-language questions and receive grounded, non-hallucinated answers based on real arXiv research papers. A reviewer should be able to clone the repo, run `docker compose up`, query a FastAPI endpoint, and receive answers generated from papers stored in PostgreSQL using vector search.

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
    retrieval.py       # semantic_search() — shared retrieval service (used by search and rag)
    llm.py             # generate_answer() — wraps OpenAI Chat API (added Day 5)
  ingestion/
    ingest_arxiv.py    # Standalone script: fetches arXiv metadata and inserts into DB

ingest_arxiv.py        # Root-level ingestion script (primary)
docker-compose.yml     # Defines `api` and `db` services
Dockerfile             # Builds the FastAPI app image
.env                   # Environment variables (not committed)
tests/                 # pytest test files
docs/
  days/                # Per-day retrospectives (day-N.md)
  plans/               # Per-day plans and test plans (day-N-plan.md, day-N-test-plan.md)
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/papers` | List all papers |
| POST | `/papers` | Create a test paper |
| GET | `/search?q=<query>` | Keyword search (title + abstract) |
| POST | `/search/semantic` | Semantic search using embeddings |
| POST | `/rag/query` | RAG — retrieve papers and generate a grounded answer |

### Semantic search request body
```json
{ "query": "transformer attention mechanism", "k": 5 }
```

### RAG query request body
```json
{ "question": "How do transformers use attention?", "k": 5 }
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

# Run tests
pytest tests/

# API available at
http://localhost:8000
http://localhost:8000/docs   # Swagger UI
```

## Database

- Table: `papers`
- pgvector extension is enabled at startup via `enable_pgvector()` in `database.py`
- `embedding` column is `Vector(1536)` — matches OpenAI `text-embedding-3-small`

## Known Issues / Watch Out For

- `app/services/retrieval.py` was dead code until Day 5 — it is now the shared retrieval service used by both `search.py` and `rag.py`
- The `api` service in `docker-compose.yml` has a hardcoded `sleep 10` to wait for the DB. This is fragile — consider `depends_on` with health checks in future.

## Project Roadmap

| Day | Goal | Status |
|-----|------|--------|
| 1 | RAG architecture & system design | Done |
| 2 | pgvector setup, vector column in DB | Done |
| 3 | Embeddings generated during ingestion | Done |
| 4 | Semantic search endpoint (`/search/semantic`) | Done |
| 5 | LLM integration, `/rag/query` endpoint | Current |
| 6 | Evaluation, tuning, "I don't know" fallback | Upcoming |
| 7 | Polish, README, demo | Upcoming |

## Branch Convention

The project is developed in day-based branches:
- `day-3-embeddings` — added pgvector + embedding support
- `day-4` — semantic search endpoint
- `day-5` (current) — LLM integration and RAG generation

## Work Pattern (Required for Every Day)

**Before planning any day:** Check the Technical Debt table in `docs/PROGRESS.md` and incorporate any open items targeted for that day into the plan doc.

Before implementing any day's work:

1. **Create a planning doc** at `docs/plans/day-N-plan.md` — tasks, files to create/modify, approach
2. **Create a test plan** at `docs/plans/day-N-test-plan.md` — explicit pass/fail criteria for every deliverable
3. **Wait for user review and approval** of both documents before writing any code
4. **After implementation**, run through the test plan and record results in `docs/days/day-N.md`
5. **Update `docs/PROGRESS.md`** — fill in the completed day's section and mark status as Done

Do not begin implementation until the user has explicitly approved the plan and test plan.

### Standards for every plan

- **No code duplication** — if two endpoints need the same logic, extract it to a service in `app/services/` first. Plan this refactor explicitly before implementing new features.
- **Error handling required** — every new endpoint must define what happens when dependencies fail (OpenAI down, DB unavailable, empty results). Define HTTP status codes and response shapes in the plan.
- **Prompt templates locked before implementation** — if the day involves LLM prompting, the exact prompt structure (including fallback phrases) must be written in the plan. Test plans check for exact fallback wording.
- **Ingest enough data** — before running quality/relevance tests, ensure at least 20–50 papers are in the DB. Add this as a pre-condition in the test plan.
- **Automated tests required** — every day that adds a new endpoint must include at least one `pytest` test in `tests/`. The test plan must include a step that runs `pytest` and expects it to pass.

## Key Patterns

- DB sessions use `get_db` as a FastAPI dependency (`Depends(get_db)`) via `app.db.database`
- Pydantic schemas live in `app/schemas.py`, not co-located with routers
- Routers are registered in `main.py` via `app.include_router(...)`
- Shared business logic lives in `app/services/`, not inside routers
- Always cast query embeddings with `cast(embedding, Vector(1536))` before pgvector queries
