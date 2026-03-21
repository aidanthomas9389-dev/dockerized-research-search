# Architecture Overview

## Project Goal

Build a production-style Retrieval-Augmented Generation (RAG) system that answers natural-language questions grounded in real arXiv research papers. A reviewer can clone the repo, run `docker compose up`, ingest papers, and receive answers generated from paper content stored in PostgreSQL using vector similarity search.

---

## Core Technologies

- **FastAPI** — API layer
- **PostgreSQL + pgvector** — persistent storage with vector similarity search
- **OpenAI API** — `text-embedding-3-small` for embeddings (1536 dims), `gpt-4o-mini` for generation
- **Docker Compose** — containerized, reproducible environment
- **Python 3.12** — backend logic and ingestion

---

## System Components

### API Service (`app/`)

Built with FastAPI. Exposes endpoints for health checks, paper retrieval, keyword search, semantic search, and RAG query. Routers are registered in `main.py`; business logic lives in `app/services/`.

### Database (`db` service)

PostgreSQL with the `pgvector` extension enabled at startup. Stores paper metadata (title, abstract, authors, published date) plus a `Vector(1536)` embedding column per paper. The pgvector `<->` operator performs cosine similarity ranking at query time.

### Ingestion Pipeline (`ingest_arxiv.py`)

Standalone Python script (runs outside the container). Fetches paper metadata from the arXiv API, generates embeddings via OpenAI, and inserts records into PostgreSQL. Skips papers with duplicate titles on re-runs.

### Embedding Service (`app/services/embeddings.py`)

Wraps the OpenAI `text-embedding-3-small` model. Used at ingest time to embed `title + abstract` for each paper, and at query time to embed incoming search/RAG queries.

### Retrieval Service (`app/services/retrieval.py`)

Shared service used by both the semantic search endpoint and the RAG endpoint. Embeds the query, runs a pgvector cosine similarity query against stored paper embeddings, and returns the top-k results. Filters out papers with null embeddings.

### LLM Service (`app/services/llm.py`)

Wraps the OpenAI `gpt-4o-mini` chat API. `build_prompt()` constructs a system prompt instructing the model to answer only from provided abstracts, number its sources, and fall back with a fixed phrase when context is insufficient. `generate_answer()` calls the API and returns the response string.

---

## End-to-End Data Flow

### Ingestion (offline)

```
arXiv API
    │  fetch paper metadata (title, abstract, authors, date)
    ▼
embed_text(title + abstract)  →  OpenAI text-embedding-3-small
    │  1536-dimensional vector
    ▼
INSERT INTO papers (title, abstract, authors, published, embedding)
    │
    ▼
PostgreSQL + pgvector
```

### RAG Query (online)

```
POST /rag/query  { "question": "...", "k": 5 }
    │
    ▼
embed_text(question)  →  OpenAI text-embedding-3-small
    │  query vector
    ▼
pgvector cosine similarity  →  Top-k papers from PostgreSQL
    │
    ▼
build_prompt(question, papers)
    │  system + user message with numbered abstracts
    ▼
gpt-4o-mini  →  grounded answer string
    │
    ▼
RAGResponse { question, answer, sources[] }
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/papers` | List all papers |
| POST | `/papers` | Create a paper (testing) |
| GET | `/search?q=<query>` | Keyword search (title + abstract ILIKE) |
| POST | `/search/semantic` | Semantic search via pgvector |
| POST | `/rag/query` | Full RAG pipeline — retrieve + generate |

---

## Error Handling

| Scenario | Behavior |
|----------|----------|
| No papers retrieved for a query | Returns fixed fallback: "I don't have enough information to answer that based on the available papers." |
| OpenAI API unavailable | 503 returned with descriptive message |
| Papers with null embeddings | Filtered out before retrieval (`embedding IS NOT NULL`) |

---

## Containerization

`docker-compose.yml` defines two services:

- **`db`** — `pgvector/pgvector:pg14` image; PostgreSQL with pgvector pre-installed
- **`api`** — custom image built from `Dockerfile`; depends on `db`

The `lifespan` handler in `main.py` enables the pgvector extension and creates the `papers` table on startup.
