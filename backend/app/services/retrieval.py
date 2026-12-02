"""Semantic retrieval service backed by persisted ChromaDB and SentenceTransformers."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RetrievedChunk:
    """Single retrieved medical text chunk with citation metadata."""

    chunk_id: str
    text: str
    document_name: str
    document_title: str
    source: str
    source_url: str
    page_number: int | None
    category: str
    similarity_score: float


class VectorStoreNotFoundError(RuntimeError):
    """Raised when the persisted ChromaDB store or collection does not exist."""


class RetrievalService:
    """Loads the embedding model and persisted ChromaDB collection once at startup."""

    def __init__(
        self,
        vector_store_dir: Path,
        collection_name: str,
        embedding_model_name: str,
        min_similarity_score: float = 0.25,
    ) -> None:
        self.vector_store_dir = Path(vector_store_dir)
        self.collection_name = collection_name
        self.embedding_model_name = embedding_model_name
        self.min_similarity_score = min_similarity_score

        if not self.vector_store_dir.exists():
            raise VectorStoreNotFoundError(
                f"Persisted vector store directory not found: {self.vector_store_dir}. "
                "Run notebooks/rag_pipeline.ipynb first to build and persist ChromaDB."
            )

        logger.info("Loading embedding model: %s", self.embedding_model_name)
        self._embedder = SentenceTransformer(self.embedding_model_name)

        logger.info("Connecting to persisted ChromaDB at: %s", self.vector_store_dir)
        self._client = chromadb.PersistentClient(path=str(self.vector_store_dir))
        try:
            self._collection = self._client.get_collection(name=self.collection_name)
        except Exception as exc:
            raise VectorStoreNotFoundError(
                f"ChromaDB collection '{self.collection_name}' not found at {self.vector_store_dir}."
            ) from exc

        chunk_total = self._collection.count()
        if chunk_total == 0:
            raise VectorStoreNotFoundError(
                f"ChromaDB collection '{self.collection_name}' is empty (0 chunks)."
            )
        logger.info(
            "RetrievalService initialized (%d indexed chunks in '%s')",
            chunk_total,
            self.collection_name,
        )

    def count(self) -> int:
        """Return number of indexed chunks in ChromaDB."""
        return int(self._collection.count())

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float | None = None,
    ) -> list[RetrievedChunk]:
        """Embed the query and return relevant chunks sorted by similarity."""
        threshold = self.min_similarity_score if min_similarity is None else min_similarity
        query_embedding = self._embedder.encode(
            [query],
            normalize_embeddings=True,
        )[0].tolist()

        results: dict[str, Any] = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        ids = (results.get("ids") or [[]])[0]
        docs = (results.get("documents") or [[]])[0]
        metas = (results.get("metadatas") or [[]])[0]
        distances = (results.get("distances") or [[]])[0]

        retrieved: list[RetrievedChunk] = []
        for chunk_id, doc_text, meta, dist in zip(ids, docs, metas, distances):
            # ChromaDB cosine distance is (1 - cosine_similarity).
            similarity = round(max(0.0, min(1.0, 1.0 - float(dist))), 4)
            if similarity < threshold:
                continue

            meta = meta or {}
            raw_page = meta.get("page_number")
            page_number = int(raw_page) if raw_page is not None else None

            retrieved.append(
                RetrievedChunk(
                    chunk_id=str(chunk_id),
                    text=str(doc_text),
                    document_name=str(meta.get("document_name", "unknown")),
                    document_title=str(meta.get("document_title", meta.get("document_name", "Unknown Document"))),
                    source=str(meta.get("source", "Public Health Reference")),
                    source_url=str(meta.get("source_url", "")),
                    page_number=page_number,
                    category=str(meta.get("category", "")),
                    similarity_score=similarity,
                )
            )

        return retrieved
