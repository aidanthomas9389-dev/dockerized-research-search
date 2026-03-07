# Day 5 Plan — RAG Generation (LLM Integration)

## Goal
Generate grounded, non-hallucinated answers by combining semantic retrieval with an LLM.

---

## Pre-work: Ingest more papers
Before running quality tests, ingest at least 20–50 papers so retrieval results are meaningful.
```bash
python ingest_arxiv.py
```

---

## Tasks

### 1. Refactor retrieval into a shared service
Before writing `rag.py`, extract the retrieval logic out of `search.py` into `app/services/retrieval.py` (currently dead code). Both `search.py` and `rag.py` will import from this service — no duplication.

`app/services/retrieval.py` should expose:
```python
def semantic_search(query: str, k: int, db: Session) -> list[Paper]:
    query_vector = cast(embed_text(query), Vector(1536))
    return db.query(Paper).order_by(Paper.embedding.op("<->")(query_vector)).limit(k).all()
```

Update `app/api/search.py` to call `semantic_search()` from the service instead of doing it inline.

### 2. Create `app/services/llm.py`
Wraps the OpenAI Chat API call.

```python
def generate_answer(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
```

### 3. Define the prompt template
Use this exact structure — lock it in before implementation:

```
System: You are a research assistant. Answer the user's question using ONLY the provided paper excerpts below. Cite papers by number (e.g. [1], [2]). If the context does not contain enough information to answer, respond with exactly: "I don't have enough information to answer that based on the available papers."

[1] Title: <title>
Abstract: <first 300 words of abstract>

[2] Title: <title>
Abstract: <first 300 words of abstract>

...

Question: <user question>
```

- Abstracts truncated to 300 words to control token usage
- Papers numbered so the LLM can cite them
- Fallback phrase is exact and testable

### 4. Create `POST /rag/query` endpoint
- File: `app/api/rag.py`
- Request body: `{ "question": str, "k": int = 5 }`
- Steps:
  1. Call `semantic_search(question, k, db)` from `app/services/retrieval.py`
  2. If no results returned, return fallback response immediately (do not call LLM)
  3. Build prompt using the template above
  4. Call `generate_answer(prompt)` from `app/services/llm.py`
  5. Return `{ "question", "answer", "sources" }`

### 5. Define error handling

| Failure | HTTP Status | Response |
|---|---|---|
| OpenAI API down / rate limited | 503 | `{ "error": "AI service temporarily unavailable" }` |
| No papers in DB | 200 | `{ "answer": "I don't have enough information...", "sources": [] }` |
| Missing API key | 500 | Log error server-side; return `{ "error": "Configuration error" }` |
| DB connection failure | 503 | `{ "error": "Database unavailable" }` |

### 6. Update `app/schemas.py`
Add:
- `RAGRequest` — `question: str`, `k: int = 5`
- `RAGResponse` — `question: str`, `answer: str`, `sources: list[PaperResponse]`

### 7. Register router in `main.py`
```python
from app.api.rag import router as rag_router
app.include_router(rag_router)
```

### 8. Add automated test
- File: `tests/test_rag.py`
- Use `pytest` + `httpx` (or FastAPI `TestClient`)
- At minimum: one test that hits `POST /rag/query` and asserts response shape

---

## Files to Create/Modify

| File | Action |
|---|---|
| `app/services/retrieval.py` | Rewrite with shared `semantic_search()` |
| `app/services/llm.py` | Create — wraps OpenAI Chat |
| `app/api/rag.py` | Create — RAG endpoint |
| `app/api/search.py` | Update to use `retrieval.py` service |
| `app/schemas.py` | Add RAG request/response models |
| `app/main.py` | Register RAG router |
| `tests/test_rag.py` | Create — automated test |
