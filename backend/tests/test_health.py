from app import create_app


def test_create_app():
    app = create_app()

    assert app is not None
    assert app.test_client() is not None


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "healthy"}

