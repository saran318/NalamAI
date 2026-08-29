from app.config import config
import logging

logger = logging.getLogger(__name__)

def generate_response(prompt: str, language: str, api_key: str = None) -> str:
    """
    Generates a response using the Gemini API.
    Supports MOCK_MODE for testing without credentials.
    Accepts an api_key to support fallback cycling.
    """
    if config.MOCK_MODE:
        return f"[MOCK_MODE ON] Mock response to prompt in language '{language}'."

    # Default to GEMINI_API_KEY_1 if not explicitly passed
    active_key = api_key or config.GEMINI_API_KEY_1

    if not active_key:
        raise ValueError("GEMINI_API_KEY is missing but MOCK_MODE is disabled.")
    
    # Lazy import to prevent hard crash if the SDK is missing during mock-mode scenarios
    try:
        from google import genai
    except ImportError as e:
        logger.error("google-genai SDK is not installed.")
        raise RuntimeError("Gemini SDK (google-genai) is unavailable in real mode.") from e
    
    try:
        client = genai.Client(api_key=active_key)
        response = client.models.generate_content(
            model=config.GEMINI_MODEL,
            contents=prompt
        )
        
        if not response or not response.text:
            raise ValueError("Empty or unusable model response received from Gemini.")
            
        return response.text
    except Exception as e:
        logger.error(f"Gemini API failure: {e}")
        raise RuntimeError(f"Failed to generate response from Gemini API: {e}") from e

def generate_response_stream(prompt: str, language: str, api_key: str = None):
    """
    Generates a streaming response using the Gemini API.
    Yields chunks of text as they arrive.
    """
    if config.MOCK_MODE:
        import time
        mock_text = f"[MOCK_MODE ON] Mock response to prompt in language '{language}'."
        for word in mock_text.split():
            yield word + " "
            time.sleep(0.1)
        return

    active_key = api_key or config.GEMINI_API_KEY_1

    if not active_key:
        raise ValueError("GEMINI_API_KEY is missing but MOCK_MODE is disabled.")
    
    try:
        from google import genai
    except ImportError as e:
        logger.error("google-genai SDK is not installed.")
        raise RuntimeError("Gemini SDK (google-genai) is unavailable in real mode.") from e
    
    try:
        client = genai.Client(api_key=active_key)
        response_stream = client.models.generate_content_stream(
            model=config.GEMINI_MODEL,
            contents=prompt
        )
        
        for chunk in response_stream:
            if chunk.text:
                yield chunk.text
    except Exception as e:
        logger.error(f"Gemini API streaming failure: {e}")
        raise RuntimeError(f"Failed to stream response from Gemini API: {e}") from e
