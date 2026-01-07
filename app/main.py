from fastapi import FastAPI
from app.api import papers

app = FastAPI(title="Research Search API")

app.include_router(papers.router)

@app.get("/health")
def health_check():
    return {"status": "ok"}



