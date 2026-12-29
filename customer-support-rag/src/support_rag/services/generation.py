import uuid
from abc import ABC, abstractmethod
from typing import Literal

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from support_rag.core.config import Settings
from support_rag.core.exceptions import GenerationError
from support_rag.schemas import SimilarTicketOut
from support_rag.services.prompts import SYSTEM_PROMPT, build_suggestion_prompt


class GeneratedSuggestion(BaseModel):
    suggested_resolution: str | None
    confidence: Literal["high", "medium", "low"]
    used_ticket_ids: list[uuid.UUID]


class SuggestionGenerator(ABC):
    @property
    @abstractmethod
    def model_name(self) -> str: ...

    @abstractmethod
    async def generate(
        self, title: str, description: str, matches: list[SimilarTicketOut]
    ) -> GeneratedSuggestion: ...


class GeminiSuggestionGenerator(SuggestionGenerator):
    def __init__(self, settings: Settings) -> None:
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model = settings.generation_model

    @property
    def model_name(self) -> str:
        return self._model

    async def generate(
        self, title: str, description: str, matches: list[SimilarTicketOut]
    ) -> GeneratedSuggestion:
        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=build_suggestion_prompt(title, description, matches),
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.2,
                    response_mime_type="application/json",
                    response_schema=GeneratedSuggestion,
                ),
            )
            return GeneratedSuggestion.model_validate_json(response.text or "")
        except (ValidationError, ValueError) as exc:
            raise GenerationError(f"Unusable LLM answer: {exc}") from exc
        except Exception as exc:
            raise GenerationError(f"Generation request failed: {exc}") from exc
