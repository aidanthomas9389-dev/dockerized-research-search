# Project Progress — RAG Research Assistant

A production-style RAG system for answering natural-language questions grounded in real arXiv papers.

**Stack:** FastAPI · PostgreSQL + pgvector · OpenAI (`text-embedding-3-small`, `gpt-4o-mini`) · Docker Compose

---

## Overall Status

| Day | Goal | Status | Branch |
|-----|------|--------|--------|
| 1 | RAG architecture & system design | Done | `main` |
| 2 | pgvector setup, vector column in DB | Done | `main` |
| 3 | Embeddings generated during ingestion | Done | `day-3-embeddings` |
| 4 | Semantic search endpoint | Done | `day-4` |
| 5 | LLM integration, `/rag/query` endpoint | Done | `day-5` |
| 6 | Evaluation, tuning, "I don't know" fallback | Done | `day-6` |
| 7 | Polish, README, demo | Done | `day-7` |

---

## Technical Debt

| Item | Priority | Target Day | Status |
|------|----------|------------|--------|
| Fix duplicate paper ingestion (no deduplication in ingest script) | High | Day 6 | Closed |
| Add `.filter(Paper.embedding.isnot(None))` to `semantic_search()` | Medium | Day 6 | Closed |
| Replace `on_event("startup")` with `lifespan` handler in `main.py` | Low | Day 7 | Closed |
| Replace deprecated `class Config` with `model_config` in `schemas.py` | Low | Day 7 | Closed |

---

## Day 1 — RAG Architecture & System Design

**Goal:** Define what is being built before writing any code.

**Completed:**
- Defined end-to-end RAG flow: embed query → vector search → LLM generation
- Selected tech stack: FastAPI, PostgreSQL + pgvector, OpenAI, Docker Compose
- Scaffolded project structure: `app/`, `docs/`, `Dockerfile`, `docker-compose.yml`
- Wrote `docs/architecture.md` covering data flow and system components
- Initial README with goal and setup instructions

**Key decision:** Chose `text-embedding-3-small` (1536 dims) — cheap, fast, and high quality for semantic search.

---

## Day 2 — Vector Database Setup (pgvector)

**Goal:** Enable vector storage in PostgreSQL.

**Completed:**
- Enabled `pgvector` extension via `enable_pgvector()` in `app/db/database.py`
- Added `embedding = Column(Vector(1536))` to `app/models/paper.py`
- Configured Docker Compose with `api` and `db` services
- Scaffolded `GET /health`, `GET /papers`, `POST /papers` endpoints

**Key decision:** Used `pgvector/pgvector:pg14` Docker image — no manual extension compilation needed.

---

## Day 3 — Embeddings During Ingestion

**Goal:** Papers are embedded automatically at ingest time.

**Completed:**
- Created `app/services/embeddings.py` with `embed_text()` wrapping OpenAI embeddings API
- Updated `app/ingestion/ingest_arxiv.py` to embed `title + abstract` per paper
- Batch embedding calls to avoid rate limits
- Papers stored with non-null `embedding` column in Postgres

**Key decision:** Embed at ingest time (not query time) — keeps search latency low.

---

## Day 4 — Semantic Search Endpoint

**Goal:** Replace keyword search with meaning-based retrieval.

**Completed:**
- Added `POST /search/semantic` in `app/api/search.py`
- Embeds user query via OpenAI, runs cosine similarity with pgvector `<->` operator
- Returns top-k papers ranked by semantic distance
- Added `app/schemas.py` with Pydantic response models
- Fixed broken import in `app/services/retrieval.py`
- Fixed `.env` tracking in git (unstaged, added to `.gitignore`)

**Notable bug fixed:** SQLAlchemy doesn't auto-cast Python lists to `vector` — must use `cast(embedding, Vector(1536))`.

**Endpoints added:**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/search/semantic` | Semantic search using embeddings |

---

## Day 5 — RAG Generation (LLM Integration)

**Goal:** Generate grounded, non-hallucinated answers using retrieved papers.

**Completed:**
- Refactored `app/services/retrieval.py` into a shared `semantic_search()` service used by both search and RAG
- Created `app/services/llm.py` with `generate_answer()` and `build_prompt()` (using `gpt-4o-mini`)
- Created `app/api/rag.py` with `POST /rag/query` — full RAG pipeline with error handling
- Prompt template truncates abstracts to 300 words, numbers sources for citation
- Exact fallback phrase for insufficient context: `"I don't have enough information to answer that based on the available papers."`
- Added 5 automated pytest tests (all passing)
- Ingested 25 papers with embeddings across ML, deep learning, NLP, neural networks topics

**Test plan results:** 10/10 tests passed.

**Endpoints added:**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/rag/query` | RAG — retrieve papers, generate grounded answer |

**Known issue carried forward:** Ingestion script has no deduplication — same paper can be inserted multiple times.

---

## Day 6 — Evaluation & Improvements

**Goal:** Improve answer quality and relevance through tuning and safeguards.

**Completed:**
- Fixed critical bug: root-level `ingest_arxiv.py` was not calling `embed_text()` and had no deduplication — 25 DB rows were just 5 unique papers ingested 5× each
- Added deduplication (title check before insert) and `embed_text()` call to `ingest_arxiv.py`
- Added `.filter(Paper.embedding.isnot(None))` to `semantic_search()` in `retrieval.py`
- Added `COPY ingest_arxiv.py .` to Dockerfile so root script is testable inside the container
- Added 2 new pytest tests: `test_semantic_search_skips_null_embeddings`, `test_ingest_deduplication`
- All 7 pytest tests passing
- Re-ingested 47 unique papers across 9 diverse ML topics
- Ran 5 live RAG queries: Q2–Q4 returned grounded answers; Q1/Q5 correctly triggered fallback
- Validated k=5 as correct default (k=10 added noise without improving quality)
- Validated existing prompt — no changes needed

**Test plan results:** 12/12 checks passed.

**Key decision:** k=5 confirmed as default. Prompt unchanged — already grounded and validated.

---

## Day 7 — Polish, Documentation & Demo

**Goal:** Make the project portfolio-ready.

**Completed:**
- Rewrote README.md with full architecture overview, prerequisites, setup steps, all endpoints, curl examples, and example RAG response
- Rewrote `docs/architecture.md` to document the full RAG system (ingestion flow, query flow, all services, error handling)
- Replaced deprecated `@app.on_event("startup")` with `lifespan` handler in `main.py`
- Replaced deprecated `class Config` with `model_config = ConfigDict(from_attributes=True)` in `schemas.py`
- All 11 test plan checks passed

**Test plan results:** 11/11 checks passed.

---

## API Reference (current)

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/papers` | List all papers |
| POST | `/papers` | Create a test paper |
| GET | `/search?q=<query>` | Keyword search |
| POST | `/search/semantic` | Semantic search via embeddings |
| POST | `/rag/query` | RAG — grounded answer from retrieved papers |

### Example requests

```bash
# Semantic search
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "attention mechanism in transformers", "k": 5}'

# RAG query
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How is machine learning used in official statistics?", "k": 5}'
```
