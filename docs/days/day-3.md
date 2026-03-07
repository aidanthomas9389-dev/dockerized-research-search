# Day 3 — Embeddings During Ingestion

## Status
Done | Branch: `day-3-embeddings`

## Summary

Wired OpenAI embeddings into the ingestion pipeline so papers are stored with vector representations.

- Updated `ingest_arxiv.py` to call OpenAI `text-embedding-3-small` on `title + abstract` for each paper
- Stored the resulting 1536-dimension vector in the `embedding` column
- Added `app/services/embeddings.py` with `embed_text()` helper wrapping the OpenAI embeddings API
- Batched embedding calls to avoid rate limits
- Validated end-to-end: papers ingested with non-null embeddings in Postgres

## Troubleshooting

No blocking issues during ingestion. OpenAI rate limits were mitigated by batching calls.

## Retrospective

- Embedding at ingest time (rather than at query time for stored docs) is the right pattern — keeps search latency low
- `text-embedding-3-small` is cheap and fast; 1536 dimensions gives good semantic quality
- Keeping `embed_text()` as a standalone service function makes it reusable for query-time embedding in Day 4
