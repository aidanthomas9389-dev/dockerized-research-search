# Day 2 Plan — Vector Database Setup (pgvector)

## Goal
Enable vector storage in PostgreSQL so the app can store and query embeddings.

## Tasks

### 1. Enable pgvector extension
- Use `pgvector/pgvector:pg14` Docker image (includes extension pre-installed)
- Call `CREATE EXTENSION IF NOT EXISTS vector` at app startup
- Add `enable_pgvector()` to `app/db/database.py` and call it from `app/main.py`

### 2. Update SQLAlchemy Paper model
- Import `Vector` from `pgvector.sqlalchemy`
- Add `embedding = Column(Vector(1536))` to `app/models/paper.py`
- Dimension must match the embedding model (`text-embedding-3-small` = 1536)

### 3. Set up database session management
- Create `app/db/database.py` with:
  - `engine` (SQLAlchemy)
  - `SessionLocal`
  - `Base`
  - `get_db()` dependency for FastAPI
  - `enable_pgvector()`

### 4. Configure Docker Compose
- `db` service: `pgvector/pgvector:pg14` with env vars from `.env`
- `api` service: depends on `db`, uses `env_file: .env`
- Add `postgres_data` volume for persistence

### 5. Scaffold basic API endpoints
- `GET /health` — confirms the API is up
- `GET /papers` — returns all papers from DB
- `POST /papers` — creates a test paper

## Verification
- `docker compose up` starts both services without errors
- `GET /health` returns 200
- Postgres table `papers` has an `embedding` column of type `vector(1536)`
- Confirm with: `SELECT column_name, data_type FROM information_schema.columns WHERE table_name = 'papers';`
