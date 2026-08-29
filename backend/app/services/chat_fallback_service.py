import logging
from app.config import config
from app.services import gemini_service
from app.services import groq_service

logger = logging.getLogger(__name__)

def generate_response_with_fallback(prompt: str, language: str) -> dict:
    """
    Orchestrates the chat provider fallback logic.
    Sequence:
    1. Gemini (Key 1)
    2. Gemini (Key 2)
    3. Groq
    """
    
    # 1. Try Primary Gemini Key
    try:
        logger.info("Attempting primary Gemini provider (Key 1)...")
        reply = gemini_service.generate_response(prompt=prompt, language=language, api_key=config.GEMINI_API_KEY_1)
        return {
            "response": reply,
            "provider": "gemini",
            "model": config.GEMINI_MODEL,
            "is_fallback": False
        }
    except Exception as e:
        logger.warning(f"Primary Gemini Key 1 failed: {e}")

    # 2. Try Secondary Gemini Key
    if config.GEMINI_API_KEY_2:
        try:
            logger.info("Attempting secondary Gemini provider (Key 2)...")
            reply = gemini_service.generate_response(prompt=prompt, language=language, api_key=config.GEMINI_API_KEY_2)
            return {
                "response": reply,
                "provider": "gemini",
                "model": config.GEMINI_MODEL,
                "is_fallback": True,
                "note": "Using Secondary Gemini Key"
            }
        except Exception as e:
            logger.warning(f"Secondary Gemini Key 2 failed: {e}")
    else:
        logger.info("No secondary Gemini key configured. Skipping.")

    # 3. Try Groq Fallback
    try:
        logger.info("Attempting Groq provider fallback...")
        reply = groq_service.generate_response(prompt=prompt, language=language)
        return {
            "response": reply,
            "provider": "groq",
            "model": config.GROQ_MODEL,
            "is_fallback": True
        }
    except Exception as e:
        logger.error(f"Groq Fallback failed: {e}")
        
    # If all fail, raise a controlled exception
    raise RuntimeError("All configured chat providers (Gemini Primary, Gemini Secondary, Groq Fallback) failed to generate a response.")

def generate_response_stream_with_fallback(prompt: str, language: str):
    """
    Orchestrates the chat provider fallback logic for streaming.
    Yields text chunks. If the primary stream fails before yielding anything, it falls back.
    If it fails mid-stream, the stream is broken (handled gracefully by frontend).
    """
    
    # Try Primary Gemini Key
    logger.info("Attempting primary Gemini provider (Key 1) for streaming...")
    try:
        stream = gemini_service.generate_response_stream(prompt=prompt, language=language, api_key=config.GEMINI_API_KEY_1)
        first_chunk = next(stream)
        yield first_chunk
        yield from stream
        return
    except Exception as e:
        logger.warning(f"Primary Gemini Key 1 streaming failed: {e}")

    # Try Secondary Gemini Key
    if config.GEMINI_API_KEY_2:
        logger.info("Attempting secondary Gemini provider (Key 2) for streaming...")
        try:
            stream = gemini_service.generate_response_stream(prompt=prompt, language=language, api_key=config.GEMINI_API_KEY_2)
            first_chunk = next(stream)
            yield first_chunk
            yield from stream
            return
        except Exception as e:
            logger.warning(f"Secondary Gemini Key 2 streaming failed: {e}")

    # Try Groq Fallback
    logger.info("Attempting Groq provider fallback for streaming...")
    try:
        stream = groq_service.generate_response_stream(prompt=prompt, language=language)
        first_chunk = next(stream)
        yield first_chunk
        yield from stream
        return
    except Exception as e:
        logger.error(f"Groq Fallback streaming failed: {e}")

    # If all fail
    raise RuntimeError("All configured chat providers failed to generate a streaming response.")
