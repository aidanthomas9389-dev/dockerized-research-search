# Day 6 Test Plan — Evaluation & Improvements

## Success Criteria
- Both tech debt items (deduplication, null-embedding filter) are fixed and covered by automated tests
- All 7 pytest tests pass (5 existing + 2 new)
- 5 live RAG queries return grounded answers with claims traceable to sources
- Off-topic query triggers exact fallback phrase
- A k value is chosen and documented with rationale

---

## Pre-conditions
- `docker compose up` is running; `GET /health` returns 200
- At least 25 papers in DB with non-null embeddings (verify with `GET /papers`)
- `SELECT COUNT(*) FROM papers WHERE embedding IS NULL` returns 0, or TD-2 fix is applied first

---

## Test A: Null-embedding filter (automated)

**New test:** `test_semantic_search_skips_null_embeddings` in `tests/test_rag.py`

**What it does:** Mocks `db.query` to return one Paper with `embedding=None` and one with a real embedding. Calls `semantic_search()` and asserts the null-embedding paper is excluded.

**Pass:** Only the paper with a real embedding is in the result. No exception raised.
**Fail:** Null-embedding paper appears in results, or `TypeError` / pgvector error is raised.

---

## Test B: Deduplication (automated)

**New test:** `test_ingest_deduplication` in `tests/test_rag.py`

**What it does:** Calls `save_papers_to_db()` twice with the same paper title. After both calls, queries the DB and asserts the title appears exactly once.

**Pass:** `db.query(Paper).filter(Paper.title == "...").count()` equals 1.
**Fail:** Count is 2 (duplicate inserted).

---

## Test C: Full automated suite

**Command:**
```bash
pytest tests/ -v
```

**Pass:** All 7 tests pass (5 existing + 2 new), exit code 0.
**Fail:** Any test fails or errors.

---

## Test 1: Null-embedding filter does not crash retrieval (integration)

**Pre-condition:** At least one paper with `embedding=NULL` in the DB, OR TD-2 fix is applied and confirmed.

**Command:**
```bash
curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/search/semantic \
  -H "Content-Type: application/json" \
  -d '{"query": "attention mechanism", "k": 5}'
```

**Pass:** HTTP 200, results returned without 500 error.
**Fail:** HTTP 500 or pgvector error in logs.

---

## Test 2: Deduplication prevents double-insertion (integration)

**Steps:**
1. Record current paper count: `curl http://localhost:8000/papers | python3 -c "import sys,json; print(len(json.load(sys.stdin)))"`
2. Run ingest with the same keyword twice: `python ingest_arxiv.py "machine learning"` (twice)
3. Record paper count again

**Pass:** Count after second run equals count after first run (zero new rows added for duplicates).
**Fail:** Count increased by the number of papers fetched (all re-inserted).

---

## Test 3: RAG query — active learning

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the limitations of active learning in data streams?", "k": 5}'
```

**Pass:** Every factual claim in the answer can be traced to at least one returned source abstract. LLM cites papers by number.
**Fail:** Answer introduces facts not present in any source.

---

## Test 4: RAG query — ML in official statistics

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How is machine learning used in official statistics?", "k": 5}'
```

**Pass:** Answer is grounded in sources; all claims traceable.
**Fail:** Hallucinated content not present in sources.

---

## Test 5: RAG query — DOME framework

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the DOME framework?", "k": 5}'
```

**Pass:** Answer is grounded in sources, or fallback phrase if no relevant papers exist.
**Fail:** Answer invents details about DOME not in any source.

---

## Test 6: RAG query — energy landscape methods

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Explain energy landscape methods for ML interpretability", "k": 5}'
```

**Pass:** Answer grounded in sources, or fallback if no relevant papers.
**Fail:** Answer contains hallucinated claims.

---

## Test 7: RAG query — learning curves

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the challenges of learning curves in ML?", "k": 5}'
```

**Pass:** Answer grounded in sources.
**Fail:** Hallucinated claims.

---

## Test 8: Off-topic query triggers exact fallback (regression)

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the best pasta recipe?", "k": 5}'
```

**Pass:** Answer is exactly: `"I don't have enough information to answer that based on the available papers."`
**Fail:** LLM answers from general knowledge, or response is empty.

---

## Test 9: k-value comparison (tuning decision)

**Steps:**
1. Send the same question with k=3, k=5, k=10
2. Assess answer quality for each
3. Choose a default k and write rationale in `docs/days/day-6.md`

**Pass:** A specific k value is chosen and documented with written rationale.
**Fail:** No decision recorded; rationale absent from `day-6.md`.

---

## Summary Checklist

| # | Test | Pass/Fail |
|---|------|-----------|
| A | `test_semantic_search_skips_null_embeddings` passes | |
| B | `test_ingest_deduplication` passes | |
| C | All 7 pytest tests pass | |
| 1 | Semantic search returns 200 with no 500 from null embeddings | |
| 2 | Re-running ingest does not duplicate papers | |
| 3 | Active learning query: answer grounded in sources | |
| 4 | ML in statistics query: answer grounded in sources | |
| 5 | DOME framework query: grounded or fallback | |
| 6 | Energy landscape query: grounded or fallback | |
| 7 | Learning curves query: grounded in sources | |
| 8 | Off-topic query triggers exact fallback phrase | |
| 9 | k-value choice documented with rationale | |

All 12 items must pass for Day 6 to be considered complete.
