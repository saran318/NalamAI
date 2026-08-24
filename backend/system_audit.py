import os
import sys
import json
import time
from dotenv import load_dotenv

load_dotenv()
from app import create_app
from app.config import config
from app.utils.chunker import chunk_text
from app.services.faiss_service import faiss_service

app = create_app()
client = app.test_client()

print("====================================")
print("NALAMAI SYSTEM AUDIT STARTED")
print("====================================")

# 1. Config & Environment Validation
print("\n[1] Validating Configuration")
assert config.MOCK_MODE is False, "MOCK_MODE is true, expecting false for real audit"
assert config.RAG_MODE == "real", f"RAG_MODE is {config.RAG_MODE}, expecting 'real'"
assert config.GEMINI_API_KEY, "Missing GEMINI_API_KEY"
assert config.NVIDIA_API_KEY, "Missing NVIDIA_API_KEY"
print("✓ Config looks secure and correct.")

# 2. Flask Health Check
print("\n[2] Validating Flask Health Route")
res = client.get("/health")
assert res.status_code == 200
data = res.get_json()
assert data.get("status") == "healthy", f"Expected status 'healthy', got {data}"
print("✓ /health endpoint is operational.")

# 3. Chunker Boundary
print("\n[3] Validating Chunker Boundary")
empty_chunks = chunk_text("")
assert len(empty_chunks) == 0, "Chunker failed on empty text"
short_chunks = chunk_text("A very short text.")
assert len(short_chunks) == 1, "Chunker failed on short text"
print("✓ Chunker handles boundaries correctly.")

# 4. FAISS Integrity
print("\n[4] Validating FAISS Integrity")
# Ensure the index loaded on startup
assert faiss_service.index is not None, "FAISS index did not load"
assert len(faiss_service.metadata) > 0, "FAISS metadata is empty"
assert faiss_service.index.ntotal == len(faiss_service.metadata), "FAISS count mismatch"
assert faiss_service.dimension == 1024, "FAISS expected dim 1024"
print(f"✓ FAISS loaded successfully with {faiss_service.index.ntotal} vectors.")

# 5. API E2E Error Handling
print("\n[5] Validating API Error Handling")
res = client.post("/api/chat", json={})
assert res.status_code == 400
res = client.post("/api/chat", json={"message": ""})
assert res.status_code == 400
res = client.post("/api/chat", data="not json", content_type="application/json")
assert res.status_code == 400
print("✓ API rejects malformed requests cleanly.")

# 6. E2E RAG & Gemini Retrieval
print("\n[6] Validating E2E Multilingual RAG")

queries = [
    ("English Dengue", {"message": "What are the common symptoms of dengue?", "lang": "en"}),
    ("Tamil Dengue", {"message": "டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?", "lang": "ta"}),
    ("Tanglish Dengue", {"message": "Dengue oda symptoms enna?", "lang": "ta"}),
    ("Unrelated", {"message": "How do I repair a broken car engine?", "lang": "en"})
]

for label, payload in queries:
    print(f"  Testing {label}...")
    res = client.post("/api/chat", json=payload)
    if res.status_code != 200:
        print(f"    ❌ Error: {res.status_code} - {res.get_json()}")
        continue
    data = res.get_json()
    assert "reply" in data
    assert "sources" in data
    
    # Validation checks
    sources = data["sources"]
    reply = data["reply"]
    if "Unrelated" in label:
        if len(sources) > 0:
             print(f"    ⚠️ Warning: Unrelated query returned sources: {[s['title'] for s in sources]}")
        else:
             print("    ✓ Handled unrelated query correctly (no sources).")
    else:
        if len(sources) == 0:
            print(f"    ❌ Failed: No sources returned for {label}. Response data: {data}")
            assert False, f"Expected sources for {label}"
        print(f"    ✓ Retrieved {len(sources)} sources. Reply excerpt: {reply[:30]}...")
    
    # Sleep to respect rate limits
    time.sleep(4)

print("\n====================================")
print("AUDIT COMPLETE")
print("====================================")
