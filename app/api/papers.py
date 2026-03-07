from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date

from app.db.database import get_db
from app.models.paper import Paper
from app.schemas import PaperResponse

router = APIRouter()

@router.get("/papers", response_model=list[PaperResponse])
def get_papers(db: Session = Depends(get_db)):
    """Return all papers in the database."""
    return db.query(Paper).all()

@router.post("/papers", response_model=PaperResponse)
def create_paper(db: Session = Depends(get_db)):
    """Create a test paper manually via API."""
    paper = Paper(
        title="API Created Paper",
        abstract="Created through FastAPI",
        authors="FastAPI User",
        published=date.today()
    )
    db.add(paper)
    db.commit()
    db.refresh(paper)
    return paper

@router.get("/search", response_model=list[PaperResponse])
def search_papers(q: str, db: Session = Depends(get_db)):
    """Search papers in the database by title or abstract."""
    results = db.query(Paper).filter(
        (Paper.title.ilike(f"%{q}%")) |
        (Paper.abstract.ilike(f"%{q}%"))
    ).all()
    return results
