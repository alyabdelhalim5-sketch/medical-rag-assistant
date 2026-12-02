"""FastAPI entry point for the Medical RAG Assistant backend."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.query import router as query_router
from app.core.config import get_settings
from app.services.generation import GenerationService
from app.services.retrieval import RetrievalService
from app.utils.logging_config import setup_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize embedding model, persisted ChromaDB, and Ollama client once at startup."""
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("Starting %s v%s (%s)", settings.app_name, settings.app_version, settings.environment)

    app.state.retrieval_service = RetrievalService(
        vector_store_dir=settings.vector_store_dir,
        collection_name=settings.chroma_collection_name,
        embedding_model_name=settings.embedding_model_name,
        min_similarity_score=settings.min_similarity_score,
    )
    app.state.generation_service = GenerationService(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout_seconds,
        temperature=settings.ollama_temperature,
        num_ctx=settings.ollama_num_ctx,
    )

    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    """FastAPI application factory."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Educational Medical Document RAG Assistant backed by ChromaDB, "
            "SentenceTransformers, and local Ollama."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(query_router)
    return app


app = create_app()
