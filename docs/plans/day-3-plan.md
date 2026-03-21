# Day 3 Plan — Embeddings During Ingestion

## Goal
Papers fetched from arXiv are automatically embedded and stored with vector representations at ingest time.

## Tasks

### 1. Create `embed_text()` service function
- File: `app/services/embeddings.py`
- Calls OpenAI `text-embedding-3-small`
- Input: a string (title + abstract concatenated)
- Output: list of 1536 floats
- Uses `OPENAI_API_KEY` from environment

```python
def embed_text(text: str) -> list[float]:
    response = client.embeddings.create(model="text-embedding-3-small", input=text)
    return response.data[0].embedding
```

### 2. Update ingestion script
- File: `ingest_arxiv.py` (root-level)
- For each paper fetched from arXiv API:
  1. Concatenate `title + " " + abstract`
  2. Call `embed_text()` to get the embedding
  3. Store the embedding alongside paper metadata in the DB
- Batch requests to avoid OpenAI rate limits (e.g. pause between batches)

### 3. Validate ingestion end-to-end
- Run ingestion against a live DB
- Confirm rows in `papers` table have non-null `embedding` values

## Verification
```bash
# Run ingestion
python ingest_arxiv.py

# Check embeddings are stored (connect to DB)
SELECT id, title, embedding IS NOT NULL AS has_embedding FROM papers LIMIT 10;
```
- All rows should show `has_embedding = true`
