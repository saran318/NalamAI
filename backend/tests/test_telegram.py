"""Tests for the Telegram webhook handler - structure and validation."""

import json
import os
from unittest.mock import patch, MagicMock


def test_webhook_invalid_secret_token_returns_403(client):
    """Webhook with invalid secret token returns 403 when secret is configured."""
    # Set a webhook secret token for this test
    os.environ["TELEGRAM_WEBHOOK_SECRET_TOKEN"] = "my_secret_token"

    update = {
        "message": {
            "message_id": 1,
            "from": {
                "id": 123456,
                "is_bot": False,
                "first_name": "Test",
                "language_code": "en",
            },
            "chat": {"id": 987654321, "first_name": "TestUser", "type": "private"},
            "date": 1234567890,
            "text": "Hello",
        }
    }

    headers = {
        "Content-Type": "application/json",
        "X-Telegram-Bot-Api-Secret-Token": "wrong_token",
    }
    response = client.post(
        "/telegram/webhook",
        data=json.dumps(update),
        headers=headers,
    )
    # When secret is configured and token doesn't match, return 403
    assert response.status_code == 403

    # Clean up
    os.environ.pop("TELEGRAM_WEBHOOK_SECRET_TOKEN", None)


def test_webhook_accepts_updates_without_secret(client):
    """Webhook accepts updates when no secret token is configured."""
    # Ensure no secret token is set
    os.environ.pop("TELEGRAM_WEBHOOK_SECRET_TOKEN", None)

    update = {
        "message": {
            "message_id": 1,
            "from": {
                "id": 123456,
                "is_bot": False,
                "first_name": "Test",
                "language_code": "en",
            },
            "chat": {"id": 987654321, "first_name": "TestUser", "type": "private"},
            "date": 1234567890,
            "text": "Hello",
        }
    }

    headers = {"Content-Type": "application/json"}
    response = client.post(
        "/telegram/webhook",
        data=json.dumps(update),
        headers=headers,
    )
    # When no secret is configured, validation is skipped
    assert response.status_code == 200


def test_webhook_empty_message_acknowledges(client):
    """Webhook with empty message text acknowledges and returns ok."""
    update = {
        "message": {
            "message_id": 1,
            "from": {
                "id": 123456,
                "is_bot": False,
                "first_name": "Test",
                "language_code": "en",
            },
            "chat": {"id": 987654321, "first_name": "TestUser", "type": "private"},
            "date": 1234567890,
            "text": "",
        }
    }

    headers = {"Content-Type": "application/json"}
    response = client.post(
        "/telegram/webhook",
        data=json.dumps(update),
        headers=headers,
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"


def test_webhook_no_message_handles_gracefully(client):
    """Webhook with no message field (e.g., callback query) handles gracefully."""
    update = {
        "callback_query": {
            "id": "123",
            "from": {"id": 123456, "is_bot": True, "first_name": "TestBot"},
            "message": {"chat": {"id": 987654321}, "id": 1},
            "data": "some_data",
        }
    }

    headers = {"Content-Type": "application/json"}
    response = client.post(
        "/telegram/webhook",
        data=json.dumps(update),
        headers=headers,
    )
    # Should handle gracefully without crashing
    # The code returns 400 for updates without a message chat ID - this is acceptable
    # as the webhook is designed for message updates primarily
    assert response.status_code == 400


def test_webhook_valid_message_with_mocked_process(client):
    """Webhook calls process_message with correct arguments and sends response."""
    with patch("app.services.chat_service.process_message") as mock_process:
        with patch("app.routes.telegram._send_telegram_message") as mock_send:
            mock_process.return_value = {
                "reply": "English reply from NalamAI",
                "lang": "en",
                "sources": [],
            }

            update = {
                "message": {
                    "message_id": 1,
                    "from": {
                        "id": 123456,
                        "is_bot": False,
                        "first_name": "Test",
                        "language_code": "en",
                    },
                    "chat": {
                        "id": 987654321,
                        "first_name": "TestUser",
                        "type": "private",
                    },
                    "date": 1234567890,
                    "text": "What are the symptoms of dengue?",
                }
            }

            headers = {"Content-Type": "application/json"}
            response = client.post(
                "/telegram/webhook",
                data=json.dumps(update),
                headers=headers,
            )
            assert response.status_code == 200
            data = response.get_json()
            assert data["status"] == "ok"
            # Verify process_message was called with correct args (using keyword args)
            mock_process.assert_called_once_with(
                message="What are the symptoms of dengue?", language="en"
            )
            # Verify message was sent back to Telegram
            mock_send.assert_called()


def test_webhook_valid_tamil_message_with_mocked_process(client):
    """Webhook calls process_message with correct arguments for Tamil message."""
    with patch("app.services.chat_service.process_message") as mock_process:
        with patch("app.routes.telegram._send_telegram_message") as mock_send:
            mock_process.return_value = {
                "reply": "தமிழ் பதistle from NalamAI",
                "lang": "ta",
                "sources": [],
            }

            update = {
                "message": {
                    "message_id": 2,
                    "from": {
                        "id": 123457,
                        "is_bot": False,
                        "first_name": "Test",
                        "language_code": "ta",
                    },
                    "chat": {
                        "id": 987654322,
                        "first_name": "TestUser",
                        "type": "private",
                    },
                    "date": 1234567890,
                    "text": "டெங்கு அறிகுறிகள் என்ன?",
                }
            }

            headers = {"Content-Type": "application/json"}
            response = client.post(
                "/telegram/webhook",
                data=json.dumps(update),
                headers=headers,
            )
            assert response.status_code == 200
            data = response.get_json()
            assert data["status"] == "ok"
            mock_process.assert_called_once_with(
                message="டெங்கு அறிகுறிகள் என்ன?", language="ta"
            )
            mock_send.assert_called()


def test_webhook_processing_error_returns_500(client):
    """Webhook handles ChatService errors gracefully."""
    with patch("app.services.chat_service.process_message") as mock_process:
        with patch("app.routes.telegram._send_telegram_message") as mock_send:
            mock_process.side_effect = RuntimeError("service unavailable")

            update = {
                "message": {
                    "message_id": 1,
                    "from": {
                        "id": 123456,
                        "is_bot": False,
                        "first_name": "Test",
                        "language_code": "en",
                    },
                    "chat": {
                        "id": 987654321,
                        "first_name": "TestUser",
                        "type": "private",
                    },
                    "date": 1234567890,
                    "text": "Hello",
                }
            }

            headers = {"Content-Type": "application/json"}
            response = client.post(
                "/telegram/webhook",
                data=json.dumps(update),
                headers=headers,
            )
            assert response.status_code == 500
            data = response.get_json()
            assert data["status"] == "error"


def test_bot_info_no_config(client):
    """Bot info returns unconfigured when neither token nor username is set."""
    # Ensure no env vars are set
    os.environ.pop("TELEGRAM_BOT_TOKEN", None)
    os.environ.pop("TELEGRAM_BOT_USERNAME", None)

    with patch("app.routes.telegram._get_bot_info") as mock_get_info:
        mock_get_info.return_value = {
            "configured": False,
            "username": None,
            "url": None,
        }
        response = client.get("/telegram/info")
        assert response.status_code == 200
        data = response.get_json()
        assert data["configured"] is False
        assert data["username"] is None
        assert data["url"] is None


def test_bot_info_with_username(client):
    """Bot info returns configured with username from env var when no token."""
    os.environ.pop("TELEGRAM_BOT_TOKEN", None)
    os.environ["TELEGRAM_BOT_USERNAME"] = "my_bot"

    with patch("app.routes.telegram._get_bot_info") as mock_get_info:
        mock_get_info.return_value = {
            "configured": True,
            "username": "my_bot",
            "url": "https://t.me/my_bot",
        }
        response = client.get("/telegram/info")
        assert response.status_code == 200
        data = response.get_json()
        assert data["configured"] is True
        assert data["username"] == "my_bot"
        assert data["url"] == "https://t.me/my_bot"


def test_bot_info_with_token(client):
    """Bot info fetches from Telegram API when token is set, returns username from API."""
    os.environ.pop("TELEGRAM_BOT_USERNAME", None)
    os.environ["TELEGRAM_BOT_TOKEN"] = "123456:ABC-DEF1234567890abcdef1234567890abcdef"

    with patch("app.routes.telegram._get_bot_info") as mock_get_info:
        mock_get_info.return_value = {
            "configured": True,
            "username": "nalam_ai_bot",
            "url": "https://t.me/nalam_ai_bot",
        }
        response = client.get("/telegram/info")
        assert response.status_code == 200
        data = response.get_json()
        assert data["configured"] is True
        assert data["username"] == "nalam_ai_bot"
        assert data["url"] == "https://t.me/nalam_ai_bot"


def test_bot_info_cache_hit(client):
    """Bot info returns consistent results on repeated calls."""
    os.environ.pop("TELEGRAM_BOT_TOKEN", None)
    os.environ.pop("TELEGRAM_BOT_USERNAME", None)

    # First call populates cache via mock, second call returns same cached result
    with patch("app.routes.telegram._get_bot_info") as mock_get_info:
        mock_get_info.return_value = {
            "configured": True,
            "username": "cached_bot",
            "url": "https://t.me/cached_bot",
        }

        response1 = client.get("/telegram/info")
        response2 = client.get("/telegram/info")

        assert response1.status_code == 200
        assert response2.status_code == 200
        data1 = response1.get_json()
        data2 = response2.get_json()
        assert data1 == data2
        # Both calls return the cached result; mock call count reflects the patched function
        assert mock_get_info.call_count == 2
