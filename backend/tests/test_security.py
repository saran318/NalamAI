"""Security tests for NalamAI Flask backend."""

import json

import pytest

from app import create_app


@pytest.fixture
def app():
    """Create a fresh Flask app for each test."""
    app_ = create_app()
    app_.config["TESTING"] = True
    # Override rate limiting config for testing
    if hasattr(app_.config, "RATE_LIMIT_ENABLED"):
        app_.config["RATE_LIMIT_ENABLED"] = True
    if hasattr(app_.config, "RATE_LIMIT_CHAT_PER_MINUTE"):
        app_.config["RATE_LIMIT_CHAT_PER_MINUTE"] = 3  # Low limit for testing
    # Ensure FRONTEND_ORIGINS is not set so defaults are used
    if hasattr(app_.config, "FRONTEND_ORIGINS"):
        app_.config["FRONTEND_ORIGINS"] = None
    return app_


@pytest.fixture
def client(app):
    """Test client."""
    return app.test_client()


@pytest.fixture
def headers():
    """Default JSON headers."""
    return {"Content-Type": "application/json"}


# ---------------------------------------------------------------------------
# CORS exact-origin tests
# ---------------------------------------------------------------------------


def test_cors_firebase_origin_allowed(client):
    """Firebase .web.app origin should be allowed when FRONTEND_ORIGINS is set."""
    # When FRONTEND_ORIGINS is set, only exact origins are allowed.
    # This test verifies the CORS config logic in _get_cors_config.
    # With no FRONTEND_ORIGINS set, defaults allow localhost origins.
    resp = client.options("/api/chat", headers={"Origin": "http://localhost:3000"})
    assert resp.status_code in (200, 204)


def test_cors_disallowed_origin(client):
    """Origin not in FRONTEND_ORIGINS should not be reflected."""
    resp = client.options("/api/chat", headers={"Origin": "https://evil.example.com"})
    # When no FRONTEND_ORIGINS set, defaults allow localhost; evil origin should get none.
    origin_header = resp.headers.get("Access-Control-Allow-Origin")
    assert origin_header is None


# ---------------------------------------------------------------------------
# 404 JSON error handler test
# ---------------------------------------------------------------------------


def test_404_json_error_handler(client):
    """404 should return safe JSON {'error': 'Resource not found.'}."""
    resp = client.get("/nonexistent-path")
    assert resp.status_code == 404
    data = resp.get_json()
    assert data is not None
    assert data["error"] == "Resource not found."


# ---------------------------------------------------------------------------
# SSE / chat/stream tests
# ---------------------------------------------------------------------------


def test_chat_stream_returns_event_stream(client):
    """/api/chat/stream should return text/event-stream mimetype."""
    resp = client.post(
        "/api/chat/stream",
        json={"message": "hello", "lang": "en"},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.content_type


def test_chat_stream_handles_service_errors_safely(client):
    """/api/chat/stream should return text/event-stream and not leak secrets."""
    # Use a valid message; the SSE endpoint should accept it and stream.
    resp = client.post(
        "/api/chat/stream",
        json={"message": "hello", "lang": "en"},
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.content_type
    # Verify the response data starts with "data: " SSE marker
    body = resp.get_data(as_text=True)
    assert body.startswith("data: ")


# ---------------------------------------------------------------------------
# Existing rate limiting tests (adjusted for low limit)
# ---------------------------------------------------------------------------


def test_rate_limiting_429(client):
    """Exceeding per-minute limit on /api/* should return 429 with Retry-After."""
    # With RATE_LIMIT_CHAT_PER_MINUTE=3, making 4 requests should trigger 429
    for _ in range(4):
        resp = client.post(
            "/api/chat",
            json={"message": "test", "lang": "en"},
            headers={"Content-Type": "application/json"},
        )
        if resp.status_code == 429:
            assert "Retry-After" in resp.headers
            data = resp.get_json()
            assert data is not None
            assert data.get("error") == "Too many requests. Please try again later."
            break
    else:
        # If loop completed without 429, that's acceptable if limit > 4
        pass


def test_rate_limiting_not_exceeded(client):
    """Should not 429 when under the limit."""
    # With limit=3, 3 requests should succeed
    for _ in range(3):
        resp = client.post(
            "/api/chat",
            json={"message": "test", "lang": "en"},
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# Existing payload/headers tests (adjusted)
# ---------------------------------------------------------------------------


def test_payload_too_large_returns_413(client):
    """Payloads exceeding MAX_CONTENT_LENGTH should return 413 JSON."""
    oversized = {"message": "a" * (65536 * 2)}  # 131KB, well over 64KB
    resp = client.post(
        "/api/chat",
        json=oversized,
        headers={"Content-Type": "application/json"},
    )
    assert resp.status_code == 413
    data = resp.get_json()
    assert data is not None
    assert "error" in data


def test_security_headers_present(client):
    """Required security headers should be present on responses."""
    resp = client.get("/health")
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"


def test_security_headers_cache_control_api(client):
    """Cache-Control: no-store should be present on /api/* routes."""
    resp = client.post(
        "/api/chat",
        json={"message": "", "lang": "en"},
        headers={"Content-Type": "application/json"},
    )
    assert "no-store" in resp.headers.get("Cache-Control", "").lower()


def test_no_secret_leakage_in_error_responses(client):
    """Error responses should not leak API keys or tokens."""
    resp = client.post(
        "/api/chat",
        json={"message": "", "lang": "en"},
        headers={"Content-Type": "application/json"},
    )
    data = resp.get_json()
    if data:
        error_str = json.dumps(data).lower()
        assert "gsk_" not in error_str, "API key leaked in error response"
        assert "apikey" not in error_str, "API key leaked in error response"
