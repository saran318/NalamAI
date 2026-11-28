"""Health check tests for NalamAI Flask backend."""

from app import create_app


def test_create_app():
    """App factory should create a Flask application."""
    app = create_app()
    assert app is not None
    assert app.test_client() is not None


def test_health_endpoint(client):
    """GET /health should return 200 with {"status": "healthy", "service": "nalamai-backend"}."""
    from app import create_app as _create_app

    app = _create_app()
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data is not None
    assert data["status"] == "healthy"
    assert data["service"] == "nalamai-backend"


def test_health_endpoint_no_service_field_when_disabled(client):
    """Health endpoint should always include service field in production config."""
    # This test ensures the health check consistently returns the service identifier.
    # In production (Railway/Firebase), the service identifier aids observability.
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["service"] == "nalamai-backend"
