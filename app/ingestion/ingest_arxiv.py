dimport requests
from datetime import datetime
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.models.paper import Paper

ARXIV_API_URL = "http://export.arxiv.org/api/query"


def fetch_arxiv_papers(search_query="machine learning", max_results=5):
    params = {
        "search_query": f"all:{search_query}",
        "start": 0,
        "max_results": max_results,
    }

    response = requests.get(ARXIV_API_URL, params=params)
    response.raise_for_status()
    return response.text


def parse_arxiv_response(raw_xml):
    import feedparser
    feed = feedparser.parse(raw_xml)
    papers = []

    for entry in feed.entries:
        papers.append(
            {
                "title": entry.title,
                "abstract": entry.summary,
                "authors": ", ".join(author.name for author in entry.authors),
                "published_date": datetime.strptime(entry.published, "%Y-%m-%dT%H:%M:%SZ"),
            }
        )

    return papers


def store_papers(papers):
    db: Session = SessionLocal()

    try:
        for paper in papers:
            db_paper = Paper(
                title=paper["title"],
                abstract=paper["abstract"],
                authors=paper["authors"],
                published_date=paper["published_date"],
            )
            db.add(db_paper)

        db.commit()
        print(f"Inserted {len(papers)} papers into database")

    finally:
        db.close()


def main():
    raw_xml = fetch_arxiv_papers()
    papers = parse_arxiv_response(raw_xml)
    store_papers(papers)


if __name__ == "__main__":
    main()

