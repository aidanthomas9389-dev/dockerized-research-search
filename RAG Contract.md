# Project: Retrieval-Augmented Generation (RAG) Research Assistant

## Business Purpose

Build a production-style Retrieval-Augmented Generation (RAG) system that allows users to ask natural-language questions and receive grounded, non-hallucinated answers based on real arXiv research papers.

A reviewer should be able to:

* Clone the repository

* Run docker compose up

* Query a FastAPI endpoint

* Receive answers generated from real research papers stored in PostgreSQL using vector search

  ## 7-Day Execution Plan

  ## Day 1 — RAG Architecture & System Design 

Goal: Clearly define what is being built and why.

### What I will complete

* Define end-to-end RAG flow:  
* Select embedding model (OpenAI or HuggingFace)  
* Decide vector storage strategy  
* Identify system components

  ### Deliverables

* Written RAG architecture  
* Clear component breakdown (API, DB, embeddings, LLM)

## Day 2 — Vector Database Setup (pgvector)

Goal: Enable vector storage in PostgreSQL.

### What I will complete

* Enable pgvector extension in Postgres  
* Update Paper SQLAlchemy model:  
* Run migrations or recreate database  
* Verify vector column exists and is usable

  ### Deliverables

* Updated SQLAlchemy models  
* PostgreSQL storing vector embeddings

  ## Day 3 — Embeddings During Ingestion

Goal: Papers are embedded automatically at ingest time.

### What I will complete

* Generate embeddings for:  
  * Paper title \+ abstract  
* Store embeddings in Postgres  
* Batch embedding calls to avoid rate limits  
* Validate ingestion script runs end-to-end

  ### Deliverables

* Updated ingest\_arxiv.py  
* Papers stored with non-null embeddings

  ## Day 4 — Semantic Retrieval (Vector Search)

Goal: Replace keyword search with meaning-based retrieval.

### What I will complete

* Implement /search/semantic endpoint  
* Embed incoming user queries  
* Run cosine similarity search using pgvector  
* Return top-k relevant papers

  ### Deliverables

* Fully working semantic search endpoint  
* No keyword matching required

  ## Day 5 — RAG Generation (LLM Integration)

Goal: Generate grounded answers using retrieved papers. 

### What I will complete

* Select LLM (OpenAI API or local model)  
* Build prompt template:  
  * System instructions  
  * Retrieved paper context  
  * User question  
* Implement /rag/query endpoint

  ### Deliverables

* RAG endpoint returning contextualized answers  
* Answers grounded in retrieved papers (no hallucination)

  ## Day 6 — Evaluation & Improvements

Goal: Improve quality, not just functionality.

### What I will complete

* Tune:  
  * Chunk size  
  * Top-k retrieval  
  * Prompt wording  
* Add safeguards:  
  * “I don’t know” fallback when context is insufficient  
* Test multiple realistic queries

  ### Deliverables

* Improved answer relevance and clarity  
* Written notes explaining tuning decisions

  ## Day 7 — Polish, Documentation & Demo

Goal: Make the project internship-ready.

### What I will complete

* Final README updates:  
  * Architecture  
  * Setup steps  
  * Example queries  
* Add:  
  * curl examples  
  * Swagger screenshots  
* Record demo video or screenshots

  ### Deliverables

* Complete RAG system  
* Portfolio-quality documentation

  ## Final Review Checklist

  ### Architecture & Design (Jan 22th)

* RAG flow clearly documented  
* Component responsibilities explained

  ### Vector Database (Jan 24th)

* pgvector enabled  
* Embeddings stored in PostgreSQL  
* Vector similarity search verified

  ### Ingestion (Jan 27th)

* Real arXiv papers ingested  
* Embeddings generated at ingest time  
* Database rows validated

  ### Semantic Search (Jan29th)

* /search/semantic endpoint exists  
* Results are meaning-based, not keyword-based

  ### RAG Generation (Jan 31st)

* /rag/query endpoint operational  
* Answers grounded in retrieved papers  
* No hallucinated responses

  ### Final Proof (Feb 3rd)

* Dockerized system runs cleanly  
* README fully explains setup and usage  
* Demo or screenshots available  
  

