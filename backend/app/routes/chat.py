from flask import Blueprint, jsonify, request
from flask import current_app

from app.schemas.chat_schema import validate_chat_payload

chat_bp = Blueprint("chat", __name__, url_prefix="/api")


class ChatService:
    @staticmethod
    def process_message(message: str, language: str) -> dict:
        from app.services.chat_service import process_message as _process_message

        return _process_message(message=message, language=language)


@chat_bp.post("/chat")
def chat():
    # Rate limiting is applied via before_request middleware
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    try:
        validated = validate_chat_payload(payload)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    try:
        result = ChatService.process_message(validated["message"], validated["lang"])
    except Exception:
        return jsonify({"error": "Unable to process the chat request."}), 500

    if not isinstance(result, dict):
        return jsonify({"error": "Unable to process the chat request."}), 500

    return jsonify(result), 200


@chat_bp.post("/chat/stream")
def chat_stream():
    from flask import Response, stream_with_context

    # Rate limiting is applied via before_request middleware
    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    try:
        validated = validate_chat_payload(payload)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    def generate():
        from app.services.chat_service import (
            process_message_stream as _process_message_stream,
        )

        try:
            for chunk in _process_message_stream(
                validated["message"], validated["lang"]
            ):
                yield f"data: {chunk}\n"
        except Exception:
            import json

            current_app.logger.exception("Error while streaming chat response")
            yield f"data: {json.dumps({'type': 'error', 'error': 'Unable to process the chat request.'})}\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")
