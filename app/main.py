from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db.database import engine, Base, enable_pgvector
from app.api import papers
from app.api.search import router as search_router
from app.api.rag import router as rag_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(" Enabling pgvector")
    enable_pgvector()
    print(" Creating tables")
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Research Search API", lifespan=lifespan)
app.include_router(search_router)
app.include_router(rag_router)
app.include_router(papers.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
