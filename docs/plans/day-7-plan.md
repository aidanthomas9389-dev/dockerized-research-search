# Day 7 Plan — Polish, Documentation & Demo

## Goal
Make the project portfolio-ready and fully presentable to a reviewer.

## Tasks

### 1. Update README.md
- Architecture overview (with diagram if possible)
- Prerequisites (Docker, OpenAI API key)
- Setup steps:
  1. Clone repo
  2. Copy `.env.local` to `.env` and add API key
  3. `docker compose up --build`
  4. `python ingest_arxiv.py`
- All endpoint descriptions with example `curl` commands
- Example input/output for `/search/semantic` and `/rag/query`

### 2. Add curl examples to README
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

### 3. Verify Swagger UI works cleanly
- Navigate to `http://localhost:8000/docs`
- All endpoints should appear with correct request/response schemas
- Take a screenshot for the README or portfolio

### 4. Final system check
Run through the complete flow end-to-end:
1. `docker compose up --build` — both services start cleanly
2. `python ingest_arxiv.py` — papers are ingested with embeddings
3. `GET /health` — returns 200
4. `GET /papers` — returns list of papers
5. `POST /search/semantic` — returns relevant papers
6. `POST /rag/query` — returns a grounded answer

### 5. Update `docs/architecture.md`
- Reflect the full RAG system (embeddings, vector search, LLM generation)
- Update the data flow to include the LLM step

### 6. Write day-7 retrospective
- Capture what the project looks like at completion
- Note anything left for future improvement

## Verification
- A new developer can clone the repo, follow the README, and get a working RAG answer with zero prior context
- Swagger UI at `/docs` shows all endpoints cleanly
- README contains at least one example query with expected output
