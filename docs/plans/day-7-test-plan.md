# Day 7 Test Plan — Polish, Documentation & Demo

## Pre-conditions
- All Day 6 pytest tests still pass (7 tests)
- Docker services are running (`docker compose up`)

---

## Test 1 — Tech Debt: lifespan handler (main.py)

**Check:** `app/main.py` uses `@asynccontextmanager` lifespan, not `@app.on_event("startup")`

**Pass:** `on_event` does not appear in `main.py`; `lifespan` is imported and used
**Fail:** `@app.on_event("startup")` still present

---

## Test 2 — Tech Debt: model_config in schemas.py

**Check:** `app/schemas.py` uses `model_config = ConfigDict(from_attributes=True)`, not `class Config`

**Pass:** `class Config` does not appear in `schemas.py`; `ConfigDict` is imported and used
**Fail:** `class Config` still present

---

## Test 3 — Existing pytest suite still passes

**Command:** `pytest tests/ -v`

**Pass:** All 7 tests pass, 0 failures
**Fail:** Any test fails or errors

---

## Test 4 — README: Prerequisites section

**Check:** README has a section listing prerequisites

**Pass:** README includes Docker, Docker Compose, Python 3.12+, and OpenAI API key
**Fail:** Any of these are missing

---

## Test 5 — README: Setup steps

**Check:** README has numbered setup steps a new developer can follow

**Pass:** Steps include: clone repo, configure `.env`, `docker compose up --build`, `python ingest_arxiv.py`
**Fail:** Any step is missing or out of order

---

## Test 6 — README: All endpoints documented

**Check:** README lists all 6 API endpoints with method, path, and description

**Pass:** All of GET /health, GET /papers, POST /papers, GET /search, POST /search/semantic, POST /rag/query are present
**Fail:** Any endpoint is missing

---

## Test 7 — README: curl examples for key endpoints

**Check:** README includes curl examples for both `/search/semantic` and `/rag/query`

**Pass:** Both curl blocks are present with correct JSON body shapes
**Fail:** Either is missing

---

## Test 8 — README: Example output shown

**Check:** README shows at least one example response (JSON or prose) for `/rag/query`

**Pass:** An example answer or JSON response is shown
**Fail:** No example output present

---

## Test 9 — architecture.md reflects full RAG system

**Check:** `docs/architecture.md` describes all system components including embeddings, pgvector, and LLM generation

**Pass:** Document includes: embedding generation (OpenAI), vector store (pgvector), retrieval step, LLM generation step, and the full data flow
**Fail:** Document still describes the old keyword-only system (no embeddings/LLM)

---

## Test 10 — Day-7 retrospective written

**Check:** `docs/days/day-7.md` exists and is non-empty

**Pass:** File exists, documents what was completed, and notes anything left for future improvement
**Fail:** File missing or empty

---

## Test 11 — PROGRESS.md updated

**Check:** Day 7 row shows "Done" and the Completed section is filled in

**Pass:** Status is "Done", technical debt items (TD for lifespan and model_config) are marked Closed
**Fail:** Still shows "Upcoming" or completed section is empty
