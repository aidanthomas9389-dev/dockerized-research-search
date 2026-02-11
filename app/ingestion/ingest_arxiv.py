import os
import time
import requests
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from openai import OpenAI

from app.db.database import SessionLocal
from app.models.paper import Paper

ARXIV_API_URL = "http://export.arxiv.org/api/query"

# OpenAI setup
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
EMBEDDING_MODEL = "text-embedding-3-small"
BATCH_SIZE = 2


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
                "published_date": datetime.strptime(
                    entry.published, "%Y-%m-%dT%H:%M:%SZ"
                ),
                # text we will embed
                "embed_text": f"{entry.title}\n\n{entry.summary}",
            }
        )

    return papers


def generate_embeddings(texts: List[str]) -> List[List[float]]:
    """
    Generate embeddings in batches to avoid rate limits.
    """
    embeddings = []

    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i : i + BATCH_SIZE]

        response = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=batch,
        )

        embeddings.extend([item.embedding for item in response.data])
        time.sleep(0.5)  # be nice to the API

    return embeddings


def store_papers(papers):
    db: Session = SessionLocal()

    try:
        texts_to_embed = [p["embed_text"] for p in papers]
        print(f"Generating embeddings for {len(texts_to_embed)} papers...")

        embeddings = generate_embeddings(texts_to_embed)

        for paper, embedding in zip(papers, embeddings):
            db_paper = Paper(
                title=paper["title"],
                abstract=paper["abstract"],
                authors=paper["authors"],
                published=paper["published_date"],
                embedding=embedding,  #  Day 3 addition
            )
            db.add(db_paper)

        db.commit()
        print(f"Inserted {len(papers)} papers with embeddings")

    except Exception as e:
        db.rollback()
        raise e

    finally:
        db.close()


def main():
    raw_xml = fetch_arxiv_papers()
    papers = parse_arxiv_response(raw_xml)
    store_papers(papers)


if __name__ == "__main__":
    main()

#Testing for day4 pull request
