"""Application settings loaded from environment variables and persisted RAG config."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    """Runtime configuration for the Medical RAG FastAPI backend."""

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Medical RAG Assistant API"
    app_version: str = "1.0.0"
    environment: str = "development"
    log_level: str = "INFO"

    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:8501",
            "http://127.0.0.1:8501",
            "http://localhost:3000",
        ]
    )

    vector_store_dir: Path = BACKEND_DIR / "data" / "vector_store"
    chroma_collection_name: str = "medical_knowledge_base"
    embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2"

    top_k: int = Field(default=5, ge=1, le=20)
    min_similarity_score: float = Field(default=0.25, ge=0.0, le=1.0)

    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:1.5b"
    ollama_timeout_seconds: float = 180.0
    ollama_temperature: float = 0.1
    ollama_num_ctx: int = 3072

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            raw = value.strip()
            if raw.startswith("["):
                return json.loads(raw)
            return [item.strip() for item in raw.split(",") if item.strip()]
        return list(value)

    def load_exported_rag_config(self) -> dict[str, Any]:
        """Read exported pipeline config from vector_store/rag_config.json if present."""
        cfg_path = Path(self.vector_store_dir) / "rag_config.json"
        if cfg_path.exists():
            return json.loads(cfg_path.read_text(encoding="utf-8"))
        return {}


@lru_cache
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
