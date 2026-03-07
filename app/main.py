from fastapi import FastAPI

from app.db.database import engine, Base, enable_pgvector
from app.models.paper import Paper
from app.api import papers
from app.api.search import router as search_router


app = FastAPI(title="Research Search API")
app.include_router(search_router)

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
