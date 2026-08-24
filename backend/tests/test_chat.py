from unittest.mock import patch


def test_valid_english_request(client):
    with patch("app.routes.chat.ChatService.process_message") as service:
        service.return_value = {"reply": "English reply", "lang": "en", "sources": []}

        response = client.post("/api/chat", json={"message": "What are the symptoms of dengue?", "lang": "en"})

    assert response.status_code == 200
    assert response.get_json() == {"reply": "English reply", "lang": "en", "sources": []}
    service.assert_called_once_with("What are the symptoms of dengue?", "en")


def test_valid_tamil_request(client):
    with patch("app.routes.chat.ChatService.process_message") as service:
        service.return_value = {"reply": "தமிழ் பதில்", "lang": "ta", "sources": []}

        response = client.post("/api/chat", json={"message": "டெங்கு அறிகுறிகள் என்ன?", "lang": "ta"})

    assert response.status_code == 200
    assert response.get_json() == {"reply": "தமிழ் பதில்", "lang": "ta", "sources": []}
    service.assert_called_once_with("டெங்கு அறிகுறிகள் என்ன?", "ta")


def test_missing_json_body(client):
    response = client.post("/api/chat", data="message=Hello")

    assert response.status_code == 400
    assert "json" in response.get_json()["error"].lower()


def test_invalid_json_request(client):
    response = client.post("/api/chat", data="{not valid json}", content_type="application/json")

    assert response.status_code == 400
    assert "json" in response.get_json()["error"].lower()


def test_missing_message(client):
    response = client.post("/api/chat", json={"lang": "en"})

    assert response.status_code == 400
    assert "message" in response.get_json()["error"]


def test_empty_message(client):
    response = client.post("/api/chat", json={"message": "", "lang": "en"})

    assert response.status_code == 400
    assert "empty" in response.get_json()["error"].lower()


def test_whitespace_only_message(client):
    response = client.post("/api/chat", json={"message": "  \t\n", "lang": "en"})

    assert response.status_code == 400
    assert "empty" in response.get_json()["error"].lower()


def test_non_string_message(client):
    response = client.post("/api/chat", json={"message": 123, "lang": "en"})

    assert response.status_code == 400
    assert "message" in response.get_json()["error"].lower()


def test_invalid_language(client):
    response = client.post("/api/chat", json={"message": "Hello", "lang": "fr"})

    assert response.status_code == 400
    assert "lang" in response.get_json()["error"].lower()


def test_default_language_when_omitted(client):
    with patch("app.routes.chat.ChatService.process_message") as service:
        service.return_value = {"reply": "Reply", "lang": "en"}

        response = client.post("/api/chat", json={"message": "How can I prevent dengue?"})

    assert response.status_code == 200
    service.assert_called_once_with("How can I prevent dengue?", "en")
    assert response.get_json() == {"reply": "Reply", "lang": "en"}


def test_service_failure(client):
    with patch("app.routes.chat.ChatService.process_message") as service:
        service.side_effect = RuntimeError("service unavailable")

        response = client.post("/api/chat", json={"message": "Hello"})

    assert response.status_code == 500
    assert response.get_json() == {"error": "Unable to process the chat request."}
    assert "api" not in response.get_json()["error"].lower()
    assert "key" not in response.get_json()["error"].lower()


def test_successful_response_structure(client):
    result = {"reply": "Stay hydrated.", "lang": "en", "sources": []}
    with patch("app.routes.chat.ChatService.process_message") as service:
        service.return_value = result

        response = client.post("/api/chat", json={"message": "How can I prevent dengue?"})

    assert response.status_code == 200
    assert response.get_json() == result

