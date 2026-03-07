# Day 2 — Vector Database Setup (pgvector)

## Status
Done | Branch: `main` (day-2 commits)

## Summary

Enabled pgvector in PostgreSQL and updated the data model to support vector embeddings.

- Enabled the `vector` extension in Postgres via `enable_pgvector()` in `app/db/database.py`
- Updated `app/models/paper.py` to add `embedding = Column(Vector(1536))`
- Scaffolded FastAPI app with `/health` and `/papers` endpoints
- Configured Docker Compose with `api` and `db` services
- Verified vector column exists and DB starts cleanly

## Troubleshooting

No blocking issues. DB startup timing was handled with a `sleep 10` in the `api` container command — fragile but functional for now.

## Retrospective

- `pgvector/pgvector:pg14` Docker image is the easiest way to get pgvector running — no manual extension compilation needed
- The `sleep 10` startup hack works locally but is not production-safe; `depends_on` with a health check would be more robust
- `Vector(1536)` dimension must match the embedding model — locking this in early prevents schema migration pain later
