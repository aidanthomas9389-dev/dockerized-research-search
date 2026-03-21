# Day 5 Test Plan — RAG Generation

## Success Criteria (from RAG Contract)
- `POST /rag/query` endpoint is operational
- Answers are grounded in retrieved papers
- No hallucinated responses

---

## Pre-condition
At least 20 papers must be ingested before running Tests 3–5. Run `python ingest_arxiv.py` and confirm with `GET /papers`.

---

## Test 1: Endpoint exists and is reachable

**Command:**
```bash
curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is active learning?", "k": 3}'
```

**Pass:** HTTP 200
**Fail:** 404 (router not registered), 422 (schema wrong), 500 (crash)

---

## Test 2: Response shape is correct

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is active learning?", "k": 3}'
```

**Pass:** Response contains all three fields with non-empty values:
```json
{
  "question": "...",
  "answer": "...",
  "sources": [...]
}
```
**Fail:** Missing fields, answer is null/empty, or sources is missing

---

## Test 3: Answer is grounded in retrieved papers (not hallucinated)

**Steps:**
1. Send query and capture full response
2. Read each paper in `sources` (title + abstract)
3. Manually verify: every claim in the answer can be traced to at least one source

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "How is machine learning used in official statistics?", "k": 5}'
```

**Pass:** All answer content traceable to returned sources; LLM cites papers by number (e.g. [1], [2])
**Fail:** Answer introduces facts, names, or claims not present in any returned paper

---

## Test 4: Fallback when context is insufficient

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the best pizza topping?", "k": 5}'
```

**Pass:** Answer is exactly or closely: `"I don't have enough information to answer that based on the available papers."`
**Fail:** LLM answers using general knowledge not present in the sources

---

## Test 5: Sources are topically relevant

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the challenges of learning curves in ML?", "k": 3}'
```

**Pass:** All 3 sources have titles/abstracts related to ML or learning curves
**Fail:** Sources are clearly off-topic (e.g. returned a biology paper for an ML question)

---

## Test 6: `k` parameter controls number of sources

**Commands:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is active learning?", "k": 2}'

curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is active learning?", "k": 5}'
```

**Pass:** First response has 2 sources, second has 5
**Fail:** Source count doesn't match `k`

---

## Test 7: Error handling — OpenAI unavailable
Simulate by temporarily setting an invalid API key in `.env`, then restarting the container.

**Pass:** Returns HTTP 503 with `{ "error": "AI service temporarily unavailable" }` — not a raw Python traceback
**Fail:** Returns 500 with unhandled exception details

---

## Test 8: Error handling — empty DB result
Send a highly specific query unlikely to match anything.

**Command:**
```bash
curl -X POST http://localhost:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"question": "quantum entanglement in photonic crystal waveguides", "k": 5}'
```

**Pass:** Returns a graceful fallback response, not a 500 error
**Fail:** Crashes or returns unhandled exception

---

## Test 9: Automated test passes

**Command:**
```bash
pytest tests/test_rag.py -v
```

**Pass:** All tests in `test_rag.py` pass — at minimum response shape is verified without calling live OpenAI (mock the LLM call)
**Fail:** Any test fails or the file doesn't exist

---

## Test 10: Swagger UI reflects the new endpoint

**Steps:**
1. Open `http://localhost:8000/docs`
2. Confirm `POST /rag/query` appears with correct request/response schema

**Pass:** Endpoint visible with `RAGRequest` and `RAGResponse` schemas
**Fail:** Endpoint missing or schemas show as generic `object`

---

## Summary Checklist

| # | Test | Pass/Fail |
|---|------|-----------|
| 1 | Endpoint returns 200 | |
| 2 | Response shape correct | |
| 3 | Answer grounded in sources, with citations | |
| 4 | Off-topic query triggers exact fallback phrase | |
| 5 | Sources are topically relevant | |
| 6 | `k` controls source count | |
| 7 | OpenAI failure returns 503, not traceback | |
| 8 | Empty results handled gracefully | |
| 9 | Automated pytest passes | |
| 10 | Endpoint visible in Swagger UI | |

All 10 must pass for Day 5 to be considered complete.
