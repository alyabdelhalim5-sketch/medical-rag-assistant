"""Request and response Pydantic models for the Medical RAG API."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class ConversationMessage(BaseModel):
    """Single historical turn passed from the chat UI."""

    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=4000)


class QueryRequest(BaseModel):
    """Incoming medical question payload."""

    question: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="User's medical information question.",
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=15,
        description="Maximum number of document chunks to retrieve.",
    )
    conversation_history: list[ConversationMessage] = Field(
        default_factory=list,
        max_length=10,
        description="Optional recent conversation turns for continuity.",
    )

    @field_validator("question")
    @classmethod
    def validate_non_blank_question(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 3:
            raise ValueError("Question must contain at least 3 non-whitespace characters.")
        return cleaned


class SourceCitation(BaseModel):
    """Citation referencing an original medical document and page number."""

    document_name: str
    document_title: str
    source: str
    source_url: str = ""
    page_number: int | None = None
    category: str = ""
    similarity_score: float = Field(..., ge=0.0, le=1.0)
    excerpt: str


class QueryResponse(BaseModel):
    """Grounded RAG answer with citations and medical safety disclaimer."""

    question: str
    answer: str
    sources: list[SourceCitation]
    grounded: bool
    emergency_notice: str | None = None
    disclaimer: str
    model: str
    retrieval_count: int
    latency_ms: float


class HealthResponse(BaseModel):
    """Service readiness and dependency status."""

    status: str
    vector_store_ready: bool
    indexed_chunks: int
    embedding_model: str
    ollama_reachable: bool
    ollama_model: str
