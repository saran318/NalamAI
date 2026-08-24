import requests
from app.config import config
import logging
from typing import List

logger = logging.getLogger(__name__)

def embed_texts(texts: List[str], input_type: str = "passage") -> List[List[float]]:
    """
    Generates embeddings for a batch of texts using NVIDIA NIM API.
    input_type can be 'passage' (for document chunks) or 'query' (for user search).
    """
    if not texts:
        return []
        
    if config.MOCK_MODE or not config.NVIDIA_API_KEY:
        if not config.MOCK_MODE and not config.NVIDIA_API_KEY:
            raise ValueError("NVIDIA_API_KEY is missing but MOCK_MODE is disabled.")
            
        # Mock behavior: return a dummy vector of 0.0s for each text
        return [[0.0] * 1024 for _ in texts]

    url = f"{config.NVIDIA_BASE_URL.rstrip('/')}/embeddings"
    headers = {
        "Authorization": f"Bearer {config.NVIDIA_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": config.NVIDIA_EMBEDDING_MODEL,
        "input": texts,
        "input_type": input_type,
        "encoding_format": "float"
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        # Ensure order is preserved based on the returned index
        embeddings_data = sorted(data.get("data", []), key=lambda x: x.get("index", 0))
        return [item["embedding"] for item in embeddings_data]
        
    except requests.exceptions.RequestException as e:
        logger.error(f"NVIDIA Embedding API failure: {e}")
        # Never expose the API key or raw details in the exception message
        raise RuntimeError("Failed to generate embeddings from NVIDIA API.") from e

def embed_text(text: str, input_type: str = "passage") -> List[float]:
    """
    Generates an embedding for a single text.
    """
    if not text or not text.strip():
        # Handle empty text safely
        return [0.0] * 1024
        
    return embed_texts([text], input_type=input_type)[0]
