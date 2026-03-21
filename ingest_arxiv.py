import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.paper import Paper
from app.services.embeddings import embed_text

ARXIV_API_URL = "http://export.arxiv.org/api/query"

def fetch_arxiv_papers(search_query="machine learning", max_results=5):
    """Fetch papers from arXiv using a keyword."""
    params = {
        "search_query": f"all:{search_query}",
        "start": 0,
        "max_results": max_results,
    }

    response = requests.get(ARXIV_API_URL, params=params)
    response.raise_for_status()

    root = ET.fromstring(response.content)
    papers = []

    for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
        title = entry.find("{http://www.w3.org/2005/Atom}title").text
        abstract = entry.find("{http://www.w3.org/2005/Atom}summary").text
        authors = ", ".join([
            author.find("{http://www.w3.org/2005/Atom}name").text
            for author in entry.findall("{http://www.w3.org/2005/Atom}author")
        ])
        published_str = entry.find("{http://www.w3.org/2005/Atom}published").text
        published = datetime.strptime(published_str, "%Y-%m-%dT%H:%M:%SZ")

        papers.append({
            "title": title.strip(),
            "abstract": abstract.strip(),
            "authors": authors,
            "published": published
        })

    return papers

def save_papers_to_db(papers):
    """Save a list of papers into the PostgreSQL database, skipping duplicates."""
    db: Session = SessionLocal()
    try:
        for paper in papers:
            existing = db.query(Paper).filter(Paper.title == paper["title"]).first()
            if existing:
                continue
            embedding = embed_text(paper["title"] + " " + paper["abstract"])
            db_paper = Paper(
                title=paper["title"],
                abstract=paper["abstract"],
                authors=paper["authors"],
                published=paper["published"],
                embedding=embedding,
            )
            db.add(db_paper)
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    import sys
    keyword = sys.argv[1] if len(sys.argv) > 1 else "machine learning"
    papers = fetch_arxiv_papers(search_query=keyword, max_results=5)
    save_papers_to_db(papers)
    print(f"Inserted {len(papers)} papers into the database for keyword '{keyword}'!")

