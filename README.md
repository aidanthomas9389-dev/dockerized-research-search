# Dockerized Research Search — RAG Backend

A production-style **Retrieval-Augmented Generation (RAG)** system for answering natural-language questions grounded in real arXiv research papers.

A reviewer can clone this repo, run `docker compose up`, ingest papers, and receive grounded answers generated from papers stored in PostgreSQL using vector similarity search.

---

## What It Does

1. **Ingest** — fetch arXiv paper metadata and generate OpenAI embeddings at ingest time
2. **Retrieve** — embed a user query, run cosine similarity search against stored paper vectors (pgvector)
3. **Generate** — pass retrieved papers to an LLM (`gpt-4o-mini`) to produce a grounded, citation-backed answer

---

## Architecture

```
User Query
    │
    ▼
Embed query (OpenAI text-embedding-3-small)
    │
    ▼
pgvector cosine similarity search → Top-k papers
    │
    ▼
Build prompt (system instructions + paper abstracts)
    │
    ▼
LLM generation (gpt-4o-mini) → Grounded answer
```

**Stack:** FastAPI · PostgreSQL + pgvector · OpenAI API · Docker Compose · Python 3.12

---

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose
- Python 3.12+ (for running the ingestion script locally)
- An [OpenAI API key](https://platform.openai.com/api-keys)

---

## Setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd dockerized-research-search
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and fill in:

```env
POSTGRES_DB=research
POSTGRES_USER=user
POSTGRES_PASSWORD=password
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://user:password@db/research
```

### 3. Start all services

```bash
docker compose up --build
```

Both the `api` (FastAPI) and `db` (PostgreSQL + pgvector) services will start. The API will be available at `http://localhost:8000`.

### 4. Ingest papers

In a separate terminal, run the ingestion script to fetch arXiv papers and generate embeddings:

```bash
python ingest_arxiv.py
```

This fetches ~50 papers across ML topics, embeds them, and stores them in PostgreSQL. Duplicate papers are skipped on re-runs.

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Health check |
| GET | `/papers` | List all stored papers |
| POST | `/papers` | Create a paper (testing) |
| GET | `/search?q=<query>` | Keyword search (title + abstract) |
| POST | `/search/semantic` | Semantic search using embeddings |
| POST | `/rag/query` | RAG — retrieve papers and generate a grounded answer |

Interactive docs available at `http://localhost:8000/docs` (Swagger UI).

---

## Example Requests

### Semantic search

```bash
curl -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "attention mechanism in transformers", "k": 5}'
```

Returns the 5 most semantically similar papers.

### RAG query

```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How do transformers use attention mechanisms?", "k": 5}'
```

Example response:

```json
{
  "question": "How do transformers use attention mechanisms?",
  "answer": "Transformers use self-attention to compute relationships between all tokens in a sequence simultaneously, rather than processing them sequentially. According to the retrieved papers, the attention mechanism assigns weights to each token based on learned query, key, and value projections — allowing the model to capture long-range dependencies efficiently. Multi-head attention runs this process in parallel across multiple subspaces, enabling the model to attend to different aspects of the input at once.",
  "sources": [
    {
      "id": 12,
      "title": "Attention Is All You Need",
      "abstract": "...",
      "authors": "Vaswani et al.",
      "published": "2017-06-12"
    }
  ]
}
```

### "I don't know" fallback

When no relevant papers are found, the system returns:

```json
{
  "answer": "I don't have enough information to answer that based on the available papers."
}
```

---

## Running Tests

```bash
pytest tests/ -v
```

All tests run without a live database — integration-level tests use mocking.

---

## Project Structure

```
app/
  main.py              # FastAPI app, lifespan handler
  schemas.py           # Pydantic models (PaperResponse, RAGRequest, RAGResponse)
  models/paper.py      # SQLAlchemy Paper model with Vector(1536) embedding column
  db/database.py       # DB engine, session, pgvector setup
  api/
    papers.py          # GET /papers, POST /papers
    search.py          # GET /search, POST /search/semantic
    rag.py             # POST /rag/query
  services/
    embeddings.py      # embed_text() — OpenAI embeddings
    retrieval.py       # semantic_search() — shared pgvector retrieval
    llm.py             # generate_answer(), build_prompt() — OpenAI chat
ingest_arxiv.py        # Ingestion script (run locally after docker compose up)
docker-compose.yml
Dockerfile
tests/
```
