import os
import time
import requests
import logging
from typing import List

logger = logging.getLogger(__name__)

URL = "https://api.jina.ai/v1/embeddings"

def get_jina_embeddings(texts: List[str], model_id: str, task: str = "retrieval.passage") -> dict:
    """
    Isolated evaluation function to get embeddings from Jina API.
    Does not modify production dependencies.
    """
    api_key = os.getenv("JINA_API_KEY")
    if not api_key:
        raise ValueError("JINA_API_KEY is missing from environment.")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    payload = {
        "model": model_id,
        "input": texts,
        "task": task
    }

    start = time.time()
    resp = requests.post(URL, headers=headers, json=payload)
    latency = time.time() - start

    if resp.status_code != 200:
        logger.error(f"Jina API error: {resp.text}")
        raise Exception(f"Jina API failed: {resp.status_code} {resp.text}")

    data = resp.json()
    embeddings = [item["embedding"] for item in data["data"]]
    
    return {
        "embeddings": embeddings,
        "latency": latency,
        "tokens": data["usage"]["total_tokens"]
    }
