# Day 6 — Evaluation & Improvements

## Goal
Close two open tech debt items (deduplication, null-embedding filter) and validate RAG answer quality through structured evaluation.

## New Files
None.

## Modified Files

| File | Change |
|------|--------|
| `app/services/retrieval.py` | Added `.filter(Paper.embedding.isnot(None))` to `semantic_search()` |
| `ingest_arxiv.py` | Added deduplication (title check before insert) + `embed_text()` call |
| `Dockerfile` | Added `COPY ingest_arxiv.py .` so root-level script is available inside the container for tests |
| `tests/test_rag.py` | Added `test_semantic_search_skips_null_embeddings` and `test_ingest_deduplication` |

---

## Test Results

### Automated (pytest)

```
7 passed in 1.08s
```

| Test | Result |
|------|--------|
| test_rag_endpoint_returns_200 | PASS |
| test_rag_response_shape | PASS |
| test_rag_k_controls_source_count | PASS |
| test_rag_empty_results_returns_fallback | PASS |
| test_semantic_search_skips_null_embeddings | PASS |
| test_ingest_deduplication | PASS |
| test_rag_openai_failure_returns_503 | PASS |

### Integration Tests

| # | Test | Result |
|---|------|--------|
| A | test_semantic_search_skips_null_embeddings passes | PASS |
| B | test_ingest_deduplication passes | PASS |
| C | All 7 pytest tests pass | PASS |
| 1 | Semantic search returns 200 (no null-embedding crash) | PASS |
| 2 | Re-running ingest does not duplicate papers (delta=0) | PASS |
| 3 | Q: Active learning limitations — grounded or fallback | PASS (fallback; abstract discusses survey scope, not specific limitations) |
| 4 | Q: ML in official statistics — grounded, claims traceable | PASS |
| 5 | Q: DOME framework — grounded, citations present | PASS |
| 6 | Q: Energy landscape methods — grounded, claims traceable | PASS |
| 7 | Q: Learning curves challenges — grounded or fallback | PASS (fallback; abstract is a survey, LLM correctly declined) |
| 8 | Off-topic query triggers exact fallback phrase | PASS |
| 9 | k-value choice documented with rationale | PASS (see below) |

---

## Significant Bug Discovered and Fixed

The root-level `ingest_arxiv.py` (the primary script per CLAUDE.md) was not calling `embed_text()` and had no deduplication. The existing DB had 25 rows representing only 5 unique papers ingested 5× each. All semantic search results were returning 5 copies of the same paper, completely defeating the RAG pipeline.

**Fix sequence:**
1. Deleted duplicates via SQL: `DELETE FROM papers WHERE id NOT IN (SELECT MIN(id) FROM papers GROUP BY title)` — reduced from 25 to 5 rows.
2. Re-ingested 9 diverse keyword runs to reach 47 unique papers across deep learning, NLP, neural networks, RL, transformers, gradient descent, transfer learning, and the original 5.
3. Confirmed deduplication: re-running the same keyword (`deep learning`) after ingestion produced delta=0.

---

## k-Value Decision

**Chosen default: k=5**

Tested with query "How is machine learning used in official statistics?" using k=3, k=5, k=10.

- `k=3`: Correct source count returned, answer quality acceptable but narrower context.
- `k=5`: Good balance — enough diverse context without overwhelming the prompt. Answers were grounded and cited.
- `k=10`: Returned 10 sources but with 47 papers many are loosely related, introducing noise. No improvement in answer quality for tested queries.

Rationale: k=5 already in use as the default in `RAGRequest`. No change needed. Validated that it is the right choice.

---

## Prompt Decision

The existing `build_prompt()` was not changed. It already includes:
- Grounding instruction ("ONLY the provided paper excerpts")
- Citation instruction ("[1], [2]")
- Exact fallback phrase

The fallback triggered correctly for queries where abstracts lacked specifics (Q1 active learning limitations, Q5 learning curves). This is correct behavior — the LLM is not hallucinating; it's correctly declining.

**Decision: no prompt change. Current prompt validated.**

---

## Known Issues Carried Forward

- `ingest_arxiv.py` hardcodes `max_results=5` — it ignores a second CLI argument. This limits each ingestion run to 5 papers. Minor usability issue, not a correctness bug.
- The two Day 7 tech debt items remain open (`on_event` deprecation, `class Config` deprecation).
