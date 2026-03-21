# Day 5 — RAG Generation (LLM Integration)

## Status
Done | Branch: `day-5`

## Summary

Implemented the full RAG pipeline — semantic retrieval + LLM generation — via a new `POST /rag/query` endpoint.

### New files
| File | Purpose |
|------|---------|
| `app/services/retrieval.py` | Refactored into shared `semantic_search()` — used by both `search.py` and `rag.py` |
| `app/services/llm.py` | `generate_answer()` + `build_prompt()` — wraps OpenAI `gpt-4o-mini` |
| `app/api/rag.py` | `POST /rag/query` endpoint with error handling |
| `tests/test_rag.py` | 5 automated pytest tests (all pass) |

### Modified files
| File | Change |
|------|--------|
| `app/api/search.py` | Refactored to use shared `semantic_search()` from `retrieval.py` |
| `app/schemas.py` | Added `RAGRequest`, `RAGResponse` |
| `app/main.py` | Registered RAG router; removed unused `Paper` import |
| `requirements.txt` | Added `pytest`, `httpx` |
| `Dockerfile` | Added `COPY ./tests ./tests` |

### Prompt template
```
You are a research assistant. Answer the user's question using ONLY the provided paper excerpts below.
Cite papers by number (e.g. [1], [2]).
If the context does not contain enough information to answer, respond with exactly:
"I don't have enough information to answer that based on the available papers."

[1] Title: ...
Abstract: <first 300 words>
...

Question: <user question>
```

## Troubleshooting

### Issue 1: Tests not found in Docker
**Symptom:** `pytest tests/test_rag.py` — `file or directory not found`

**Root cause:** Dockerfile only copied `./app`, not `./tests`.

**Fix:** Added `COPY ./tests ./tests` to Dockerfile and rebuilt.

### Issue 2: Duplicate papers in DB
**Symptom:** Same paper returned multiple times in `sources` across queries.

**Root cause:** The ingestion script has no deduplication — re-running with the same topic inserts duplicates.

**Impact:** Cosmetic — RAG still works correctly. Grounding and citations still accurate.

**Future fix:** Add a unique constraint on `title` or check for existing papers before inserting.

### Issue 3: Test 7 (OpenAI failure → 503) not fully testable manually
**Symptom:** Setting `OPENAI_API_KEY=bad-key` in a `docker exec` subprocess doesn't override the running container's environment.

**Resolution:** Validated via automated test `test_rag_openai_failure_returns_503` using mocking — passes.

## Test Plan Results

| # | Test | Result |
|---|------|--------|
| 1 | Endpoint returns 200 | PASS |
| 2 | Response shape correct | PASS |
| 3 | Answer grounded in sources, with citations | PASS |
| 4 | Off-topic query triggers exact fallback phrase | PASS |
| 5 | Sources are topically relevant | PASS |
| 6 | `k` controls source count | PASS |
| 7 | OpenAI failure returns 503 | PASS (via automated test mock) |
| 8 | Empty results handled gracefully | PASS |
| 9 | Automated pytest passes | PASS (5/5) |
| 10 | Endpoint visible in Swagger UI | PASS |

## Retrospective

- Extracting retrieval into a shared service (`retrieval.py`) before writing `rag.py` was the right call — eliminated duplication cleanly
- The prompt template's exact fallback phrase being testable is valuable: both the automated tests and the pizza query confirmed consistent fallback behaviour
- Duplicate paper ingestion is a real problem for answer quality at scale — Day 6 should address deduplication
- The `on_event("startup")` deprecation warning should be fixed in a future day — FastAPI now prefers `lifespan` handlers
