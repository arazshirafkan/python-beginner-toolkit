"""Tests for provider-neutral AI consent and credential boundaries."""

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.ai import AIRequest, AIResponse, AIService


class FakeProvider:
    provider_id = "fake"

    def __init__(self) -> None:
        self.calls = 0
        self.last_credential = ""

    def complete(self, request: AIRequest, credential: str) -> AIResponse:
        self.calls += 1
        self.last_credential = credential
        return AIResponse("fake", "test-model", f"Help with: {request.prompt}")


def test_ai_service_requires_explicit_consent_before_provider_call() -> None:
    provider = FakeProvider()
    service = AIService(provider)
    request = AIRequest("explain-code", "Explain this", "print('hello')")
    with pytest.raises(ValidationError, match="explicitly consents"):
        service.ask(request, "user-secret")
    assert provider.calls == 0


def test_ai_service_uses_caller_supplied_credential_without_storing_it() -> None:
    provider = FakeProvider()
    service = AIService(provider)
    request = AIRequest("explain-error", "Explain this error", consent_to_send=True)
    response = service.ask(request, "temporary-secret")
    assert response.content.startswith("Help with")
    assert provider.calls == 1
    assert provider.last_credential == "temporary-secret"
    assert not hasattr(service, "_credential")


def test_ai_service_rejects_empty_credentials() -> None:
    provider = FakeProvider()
    service = AIService(provider)
    request = AIRequest("debug-guidance", "Help debug", consent_to_send=True)
    with pytest.raises(ValidationError, match="credential"):
        service.ask(request, " ")
    assert provider.calls == 0


def test_ai_request_bounds_context_and_task() -> None:
    with pytest.raises(ValidationError, match="Unsupported"):
        AIRequest("run-code", "Run this")
    with pytest.raises(ValidationError, match="50000"):
        AIRequest("explain-code", "Explain", "x" * 50_001)


def test_ai_service_rejects_mismatched_provider_identity() -> None:
    class MismatchProvider(FakeProvider):
        def complete(self, request: AIRequest, credential: str) -> AIResponse:
            return AIResponse("other", "model", "response")

    service = AIService(MismatchProvider())
    request = AIRequest("exercise-suggestion", "Suggest a task", consent_to_send=True)
    with pytest.raises(ValidationError, match="identity"):
        service.ask(request, "temporary-secret")
