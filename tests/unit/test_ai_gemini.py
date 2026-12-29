"""Tests for the Gemini adapter without making live network requests."""
import json
from io import BytesIO
from urllib.error import URLError

import pytest

from python_toolkit.core.errors import ValidationError
from python_toolkit.modules.ai.contracts import AIRequest, AIService
from python_toolkit.modules.ai.gemini import GeminiProvider, preview_ai_context


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload
    def __enter__(self):
        return self
    def __exit__(self, *_args):
        return None
    def read(self, size=-1):
        return self.payload[:size]


def test_preview_shows_exact_context_without_network():
    request = AIRequest("explain-code", "Explain", "print(1)", True)
    preview = preview_ai_context(request)
    assert preview.context == "print(1)"
    assert preview.outbound_text == (
        "Task: explain-code\n\nUser prompt:\nExplain\n\n"
        "Context supplied by the user:\nprint(1)"
    )
    assert preview.total_characters == len(preview.outbound_text)
    assert preview.context_will_be_sent


def test_gemini_sends_context_only_after_consent(monkeypatch):
    captured = {}
    payload = json.dumps({
        "modelVersion": "gemini-test",
        "candidates": [{"content": {"parts": [{"text": "Safe answer"}]}}],
    }).encode()
    def fake_urlopen(request, timeout):
        captured["request"] = request
        captured["timeout"] = timeout
        return FakeResponse(payload)
    monkeypatch.setattr("python_toolkit.modules.ai.gemini.urlopen", fake_urlopen)
    provider = GeminiProvider(timeout=7)
    response = AIService(provider).ask(
        AIRequest("explain-code", "Explain", "x = 1", True), "caller-key"
    )
    assert response.content == "Safe answer"
    assert captured["timeout"] == 7
    assert captured["request"].get_header("X-goog-api-key") == "caller-key"
    body = json.loads(captured["request"].data)
    assert "x = 1" in body["contents"][0]["parts"][0]["text"]


def test_gemini_does_not_send_without_consent(monkeypatch):
    def forbidden(*_args, **_kwargs):
        raise AssertionError("network must not be called")
    monkeypatch.setattr("python_toolkit.modules.ai.gemini.urlopen", forbidden)
    with pytest.raises(ValidationError, match="consent"):
        GeminiProvider().complete(AIRequest("explain-code", "Explain"), "key")


def test_gemini_network_errors_are_sanitized(monkeypatch):
    def fail(*_args, **_kwargs):
        raise URLError("secret key must not leak")
    monkeypatch.setattr("python_toolkit.modules.ai.gemini.urlopen", fail)
    with pytest.raises(ValidationError, match="network or timeout"):
        GeminiProvider().complete(AIRequest("explain-code", "Explain", consent_to_send=True), "key")
