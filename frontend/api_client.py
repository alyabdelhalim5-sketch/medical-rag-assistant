"""HTTP client communicating exclusively with the FastAPI Medical RAG backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()


class BackendAPIError(RuntimeError):
    """User-friendly exception raised when the FastAPI backend returns an error."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass(frozen=True)
class APIConfig:
    """Configuration for connecting to FastAPI."""

    base_url: str
    timeout_seconds: float = 120.0

    @classmethod
    def from_env(cls) -> "APIConfig":
        url = os.getenv("BACKEND_API_URL", "http://127.0.0.1:8000").rstrip("/")
        timeout = float(os.getenv("API_TIMEOUT_SECONDS", "120"))
        return cls(base_url=url, timeout_seconds=timeout)


class MedicalRAGClient:
    """Client wrapper for FastAPI /health and /query endpoints."""

    def __init__(self, config: APIConfig | None = None) -> None:
        self.config = config or APIConfig.from_env()

    def _http_client(self, timeout: float) -> httpx.Client:
        return httpx.Client(timeout=timeout)

    def get_health(self) -> dict[str, Any]:
        """Fetch service health status from GET /health."""
        try:
            with self._http_client(timeout=5.0) as client:
                resp = client.get(f"{self.config.base_url}/health")
                resp.raise_for_status()
                return resp.json()
        except httpx.RequestError as exc:
            raise BackendAPIError(
                f"Unable to reach backend at {self.config.base_url}. Ensure FastAPI is running."
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise BackendAPIError(
                f"Backend health check returned HTTP {exc.response.status_code}.",
                status_code=exc.response.status_code,
            ) from exc

    def ask_question(
        self,
        question: str,
        top_k: int = 5,
        conversation_history: list[dict[str, str]] | None = None,
    ) -> dict[str, Any]:
        """Submit a question to POST /query and return the JSON response."""
        payload = {
            "question": question,
            "top_k": top_k,
            "conversation_history": conversation_history or [],
        }
        try:
            with self._http_client(timeout=self.config.timeout_seconds) as client:
                resp = client.post(f"{self.config.base_url}/query", json=payload)
                if resp.status_code == 422:
                    detail = resp.json().get("detail", "Invalid question format.")
                    raise BackendAPIError(f"Validation error: {detail}", status_code=422)
                if resp.status_code == 503:
                    detail = resp.json().get("detail", "Local LLM or vector store unavailable.")
                    raise BackendAPIError(detail, status_code=503)
                resp.raise_for_status()
                return resp.json()
        except BackendAPIError:
            raise
        except httpx.TimeoutException as exc:
            raise BackendAPIError(
                "The medical assistant took too long to respond. Try a simpler question or lower Top-K."
            ) from exc
        except httpx.RequestError as exc:
            raise BackendAPIError(
                f"Connection to FastAPI backend ({self.config.base_url}) failed: {exc}"
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise BackendAPIError(
                f"Backend returned HTTP {exc.response.status_code}.",
                status_code=exc.response.status_code,
            ) from exc
