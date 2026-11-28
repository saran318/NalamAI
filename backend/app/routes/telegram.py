import logging
import os
from typing import Optional

import requests
from flask import Blueprint, request, jsonify

logger = logging.getLogger(__name__)

telegram_bp = Blueprint("telegram", __name__)

TELEGRAM_API_BASE = "https://api.telegram.org"
MAX_TELEGRAM_MESSAGE_LENGTH = 4096

# In-memory cache for bot info (username + configuration status)
_bot_info_cache: Optional[dict] = None


def _get_bot_info() -> dict:
    """Get Telegram bot configuration info, with in-memory caching.

    Returns {"configured": True, "username": "...", "url": "https://t.me/..."}
    or {"configured": False, "username": None, "url": None}.
    Caches the result in memory after first fetch (max 5s timeout).
    """
    global _bot_info_cache
    if _bot_info_cache is not None:
        return _bot_info_cache

    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    bot_username = os.environ.get("TELEGRAM_BOT_USERNAME", "")

    if not bot_token and not bot_username:
        _bot_info_cache = {"configured": False, "username": None, "url": None}
        return _bot_info_cache

    if bot_token:
        try:
            url = f"{TELEGRAM_API_BASE}/bot{bot_token}/getMe"
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("ok"):
                    username = data.get("result", {}).get("username", bot_username)
                    result = {
                        "configured": True,
                        "username": username,
                        "url": f"https://t.me/{username}",
                    }
                    _bot_info_cache = result
                    return result
        except Exception as e:
            logger.error("Failed to fetch Telegram bot info: %s", e)

    # Fallback: use env var only, no API token available
    if bot_username:
        _bot_info_cache = {
            "configured": True,
            "username": bot_username,
            "url": f"https://t.me/{bot_username}",
        }
        return _bot_info_cache

    _bot_info_cache = {"configured": False, "username": None, "url": None}
    return _bot_info_cache


def _send_telegram_message(
    bot_token: str, chat_id: int, text: str, parse_mode: str = "Markdown"
) -> None:
    """Send a message back to the Telegram user, splitting if needed."""
    if not text:
        logger.warning("Attempted to send empty message to Telegram chat %s", chat_id)
        return

    # Telegram message length limit is 4096 characters
    # Split into multiple messages if needed
    chunks = []
    if len(text) <= MAX_TELEGRAM_MESSAGE_LENGTH:
        chunks = [text]
    else:
        # Split into chunks, respecting word boundaries where possible
        # Each chunk should be under the limit, leaving some room for formatting
        remaining = text
        while len(remaining) > 0:
            if len(remaining) <= MAX_TELEGRAM_MESSAGE_LENGTH:
                chunks.append(remaining)
                break
            # Cut at max length
            chunk = remaining[: MAX_TELEGRAM_MESSAGE_LENGTH - 1]
            # Try to break at last newline or space
            last_newline = chunk.rfind("\n")
            last_space = chunk.rfind(" ")
            cut_index = max(last_newline, last_space)
            if cut_index > 0 and cut_index < len(chunk) - 1:
                chunk = chunk[:cut_index]
            else:
                chunk = chunk.rstrip() + "..."
            chunks.append(chunk)
            remaining = remaining[len(chunk) :].strip()

    for i, chunk in enumerate(chunks):
        payload = {
            "chat_id": chat_id,
            "text": chunk,
        }
        if parse_mode:
            payload["parse_mode"] = parse_mode
        url = f"{TELEGRAM_API_BASE}/bot{bot_token}/sendMessage"
        try:
            resp = requests.post(url, json=payload, timeout=10)
            if resp.status_code == 400 and parse_mode:
                # Retry as plain text if Markdown formatting is rejected by Telegram
                plain_payload = {"chat_id": chat_id, "text": chunk}
                resp = requests.post(url, json=plain_payload, timeout=10)
            resp.raise_for_status()
            logger.info(
                "Sent Telegram message chunk %d/%d to chat %s",
                i + 1,
                len(chunks),
                chat_id,
            )
        except Exception as e:
            logger.error(
                "Failed to send Telegram message chunk %d to chat %s: %s",
                i + 1,
                chat_id,
                e,
            )


def _extract_message_text(update: dict) -> str:
    """Extract the text message from a Telegram update object."""
    message = update.get("message")
    if not message:
        return ""
    text = message.get("text", "")
    return text.strip()


def _extract_chat_id(update: dict) -> int:
    """Extract the chat ID from a Telegram update object."""
    message = update.get("message")
    if not message:
        return 0
    return message.get("chat", {}).get("id", 0)


def _extract_language(update: dict) -> str:
    """Extract language code from Telegram update, defaulting to 'en'."""
    message = update.get("message")
    if not message:
        return "en"
    # Use Telegram's detected language code or default to English
    language_code = message.get("from", {}).get("language_code", "en")
    # Normalize to our supported languages
    if language_code in ("en", "ta"):
        return language_code
    # Tamil language code variations
    if language_code in ("ta", "tamil"):
        return "ta"
    return "en"


@telegram_bp.get("/info")
def bot_info():
    """Get Telegram bot configuration status and username.

    Returns whether the bot is configured and a link to it.
    Never exposes the bot token or webhook secret.
    """
    info = _get_bot_info()
    return jsonify(info), 200


@telegram_bp.post("/webhook")
def webhook():
    """Handle Telegram webhook updates."""
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN environment variable not set")
        return jsonify({"error": "Telegram bot token not configured"}), 500

    # Validate webhook secret token if configured
    # Telegram sends X-Telegram-Bot-Api-Secret-Token header when secret is set
    # If the webhook was configured with a secret token, validate it
    secret_token = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    expected_secret = os.environ.get("TELEGRAM_WEBHOOK_SECRET_TOKEN", "")
    if expected_secret and secret_token != expected_secret:
        logger.warning("Telegram webhook secret token mismatch")
        return jsonify({"error": "Invalid webhook secret token"}), 403

    # Parse the update JSON
    update = request.get_json(silent=True)
    if update is None:
        logger.warning("Received non-JSON update from Telegram")
        return jsonify({"error": "Invalid update payload"}), 400

    # Extract message details
    chat_id = _extract_chat_id(update)
    message_text = _extract_message_text(update)
    language = _extract_language(update)

    if not chat_id:
        logger.warning("No chat ID found in Telegram update")
        return jsonify({"error": "No chat ID in update"}), 400

    if not message_text:
        logger.warning("No message text found in Telegram update")
        # Still need to acknowledge the update to avoid Telegram resending
        return jsonify({"status": "ok", "message": "No text message"}), 200

    logger.info(
        "Received Telegram message from chat %s (lang: %s)",
        chat_id,
        language,
    )

    try:
        # Reuse the existing ChatService (lazy import to allow mocking)
        from app.services.chat_service import process_message as _process_message

        # Reuse the existing ChatService
        result = _process_message(message=message_text, language=language)
        reply = result.get("reply", "")
        sources = result.get("sources") or []
        if sources:
            source_lines = []
            for src in sources:
                title = src.get("title", "Source")
                url = src.get("url", "")
                if url and url != "#":
                    source_lines.append(f"- {title}: {url}")
                else:
                    source_lines.append(f"- {title}")
            if source_lines:
                reply = f"{reply}\n\nSources:\n" + "\n".join(source_lines)

        # Send response back to Telegram
        _send_telegram_message(
            bot_token=bot_token, chat_id=chat_id, text=reply, parse_mode="Markdown"
        )

        return jsonify({"status": "ok", "reply_sent": True}), 200

    except Exception as e:
        logger.error(
            "Error processing Telegram message from chat %s: %s",
            chat_id,
            e,
            exc_info=True,
        )
        # Try to send an error response to the user
        try:
            _send_telegram_message(
                bot_token=bot_token,
                chat_id=chat_id,
                text="Sorry, an error occurred while processing your message. Please try again later.",
            )
        except Exception:
            logger.error("Failed to send error message to Telegram", exc_info=True)
        return jsonify({"status": "error", "message": "Processing failed"}), 500
