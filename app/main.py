from fastapi import FastAPI

from app.db.database import engine, Base, enable_pgvector
from app.models.paper import Paper
from app.api import papers

app = FastAPI(title="Research Search API")

@app.on_event("startup")
def startup():
    print(" Enabling pgvector")
    enable_pgvector()
    print(" Creating tables")
    Base.metadata.create_all(bind=engine)

app.include_router(papers.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Testing for github
#Testing for git commit
