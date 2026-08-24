import pytest
from unittest.mock import patch
from app.services.chat_fallback_service import generate_response_with_fallback
from app.config import config

@pytest.fixture(autouse=True)
def setup_keys(monkeypatch):
    monkeypatch.setattr(config, "GEMINI_API_KEY_1", "fake-key-1")
    monkeypatch.setattr(config, "GEMINI_API_KEY_2", "fake-key-2")
    monkeypatch.setattr(config, "GROQ_API_KEY", "fake-groq-key")

@patch("app.services.gemini_service.generate_response")
@patch("app.services.groq_service.generate_response")
def test_primary_gemini_success(mock_groq, mock_gemini):
    # Setup: Gemini Key 1 succeeds
    def mock_gemini_side_effect(prompt, language, api_key):
        if api_key == "fake-key-1":
            return "Gemini 1 Response"
        raise RuntimeError("Should not happen")

    mock_gemini.side_effect = mock_gemini_side_effect

    result = generate_response_with_fallback("Hello", "en")
    
    assert result["response"] == "Gemini 1 Response"
    assert result["provider"] == "gemini"
    assert result["is_fallback"] is False
    assert mock_gemini.call_count == 1
    mock_groq.assert_not_called()

@patch("app.services.gemini_service.generate_response")
@patch("app.services.groq_service.generate_response")
def test_fallback_to_gemini_2(mock_groq, mock_gemini):
    # Setup: Gemini 1 fails, Gemini 2 succeeds
    def mock_gemini_side_effect(prompt, language, api_key):
        if api_key == "fake-key-1":
            raise RuntimeError("API 1 Failed")
        elif api_key == "fake-key-2":
            return "Gemini 2 Response"

    mock_gemini.side_effect = mock_gemini_side_effect

    result = generate_response_with_fallback("Hello", "en")
    
    assert result["response"] == "Gemini 2 Response"
    assert result["provider"] == "gemini"
    assert result["is_fallback"] is True
    assert mock_gemini.call_count == 2
    mock_groq.assert_not_called()

@patch("app.services.gemini_service.generate_response")
@patch("app.services.groq_service.generate_response")
def test_fallback_to_groq(mock_groq, mock_gemini):
    # Setup: Gemini 1 & 2 fail, Groq succeeds
    mock_gemini.side_effect = RuntimeError("Gemini failed")
    mock_groq.return_value = "Groq Response"

    result = generate_response_with_fallback("Hello", "en")
    
    assert result["response"] == "Groq Response"
    assert result["provider"] == "groq"
    assert result["is_fallback"] is True
    assert mock_gemini.call_count == 2
    assert mock_groq.call_count == 1

@patch("app.services.gemini_service.generate_response")
@patch("app.services.groq_service.generate_response")
def test_all_fail(mock_groq, mock_gemini):
    # Setup: Everything fails
    mock_gemini.side_effect = RuntimeError("Gemini failed")
    mock_groq.side_effect = RuntimeError("Groq failed")

    with pytest.raises(RuntimeError) as exc:
        generate_response_with_fallback("Hello", "en")
    
    assert "All configured chat providers" in str(exc.value)
    assert mock_gemini.call_count == 2
    assert mock_groq.call_count == 1
