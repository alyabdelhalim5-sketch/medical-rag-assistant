"""Grounded answer generation service backed by local Ollama."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass

import httpx

from app.schemas.query import ConversationMessage
from app.services.retrieval import RetrievedChunk

logger = logging.getLogger(__name__)

MEDICAL_DISCLAIMER = (
    "Educational Use Only: This response summarizes information from the indexed public-health "
    "documents and is not a medical diagnosis, prescription, or substitute for professional medical "
    "advice. Always consult a qualified healthcare professional for personal medical concerns. "
    "Retrieved documents may not cover every medical situation."
)

EMERGENCY_NOTICE = (
    "URGENT MEDICAL WARNING: Your question mentions potential emergency symptoms. "
    "If you or someone nearby is experiencing chest pain, severe difficulty breathing, choking, "
    "uncontrolled bleeding, sudden weakness/numbness, or loss of consciousness, call local "
    "emergency services (such as 911 or your local emergency number) immediately."
)

EMERGENCY_PATTERNS = re.compile(
    r"\b("
    r"chest pain|heart attack|stroke|can't breathe|cannot breathe|difficulty breathing|"
    r"trouble breathing|not breathing|choking|severe bleeding|uncontrolled bleeding|"
    r"unconscious|passed out|seizure|anaphylaxis|suicidal|overdose"
    r")\b",
    re.IGNORECASE,
)

INSUFFICIENT_CONTEXT_ANSWER = (
    "The available medical documents in this knowledge base do not contain enough relevant "
    "information to answer your question accurately. Please consult a qualified healthcare "
    "professional or refer to official medical guidance for personalized advice."
)

SYSTEM_PROMPT = """You are an educational Medical Document Assistant. You are NOT a doctor.

STRICT SAFETY & GROUNDING RULES:
1. Ground EVERY medical statement ONLY in the numbered Context Excerpts provided below.
2. Prioritize the provided context completely over any outside or pretrained knowledge.
3. NEVER diagnose a condition, prescribe medications, or recommend personalized dosages.
4. NEVER fabricate facts, statistics, numbers, or document citations.
5. If the Context Excerpts do not contain enough information to answer the question, respond clearly that the provided documents do not contain enough information to answer that question.
6. Include inline citations using the actual document title and page number from the Context Excerpts (for example: [4 Steps to Manage Your Diabetes for Life, p. 7]). Never write the literal placeholder "[Document Title, p. X]".
7. Encourage consulting a qualified healthcare professional for personal medical decisions.
8. Keep the answer clear, accurate, and easy for a general reader to understand."""


class OllamaUnavailableError(RuntimeError):
    """Raised when local Ollama service cannot be reached or returns an error."""


@dataclass(frozen=True)
class GenerationResult:
    """Generated answer plus grounding/safety metadata."""

    answer: str
    grounded: bool
    emergency_notice: str | None


def detect_emergency_symptoms(question: str) -> str | None:
    """Return an emergency warning banner if urgent symptoms appear in the query."""
    if EMERGENCY_PATTERNS.search(question):
        return EMERGENCY_NOTICE
    return None


def build_context_block(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks with document title, source, and page metadata."""
    blocks: list[str] = []
    for idx, chunk in enumerate(chunks, start=1):
        page_label = f"p. {chunk.page_number}" if chunk.page_number is not None else "p. N/A"
        blocks.append(
            f"Excerpt {idx} | Title: \"{chunk.document_title}\" | File: {chunk.document_name} | "
            f"{page_label} | Source: {chunk.source}\n{chunk.text}"
        )
    return "\n\n---\n\n".join(blocks)


class GenerationService:
    """Interfaces with the local Ollama server to produce grounded medical answers."""

    def __init__(
        self,
        base_url: str,
        model: str,
        timeout_seconds: float = 120.0,
        temperature: float = 0.1,
        num_ctx: int = 4096,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.temperature = temperature
        self.num_ctx = num_ctx

    def check_health(self) -> bool:
        """Check whether Ollama is reachable and the configured model is available."""
        try:
            with httpx.Client(timeout=5.0) as client:
                resp = client.get(f"{self.base_url}/api/tags")
                resp.raise_for_status()
                models = [m.get("name", "") for m in resp.json().get("models", [])]
                if not models:
                    return False
                return any(
                    m == self.model or m.startswith(f"{self.model}:") or self.model.startswith(m)
                    for m in models
                )
        except Exception as exc:
            logger.warning("Ollama health check failed: %s", exc)
            return False

    def generate(
        self,
        question: str,
        chunks: list[RetrievedChunk],
        conversation_history: list[ConversationMessage] | None = None,
    ) -> GenerationResult:
        """Generate a grounded answer from retrieved chunks using Ollama."""
        emergency_notice = detect_emergency_symptoms(question)

        if not chunks:
            return GenerationResult(
                answer=INSUFFICIENT_CONTEXT_ANSWER,
                grounded=False,
                emergency_notice=emergency_notice,
            )

        context_block = build_context_block(chunks)
        messages: list[dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]

        if conversation_history:
            for turn in conversation_history[-4:]:
                messages.append({"role": turn.role, "content": turn.content[:600]})

        user_prompt = (
            f"Context Excerpts:\n{context_block}\n\n"
            f"User Question: {question}\n\n"
            "Instructions: Answer using ONLY the Context Excerpts above. "
            "Cite the exact document title and page number shown in each excerpt (e.g., [Your Guide to a Healthy Heart, p. 15]). "
            "If the excerpts do not answer the question, explicitly state that the provided documents do not contain that information."
        )
        messages.append({"role": "user", "content": user_prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.temperature,
                "num_ctx": self.num_ctx,
                "num_predict": 400,
            },
        }

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                resp = client.post(f"{self.base_url}/api/chat", json=payload)
                resp.raise_for_status()
                data = resp.json()
        except httpx.RequestError as exc:
            raise OllamaUnavailableError(
                f"Cannot connect to local Ollama at {self.base_url}: {exc}"
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise OllamaUnavailableError(
                f"Ollama returned HTTP {exc.response.status_code}: {exc.response.text}"
            ) from exc

        answer_text = (data.get("message") or {}).get("content", "").strip()
        if not answer_text:
            raise OllamaUnavailableError("Ollama returned an empty response.")

        refusal_markers = (
            "do not contain",
            "does not contain",
            "not enough information",
            "no information in the provided",
            "not mentioned in the provided",
            "not covered in the provided",
        )
        lower_ans = answer_text.lower()
        first_sentence = lower_ans.split(".")[0]
        is_refusal = (
            len(answer_text) < 280 and any(marker in lower_ans for marker in refusal_markers)
        ) or any(marker in first_sentence for marker in refusal_markers)

        return GenerationResult(
            answer=answer_text,
            grounded=not is_refusal,
            emergency_notice=emergency_notice,
        )
