import hashlib
import math
from abc import ABC, abstractmethod
from datetime import UTC, datetime

from google import genai
from google.genai import types

from support_rag.core.config import Settings
from support_rag.core.exceptions import EmbeddingError
from support_rag.models import Ticket


def build_ticket_text(title: str, description: str) -> str:
    """Text that represents a ticket in vector space; the resolution is deliberately excluded."""
    return f"Title: {title}\nDescription: {description}"


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def l2_normalize(vector: list[float]) -> list[float]:
    # Truncated (MRL) Gemini embeddings are not unit length.
    norm = math.sqrt(sum(x * x for x in vector))
    return [x / norm for x in vector] if norm else vector


class Embedder(ABC):
    """Turns text into vectors. Services depend on this, never on a provider SDK."""

    @property
    @abstractmethod
    def model_tag(self) -> str:
        """Identifies model + dimension, stored per ticket to detect stale vectors."""

    @abstractmethod
    async def embed_documents(self, texts: list[str]) -> list[list[float]]: ...

    @abstractmethod
    async def embed_query(self, text: str) -> list[float]: ...

    async def embed_document(self, text: str) -> list[float]:
        return (await self.embed_documents([text]))[0]


class GeminiEmbedder(Embedder):
    def __init__(self, settings: Settings) -> None:
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model = settings.embedding_model
        self._dim = settings.embedding_dim

    @property
    def model_tag(self) -> str:
        return f"{self._model}@{self._dim}"

    async def _embed(self, texts: list[str], task_type: str) -> list[list[float]]:
        try:
            response = await self._client.aio.models.embed_content(
                model=self._model,
                contents=texts,
                config=types.EmbedContentConfig(
                    task_type=task_type, output_dimensionality=self._dim
                ),
            )
        except Exception as exc:
            raise EmbeddingError(f"Embedding request failed: {exc}") from exc
        vectors = [list(e.values or []) for e in response.embeddings or []]
        if len(vectors) != len(texts) or any(len(v) != self._dim for v in vectors):
            raise EmbeddingError("Embedding provider returned an unexpected result")
        return [l2_normalize(v) for v in vectors]

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return await self._embed(texts, "RETRIEVAL_DOCUMENT")

    async def embed_query(self, text: str) -> list[float]:
        return (await self._embed([text], "RETRIEVAL_QUERY"))[0]


def apply_embedding(ticket: Ticket, text: str, vector: list[float], model_tag: str) -> None:
    ticket.embedding = vector
    ticket.embedding_model = model_tag
    ticket.embedding_text_hash = text_hash(text)
    ticket.embedded_at = datetime.now(UTC)
