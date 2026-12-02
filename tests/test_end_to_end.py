"""End-to-end integration tests across dataset, chunks, ChromaDB, Ollama, FastAPI, and UI client."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import chromadb
import httpx
from fastapi.testclient import TestClient
from pypdf import PdfReader

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

for p in (BACKEND_DIR, FRONTEND_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from api_client import APIConfig, BackendAPIError, MedicalRAGClient  # noqa: E402
from app.main import app  # noqa: E402
from app.services.generation import GenerationService  # noqa: E402
from app.services.retrieval import RetrievalService  # noqa: E402


def test_dataset_and_pdf_extraction() -> None:
    metadata_path = PROJECT_ROOT / "data" / "metadata" / "dataset_metadata.json"
    assert metadata_path.exists()
    records = json.loads(metadata_path.read_text(encoding="utf-8"))
    valid = [r for r in records if r.get("page_count", 0) > 0]
    assert len(valid) >= 10

    sample_pdf = PROJECT_ROOT / valid[0]["local_path"]
    assert sample_pdf.exists()
    reader = PdfReader(str(sample_pdf))
    assert len(reader.pages) == valid[0]["page_count"]
    extracted = " ".join((p.extract_text() or "") for p in reader.pages[:3])
    assert len(extracted.strip()) > 100


def test_chunks_and_chromadb_persistence() -> None:
    chunks_path = PROJECT_ROOT / "data" / "processed" / "chunks.json"
    assert chunks_path.exists()
    chunks = json.loads(chunks_path.read_text(encoding="utf-8"))
    assert len(chunks) > 100
    assert {"chunk_id", "text", "metadata"}.issubset(chunks[0].keys())
    assert "page_number" in chunks[0]["metadata"]

    vector_dir = BACKEND_DIR / "data" / "vector_store"
    config_path = vector_dir / "rag_config.json"
    assert config_path.exists()

    client = chromadb.PersistentClient(path=str(vector_dir))
    col = client.get_collection("medical_knowledge_base")
    assert col.count() == len(chunks)


def test_retrieval_and_ollama_generation_services() -> None:
    retrieval = RetrievalService(
        vector_store_dir=BACKEND_DIR / "data" / "vector_store",
        collection_name="medical_knowledge_base",
        embedding_model_name="sentence-transformers/all-MiniLM-L6-v2",
        min_similarity_score=0.25,
    )
    hits = retrieval.retrieve("What are the 4 steps to manage diabetes for life?", top_k=4)
    assert len(hits) >= 1
    assert any("diabetes" in h.document_name.lower() or "diabetes" in h.text.lower() for h in hits)

    off_topic = retrieval.retrieve("quantum chromodynamics quarks lattice gauge theory", top_k=3, min_similarity=0.45)
    assert off_topic == []

    gen = GenerationService(base_url="http://127.0.0.1:11434", model="qwen2.5:1.5b")
    assert gen.check_health() is True

    refusal = gen.generate("What is the pediatric amoxicillin dosage for an ear infection?", chunks=[])
    assert refusal.grounded is False
    assert "do not contain enough" in refusal.answer.lower()

    grounded = gen.generate("What are the 4 steps to manage diabetes?", chunks=hits)
    assert grounded.grounded is True
    assert len(grounded.answer) > 30


def test_frontend_api_client_against_fastapi(monkeypatch) -> None:
    from contextlib import nullcontext

    with TestClient(app) as tc:
        monkeypatch.setattr(MedicalRAGClient, "_http_client", lambda self, timeout: nullcontext(tc))
        api_client = MedicalRAGClient(APIConfig(base_url="http://testserver"))

        health = api_client.get_health()
        assert health["status"] == "healthy"
        assert health["indexed_chunks"] > 0

        res = api_client.ask_question("What are common symptoms of COPD?", top_k=3)
        assert res["grounded"] is True
        assert len(res["sources"]) >= 1
        assert res["sources"][0]["page_number"] is not None

        try:
            api_client.ask_question("  ", top_k=3)
            raise AssertionError("Expected BackendAPIError for blank question")
        except BackendAPIError as exc:
            assert exc.status_code == 422
