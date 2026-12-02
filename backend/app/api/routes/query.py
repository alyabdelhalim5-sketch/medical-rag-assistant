"""Health and RAG query API routes."""

from __future__ import annotations

import logging
import time

from fastapi import APIRouter, HTTPException, Request, status

from app.core.config import get_settings
from app.schemas.query import HealthResponse, QueryRequest, QueryResponse, SourceCitation
from app.services.generation import (
    MEDICAL_DISCLAIMER,
    GenerationService,
    OllamaUnavailableError,
)
from app.services.retrieval import RetrievalService

logger = logging.getLogger(__name__)

router = APIRouter()


def _get_services(request: Request) -> tuple[RetrievalService, GenerationService]:
    retrieval: RetrievalService | None = getattr(request.app.state, "retrieval_service", None)
    generation: GenerationService | None = getattr(request.app.state, "generation_service", None)
    if retrieval is None or generation is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="RAG services are not initialized.",
        )
    return retrieval, generation


@router.get("/health", response_model=HealthResponse, tags=["System"])
def health_check(request: Request) -> HealthResponse:
    """Report readiness of persisted ChromaDB, embedding model, and local Ollama."""
    settings = get_settings()
    retrieval: RetrievalService | None = getattr(request.app.state, "retrieval_service", None)
    generation: GenerationService | None = getattr(request.app.state, "generation_service", None)

    vector_ready = False
    indexed_chunks = 0
    if retrieval is not None:
        try:
            indexed_chunks = retrieval.count()
            vector_ready = indexed_chunks > 0
        except Exception as exc:
            logger.warning("Vector store health check failed: %s", exc)

    ollama_ok = generation.check_health() if generation is not None else False
    overall_status = "healthy" if (vector_ready and ollama_ok) else "degraded"

    return HealthResponse(
        status=overall_status,
        vector_store_ready=vector_ready,
        indexed_chunks=indexed_chunks,
        embedding_model=settings.embedding_model_name,
        ollama_reachable=ollama_ok,
        ollama_model=settings.ollama_model,
    )


@router.post("/query", response_model=QueryResponse, tags=["Medical RAG"])
def query_medical_assistant(payload: QueryRequest, request: Request) -> QueryResponse:
    """Retrieve relevant medical document chunks and generate a grounded answer."""
    started = time.perf_counter()
    settings = get_settings()
    retrieval, generation = _get_services(request)

    try:
        chunks = retrieval.retrieve(query=payload.question, top_k=payload.top_k)
        gen_result = generation.generate(
            question=payload.question,
            chunks=chunks,
            conversation_history=payload.conversation_history,
        )
    except OllamaUnavailableError as exc:
        logger.error("Ollama failure during /query: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Local LLM service unavailable: {exc}",
        ) from exc
    except Exception as exc:
        logger.exception("Unexpected error during /query")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process medical query: {exc}",
        ) from exc

    citations = [
        SourceCitation(
            document_name=c.document_name,
            document_title=c.document_title,
            source=c.source,
            source_url=c.source_url,
            page_number=c.page_number,
            category=c.category,
            similarity_score=c.similarity_score,
            excerpt=c.text[:350] + ("..." if len(c.text) > 350 else ""),
        )
        for c in chunks
    ]

    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
    return QueryResponse(
        question=payload.question,
        answer=gen_result.answer,
        sources=citations,
        grounded=gen_result.grounded,
        emergency_notice=gen_result.emergency_notice,
        disclaimer=MEDICAL_DISCLAIMER,
        model=settings.ollama_model,
        retrieval_count=len(citations),
        latency_ms=elapsed_ms,
    )
