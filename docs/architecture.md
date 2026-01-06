Architecture Overview

Project Goal
Build a Dockerized research search backend that allows users to search real arXiv papers
through a FastAPI API backed by a PostgreSQL database.

Core Technologies
- FastAPI for the API layer
- PostgreSQL for persistent storage
- Docker and Docker Compose for containerization
- Python for ingestion and backend logic

System Components
API Service
- Built with FastAPI
- Exposes endpoints for health checks, paper retrieval, and search
- Communicates with PostgreSQL for data access

Database
- PostgreSQL stores paper metadata
- Tables include paper title, abstract, authors, and publication date

Ingestion Pipeline
- Python script that fetches metadata from the arXiv API
- Inserts parsed metadata into PostgreSQL

Data Flow
1. Ingestion script fetches paper metadata from arXiv
2. Metadata is stored in PostgreSQL
3. FastAPI reads from PostgreSQL
4. Users query the search endpoint

Future Enhancements
- Semantic search with embeddings
- RAG-based question answering
- Full-text search indexing

