import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()

JINA_API_KEY = os.getenv("JINA_API_KEY")
MODEL_SMALL = os.getenv("JINA_EMBEDDING_MODEL_SMALL", "jina-embeddings-v5-text-small")
MODEL_NANO = os.getenv("JINA_EMBEDDING_MODEL_NANO", "jina-embeddings-v5-text-nano")
URL = "https://api.jina.ai/v1/embeddings"

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {JINA_API_KEY}"
}

def test_model(model_id, input_text, task=None):
    payload = {
        "model": model_id,
        "input": [input_text]
    }
    if task:
        # For jina-embeddings-v3 and newer, task-specific encoding is supported.
        payload["task"] = task

    start = time.time()
    resp = requests.post(URL, headers=headers, json=payload)
    latency = time.time() - start
    
    if resp.status_code != 200:
        return {"success": False, "error": resp.text, "latency": latency}
    
    data = resp.json()
    try:
        embedding = data["data"][0]["embedding"]
        dim = len(embedding)
        return {"success": True, "dim": dim, "latency": latency, "tokens": data["usage"]["total_tokens"]}
    except Exception as e:
        return {"success": False, "error": str(e), "latency": latency}

print(f"=== TESTING {MODEL_SMALL} ===")
res_small_doc = test_model(MODEL_SMALL, "This is a health document.", task="retrieval.passage")
print(f"Passage: {res_small_doc}")
res_small_query = test_model(MODEL_SMALL, "What is health?", task="retrieval.query")
print(f"Query:   {res_small_query}")

print(f"\n=== TESTING {MODEL_NANO} ===")
res_nano_doc = test_model(MODEL_NANO, "This is a health document.", task="retrieval.passage")
print(f"Passage: {res_nano_doc}")
res_nano_query = test_model(MODEL_NANO, "What is health?", task="retrieval.query")
print(f"Query:   {res_nano_query}")
