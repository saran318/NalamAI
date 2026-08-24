import os
import time
from dotenv import load_dotenv

load_dotenv()
from app import create_app
from app.config import config

print(f"Loaded Primary Gemini Model: {config.GEMINI_MODEL}")
print(f"Loaded Groq Model: {config.GROQ_MODEL}")

app = create_app()
client = app.test_client()

queries = [
    ("English", "What are the common symptoms of dengue?"),
    ("Tamil", "டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?")
]

print("\n--- E2E CHAT WITH REAL API KEYS ---")
for lang_label, message in queries:
    print(f"\nTesting {lang_label} query: {message}")
    payload = {"message": message, "lang": "ta" if lang_label == "Tamil" else "en"}
    
    start_time = time.time()
    res = client.post("/api/chat", json=payload)
    latency = time.time() - start_time
    
    if res.status_code == 200:
        data = res.get_json()
        print(f"✓ SUCCESS ({latency:.2f}s)")
        print(f"Sources retrieved: {[s['title'] for s in data.get('sources', [])]}")
        print(f"Reply Preview: {data['reply'][:200]}...")
    else:
        print(f"❌ FAILED with status {res.status_code}")
        print(res.get_json())
    
    time.sleep(1) # Prevent rate limits
