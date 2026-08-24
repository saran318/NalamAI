import logging
import requests
from app.config import config

logger = logging.getLogger(__name__)

def generate_response(prompt: str, language: str) -> str:
    """
    Generates a response using the Groq REST API.
    Used as a fallback when Gemini is unavailable.
    Supports MOCK_MODE for testing without credentials.
    """
    if config.MOCK_MODE:
        return f"[MOCK_MODE ON] Mock Groq response to prompt in language '{language}'."

    if not config.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is missing but MOCK_MODE is disabled.")

    headers = {
        "Authorization": f"Bearer {config.GROQ_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": config.GROQ_MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 1024
    }

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=15
        )
        response.raise_for_status()
        
        data = response.json()
        if "choices" in data and len(data["choices"]) > 0:
            return data["choices"][0]["message"]["content"]
        else:
            raise ValueError("Empty or unusable model response received from Groq.")
            
    except requests.exceptions.RequestException as e:
        logger.error(f"Groq API failure: {e}")
        raise RuntimeError(f"Failed to generate response from Groq API: {e}") from e
