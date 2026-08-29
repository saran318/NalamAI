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

def generate_response_stream(prompt: str, language: str):
    """
    Generates a streaming response using the Groq REST API.
    """
    if config.MOCK_MODE:
        import time
        mock_text = f"[MOCK_MODE ON] Mock Groq response to prompt in language '{language}'."
        for word in mock_text.split():
            yield word + " "
            time.sleep(0.1)
        return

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
        "max_tokens": 1024,
        "stream": True
    }

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers=headers,
            json=payload,
            stream=True,
            timeout=15
        )
        response.raise_for_status()
        
        import json
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith("data: "):
                    data_str = line_str[6:]
                    if data_str == "[DONE]":
                        break
                    try:
                        data = json.loads(data_str)
                        if "choices" in data and len(data["choices"]) > 0:
                            delta = data["choices"][0].get("delta", {})
                            content = delta.get("content")
                            if content:
                                yield content
                    except json.JSONDecodeError:
                        continue
    except requests.exceptions.RequestException as e:
        logger.error(f"Groq API streaming failure: {e}")
        raise RuntimeError(f"Failed to stream response from Groq API: {e}") from e
