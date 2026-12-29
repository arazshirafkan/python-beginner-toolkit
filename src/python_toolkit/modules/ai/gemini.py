"""Optional Google Gemini adapter with explicit consent and visible context preview.

No credentials are persisted. The API key is sent only in the HTTPS x-goog-api-key header.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.ai.contracts import (
    AIRequest, AIResponse, MAX_CONTEXT_CHARS, MAX_PROMPT_CHARS,
)

MAX_GEMINI_RESPONSE_BYTES = 500_000
DEFAULT_TIMEOUT_SECONDS = 20
_MODEL_PATTERN = re.compile(r"^[A-Za-z0-9._-]{1,80}$")


@dataclass(frozen=True, slots=True)
class AIContextPreview:
    task: str
    prompt: str
    context: str
    outbound_text: str
    total_characters: int
    context_will_be_sent: bool


def _format_request_text(request: AIRequest) -> str:
    return (
        f"Task: {request.task}\n\n"
        f"User prompt:\n{request.prompt}\n\n"
        f"Context supplied by the user:\n{request.context}"
    )


def preview_ai_context(request: AIRequest) -> AIContextPreview:
    """Return the exact text payload before any network transmission."""
    outbound_text = _format_request_text(request)
    return AIContextPreview(
        request.task, request.prompt, request.context,
        outbound_text, len(outbound_text), request.consent_to_send,
    )


class GeminiProvider:
    """Minimal synchronous Gemini generateContent adapter using only the standard library."""

    provider_id = "gemini"

    def __init__(
        self, model: str = "gemini-2.5-flash", *, timeout: int = DEFAULT_TIMEOUT_SECONDS
    ) -> None:
        if not _MODEL_PATTERN.fullmatch(model):
            raise ValidationError("Gemini model identifier contains unsupported characters.")
        if type(timeout) is not int or not 1 <= timeout <= 120:
            raise ValidationError("Gemini timeout must be between 1 and 120 seconds.")
        self.model = model
        self.timeout = timeout

    def complete(self, request: AIRequest, credential: str) -> AIResponse:
        if not isinstance(request, AIRequest):
            raise ValidationError("Gemini requires a validated AIRequest.")
        if not request.consent_to_send:
            raise ValidationError("Explicit consent is required before sending data to Gemini.")
        if not credential.strip() or len(credential) > 4096:
            raise ValidationError("A valid caller-supplied Gemini API key is required.")
        if len(request.prompt) > MAX_PROMPT_CHARS or len(request.context) > MAX_CONTEXT_CHARS:
            raise ValidationError("Gemini request exceeds the configured context limits.")
        user_text = _format_request_text(request)
        payload = {
            "contents": [{"role": "user", "parts": [{"text": user_text}]}],
            "generationConfig": {"maxOutputTokens": 4096, "temperature": 0.2},
        }
        endpoint = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        outbound = Request(
            endpoint,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": credential,
            },
            method="POST",
        )
        try:
            with urlopen(\n                outbound, timeout=self.timeout\n            ) as response:  # nosec B310
                raw = response.read(MAX_GEMINI_RESPONSE_BYTES + 1)
        except HTTPError as error:
            raise ValidationError(f"Gemini request failed with HTTP status {error.code}.") from None
        except (URLError, TimeoutError, OSError):
            raise ValidationError(
                "Gemini request failed due to a network or timeout error."
            ) from None
        if len(raw) > MAX_GEMINI_RESPONSE_BYTES:
            raise ValidationError("Gemini response exceeded the 500 KB safety limit.")
        try:
            decoded = json.loads(raw.decode("utf-8"))
            candidates = decoded["candidates"]
            parts = candidates[0]["content"]["parts"]
            text_parts = [
                part["text"] for part in parts
                if isinstance(part, dict) and isinstance(part.get("text"), str)
            ]
            answer = "\n".join(text_parts).strip()
            model = decoded.get("modelVersion", self.model)
        except (UnicodeError, json.JSONDecodeError, KeyError, IndexError, TypeError):
            raise ValidationError("Gemini returned an invalid or empty response.") from None
        if not answer:
            raise ValidationError("Gemini returned no text content.")
        if len(answer) > 100_000:
            raise ValidationError("Gemini text response exceeded the 100 KB character limit.")
        return AIResponse(self.provider_id, str(model), answer)
