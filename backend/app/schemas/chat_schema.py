"""Reusable validation helpers for chat requests."""

MAX_MESSAGE_LENGTH = 2000
ALLOWED_LANGS = {"en", "ta"}


class ValidationError(ValueError):
    """Raised when a chat request payload is invalid."""


def normalize_language(lang):
    if lang is None:
        return "en"
    if not isinstance(lang, str):
        raise ValidationError("Field 'lang' must be a string.")

    normalized = lang.strip().lower()
    if normalized not in ALLOWED_LANGS:
        raise ValidationError("Field 'lang' must be one of: en, ta.")
    return normalized


def validate_chat_payload(payload):
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    if "message" not in payload:
        raise ValidationError("Field 'message' is required.")

    message = payload["message"]
    if not isinstance(message, str):
        raise ValidationError("Field 'message' must be a string.")

    trimmed = message.strip()
    if not trimmed:
        raise ValidationError("Field 'message' cannot be empty or whitespace only.")

    if len(message) > MAX_MESSAGE_LENGTH:
        raise ValidationError(f"Field 'message' cannot exceed {MAX_MESSAGE_LENGTH} characters.")

    lang = normalize_language(payload.get("lang", "en"))

    return {"message": message, "lang": lang}
