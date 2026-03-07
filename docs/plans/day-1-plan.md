# Day 1 Plan — RAG Architecture & System Design

## Goal
Clearly define what is being built and why before writing any code.

## Tasks

### 1. Define the RAG flow
- User sends a natural-language question
- Query is embedded using OpenAI
- Embedded query is compared against stored paper embeddings in pgvector
- Top-k papers are retrieved as context
- Context + question are sent to an LLM (OpenAI Chat)
- LLM returns a grounded answer

### 2. Select tech stack
- Embedding model: `text-embedding-3-small` (1536 dims, cheap, fast)
- Vector store: PostgreSQL + pgvector
- API layer: FastAPI
- LLM: OpenAI Chat (`gpt-4o-mini` or similar)
- Containerization: Docker Compose

### 3. Scaffold project structure
```
app/
  main.py
  models/
  db/
  api/
  services/
  ingestion/
docs/
Dockerfile
docker-compose.yml
requirements.txt
.env
```

### 4. Write architecture documentation
- Document data flow end-to-end
- List all system components and their responsibilities

## Verification
- Project runs with `docker compose up` (even if just a health check)
- `docs/architecture.md` exists and describes the system
- README explains the goal and how to run the project
