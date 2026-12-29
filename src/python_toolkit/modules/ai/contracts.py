"""Provider-neutral, explicit-consent contracts for optional AI assistance."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from python_toolkit.core.errors import ValidationError

SUPPORTED_TASKS = frozenset(
    {"explain-code", "explain-error", "debug-guidance", "exercise-suggestion"}
)
MAX_PROMPT_CHARS = 20_000
MAX_CONTEXT_CHARS = 50_000
MAX_RESPONSE_CHARS = 100_000


@dataclass(frozen=True, slots=True)
class AIRequest:
    task: str
    prompt: str
    context: str = ""
    consent_to_send: bool = False

    def __post_init__(self) -> None:
        if self.task not in SUPPORTED_TASKS:
            raise ValidationError("Unsupported AI assistance task.")
        if not self.prompt.strip() or len(self.prompt) > MAX_PROMPT_CHARS:
            raise ValidationError("AI prompt must be non-empty and at most 20000 characters.")
        if len(self.context) > MAX_CONTEXT_CHARS:
            raise ValidationError("AI context exceeds the 50000-character limit.")
        if type(self.consent_to_send) is not bool:
            raise ValidationError("AI data-sharing consent must be an explicit boolean.")


@dataclass(frozen=True, slots=True)
class AIResponse:
    provider_id: str
    model: str
    content: str

    def __post_init__(self) -> None:
        if not self.provider_id.strip() or not self.model.strip():
            raise ValidationError("AI provider and model identifiers cannot be empty.")
        if not self.content.strip() or len(self.content) > MAX_RESPONSE_CHARS:
            raise ValidationError("AI response must be non-empty and within the response limit.")


class AIProvider(Protocol):
    """Provider adapter contract. Implementations must not persist credentials."""

    @property
    def provider_id(self) -> str: ...

    def complete(self, request: AIRequest, credential: str) -> AIResponse:
        """Send an approved request using a caller-supplied credential."""
        ...


class AIService:
    """Enforce consent and credential boundaries before calling a provider."""

    def __init__(self, provider: AIProvider) -> None:
        self._provider = provider

    def ask(self, request: AIRequest, credential: str) -> AIResponse:
        if not request.consent_to_send:
            raise ValidationError(
                "AI assistance is disabled until the user explicitly consents to send context."
            )
        if not credential.strip():
            raise ValidationError("A provider credential must be supplied for this request.")
        response = self._provider.complete(request, credential)
        if response.provider_id != self._provider.provider_id:
            raise ValidationError(
                "AI provider response identity does not match the selected provider."
            )
        return response
