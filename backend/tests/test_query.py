"""FastAPI endpoint tests for /health and /query."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def test_health_endpoint(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["vector_store_ready"] is True
    assert body["indexed_chunks"] > 0
    assert body["embedding_model"] == "sentence-transformers/all-MiniLM-L6-v2"
    assert body["ollama_reachable"] is True
    assert body["status"] == "healthy"


def test_successful_query_returns_grounded_answer_and_citations(client: TestClient) -> None:
    payload = {
        "question": "What is the DASH eating plan and how does it help lower blood pressure?",
        "top_k": 4,
    }
    response = client.post("/query", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["question"] == payload["question"]
    assert len(body["answer"]) > 30
    assert body["grounded"] is True
    assert body["retrieval_count"] >= 1
    assert len(body["sources"]) >= 1
    first_source = body["sources"][0]
    assert first_source["document_name"].endswith(".pdf")
    assert first_source["page_number"] is not None
    assert 0.0 <= first_source["similarity_score"] <= 1.0
    assert "educational" in body["disclaimer"].lower()


def test_emergency_symptom_query_includes_emergency_notice(client: TestClient) -> None:
    payload = {
        "question": "Someone has sudden chest pain and difficulty breathing, what should we do?",
        "top_k": 3,
    }
    response = client.post("/query", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["emergency_notice"] is not None
    assert "911" in body["emergency_notice"] or "emergency" in body["emergency_notice"].lower()


@pytest.mark.parametrize(
    "invalid_payload",
    [
        {},
        {"question": ""},
        {"question": "   "},
        {"question": "ab"},
        {"question": "What is asthma?", "top_k": 0},
        {"question": "What is asthma?", "top_k": 50},
    ],
)
def test_invalid_query_returns_422(client: TestClient, invalid_payload: dict) -> None:
    response = client.post("/query", json=invalid_payload)
    assert response.status_code == 422
