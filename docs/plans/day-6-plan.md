# Day 6 Plan — Evaluation & Improvements

## Goal
Improve answer quality and relevance through tuning and safeguards — not just functionality. Also close two open tech debt items from PROGRESS.md that are targeted at this day.

---

## Tech Debt (from PROGRESS.md — required this day)

### TD-1: Fix duplicate paper ingestion (HIGH)
Root-level `ingest_arxiv.py` (the primary ingest script) has two bugs that must be fixed together:

a. **No deduplication** — running the script twice with the same keyword inserts duplicate rows. Fix: query for existing title before inserting.
```python
existing = db.query(Paper).filter(Paper.title == paper["title"]).first()
if existing:
    continue
```

b. **No embedding generation** — the root-level script does not call `embed_text()`, so all papers it inserts have `embedding=NULL`. Fix: call `embed_text(title + " " + abstract)` and pass it to the `Paper` constructor. Reference: `app/ingestion/ingest_arxiv.py` already does this correctly.

**File:** `ingest_arxiv.py` (root level)

### TD-2: Filter null embeddings in semantic_search() (MEDIUM)
Papers with `embedding=NULL` should be excluded from retrieval. pgvector's `<->` operator behaves unpredictably with NULLs. Fix: one-line addition.

**File:** `app/services/retrieval.py`
**Change:** Add `.filter(Paper.embedding.isnot(None))` between `.query(Paper)` and `.order_by(...)`.

---

## Tasks

### 1. Apply tech debt fixes (see TD-1, TD-2 above)
Fix both items before running any evaluation. The null-embedding filter must be in place before retrieval quality testing is meaningful. Fix TD-2 first (smaller change, run existing tests immediately to confirm no regression). Then fix TD-1.

### 2. Write automated tests for both fixes
Two new tests in `tests/test_rag.py`:
- `test_semantic_search_skips_null_embeddings` — mock a DB returning one null-embedding paper and one real paper; assert only the real paper is returned
- `test_ingest_deduplication` — call `save_papers_to_db()` twice with same title; assert DB has only one row for that title

### 3. "I don't know" fallback — already complete (Day 5)
The exact fallback phrase is already in `app/services/llm.py::build_prompt()`. The empty-results short-circuit already exists in `app/api/rag.py`. `test_rag_empty_results_returns_fallback` already passes. **No code change needed.** Day 6 runs this as a regression test only (Test 8 in the test plan).

### 4. Tune retrieval (top-k)
Test the same research question with `k=3`, `k=5`, `k=10`. Evaluate whether more context improves answer quality or introduces noise.

**Acceptance criterion:** A specific k value is chosen with written rationale documented in `docs/days/day-6.md`. The chosen value becomes the new default.

### 5. Tune the prompt (optional experiment)
The current `build_prompt()` prompt is already grounded and includes citation instructions. If a clearly better prompt variant is found during k-tuning tests, update `llm.py` and document the diff. Otherwise, leave it unchanged and document that the current prompt was validated.

**Acceptance criterion:** `docs/days/day-6.md` records what was tried and what was kept, with the reason.

### 6. Test with 5 realistic queries
Run at least 5 diverse queries against the live system and manually assess grounding.

Example queries:
- "What are the limitations of active learning in data streams?"
- "How is machine learning used in official statistics?"
- "What is the DOME framework?"
- "Explain energy landscape methods for ML interpretability"
- "What is the best pasta recipe?" (off-topic — must trigger fallback)

**Acceptance criterion:** All non-off-topic answers have every claim traceable to a source abstract. The off-topic query produces the exact fallback phrase.

### 7. Document tuning decisions in `docs/days/day-6.md`
Record: chosen k, prompt variant, per-query assessment, and any bugs encountered.

---

## Error handling
No new endpoints are added today. Existing error handling in `rag.py` and `search.py` is unchanged.

---

## Files to create/modify

| File | Change |
|------|--------|
| `app/services/retrieval.py` | Add null-embedding filter (1 line) |
| `ingest_arxiv.py` (root) | Add deduplication + `embed_text()` call |
| `tests/test_rag.py` | Add 2 new unit tests |
| `docs/days/day-6.md` | Write retrospective and tuning results |
| `docs/PROGRESS.md` | Close TD-1 and TD-2, update Day 6 status |

---

## Verification
See `docs/plans/day-6-test-plan.md` for full pass/fail criteria (9 items).
