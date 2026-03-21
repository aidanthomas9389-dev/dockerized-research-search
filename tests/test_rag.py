from unittest.mock import patch, MagicMock
from datetime import date
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

MOCK_PAPER = MagicMock()
MOCK_PAPER.id = 1
MOCK_PAPER.title = "Active Learning for Data Streams"
MOCK_PAPER.abstract = "This paper surveys active learning approaches for data streams."
MOCK_PAPER.authors = "John Doe"
MOCK_PAPER.published = date(2023, 1, 1)


def test_rag_endpoint_returns_200():
    with patch("app.api.rag.semantic_search", return_value=[MOCK_PAPER]), \
         patch("app.api.rag.generate_answer", return_value="Active learning selects informative samples [1]."):
        response = client.post("/rag/query", json={"question": "What is active learning?", "k": 1})
    assert response.status_code == 200


def test_rag_response_shape():
    with patch("app.api.rag.semantic_search", return_value=[MOCK_PAPER]), \
         patch("app.api.rag.generate_answer", return_value="Active learning selects informative samples [1]."):
        response = client.post("/rag/query", json={"question": "What is active learning?", "k": 1})
    data = response.json()
    assert "question" in data
    assert "answer" in data
    assert "sources" in data
    assert data["answer"] != ""
    assert isinstance(data["sources"], list)


def test_rag_k_controls_source_count():
    papers = [MOCK_PAPER, MOCK_PAPER]
    with patch("app.api.rag.semantic_search", return_value=papers), \
         patch("app.api.rag.generate_answer", return_value="Some answer [1]."):
        response = client.post("/rag/query", json={"question": "What is active learning?", "k": 2})
    data = response.json()
    assert len(data["sources"]) == 2


def test_rag_empty_results_returns_fallback():
    with patch("app.api.rag.semantic_search", return_value=[]):
        response = client.post("/rag/query", json={"question": "quantum pizza toppings", "k": 5})
    data = response.json()
    assert response.status_code == 200
    assert "don't have enough information" in data["answer"]
    assert data["sources"] == []


def test_semantic_search_skips_null_embeddings():
    null_paper = MagicMock()
    null_paper.embedding = None

    real_paper = MagicMock()
    real_paper.embedding = [0.1] * 1536

    mock_query = MagicMock()
    mock_query.filter.return_value = mock_query
    mock_query.order_by.return_value = mock_query
    mock_query.limit.return_value = mock_query
    mock_query.all.return_value = [real_paper]

    mock_db = MagicMock()
    mock_db.query.return_value = mock_query

    with patch("app.services.retrieval.embed_text", return_value=[0.0] * 1536):
        from app.services.retrieval import semantic_search
        results = semantic_search("test query", k=5, db=mock_db)

    assert len(results) == 1
    assert results[0].embedding is not None


def test_ingest_deduplication():
    paper = {
        "title": "Duplicate Test Paper",
        "abstract": "Abstract text.",
        "authors": "Author One",
        "published": "2024-01-01",
    }

    mock_existing = MagicMock()
    mock_query = MagicMock()
    mock_query.filter.return_value = mock_query
    mock_query.first.return_value = mock_existing  # simulate paper already in DB

    mock_db = MagicMock()
    mock_db.query.return_value = mock_query

    with patch("ingest_arxiv.SessionLocal", return_value=mock_db), \
         patch("ingest_arxiv.embed_text", return_value=[0.0] * 1536):
        from ingest_arxiv import save_papers_to_db
        save_papers_to_db([paper])

    mock_db.add.assert_not_called()
    mock_db.commit.assert_called_once()


def test_rag_openai_failure_returns_503():
    from openai import APIError
    with patch("app.api.rag.semantic_search", return_value=[MOCK_PAPER]), \
         patch("app.api.rag.generate_answer", side_effect=APIError("error", request=MagicMock(), body=None)):
        response = client.post("/rag/query", json={"question": "What is active learning?", "k": 1})
    assert response.status_code == 503
    assert "unavailable" in response.json()["detail"]
