import builtins
import sys
import types

import pytest

from app.services import gemini_service
from app.services.gemini_service import config


def _configure_runtime(monkeypatch, mock_mode: bool, api_key: str = ""):
    monkeypatch.setattr(config, "MOCK_MODE", mock_mode)
    monkeypatch.setattr(config, "GEMINI_API_KEY_1", api_key)
    monkeypatch.setattr(config, "GEMINI_MODEL", "test-model-latest")


def test_generate_response_in_mock_mode(monkeypatch):
    _configure_runtime(monkeypatch, mock_mode=True, api_key="")

    result = gemini_service.generate_response("Prompt in English", "en")

    assert result == "[MOCK_MODE ON] Mock response to prompt in language 'en'."


def test_generate_response_in_real_mode_without_api_key(monkeypatch):
    _configure_runtime(monkeypatch, mock_mode=False, api_key="")

    with pytest.raises(ValueError, match="GEMINI_API_KEY is missing"):
        gemini_service.generate_response("Prompt in English", "en")


def test_generate_response_in_real_mode_when_sdk_missing(monkeypatch):
    _configure_runtime(monkeypatch, mock_mode=False, api_key="test-key")
    real_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "google" or name.startswith("google."):
            raise ImportError("No module named google")
        return real_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    with pytest.raises(RuntimeError, match=r"Gemini SDK \(google-genai\) is unavailable in real mode"):
        gemini_service.generate_response("Prompt in English", "en")


def test_generate_response_handles_sdk_api_failure(monkeypatch):
    _configure_runtime(monkeypatch, mock_mode=False, api_key="test-key")

    call_log = []

    class FakeModels:
        def generate_content(self, model, contents):
            call_log.append((model, contents))
            raise RuntimeError("provider down")

    class FakeClient:
        def __init__(self, api_key):
            self.api_key = api_key
            self.models = FakeModels()

    fake_module = types.ModuleType("google.genai")
    fake_module.Client = FakeClient

    google_pkg = types.ModuleType("google")
    google_pkg.__path__ = []
    google_pkg.genai = fake_module

    monkeypatch.setitem(sys.modules, "google", google_pkg)
    monkeypatch.setitem(sys.modules, "google.genai", fake_module)

    with pytest.raises(RuntimeError, match="Failed to generate response from Gemini API: provider down"):
        gemini_service.generate_response("Prompt in English", "en")

    assert call_log == [(gemini_service.config.GEMINI_MODEL, "Prompt in English")]


def test_generate_response_handles_empty_or_invalid_provider_response(monkeypatch):
    _configure_runtime(monkeypatch, mock_mode=False, api_key="test-key")

    call_log = []

    class FakeModels:
        def generate_content(self, model, contents):
            call_log.append((model, contents))
            return types.SimpleNamespace(text="")

    class FakeClient:
        def __init__(self, api_key):
            self.api_key = api_key
            self.models = FakeModels()

    fake_module = types.ModuleType("google.genai")
    fake_module.Client = FakeClient

    google_pkg = types.ModuleType("google")
    google_pkg.__path__ = []
    google_pkg.genai = fake_module

    monkeypatch.setitem(sys.modules, "google", google_pkg)
    monkeypatch.setitem(sys.modules, "google.genai", fake_module)

    with pytest.raises(RuntimeError, match="Empty or unusable model response received from Gemini"):
        gemini_service.generate_response("Prompt in English", "en")

    assert call_log == [(gemini_service.config.GEMINI_MODEL, "Prompt in English")]
