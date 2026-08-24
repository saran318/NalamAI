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
