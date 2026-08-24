import os
import json
from dotenv import load_dotenv

load_dotenv()
from app import create_app

app = create_app()
client = app.test_client()

print("Testing NalamAI with Nemotron Embeddings...")
payload = {"message": "டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?", "lang": "ta"}

res = client.post("/api/chat", json=payload)
if res.status_code == 200:
    data = res.get_json()
    print("✓ SUCCESS!")
    print(f"Reply: {data['reply'][:100]}...")
    print(f"Sources retrieved: {[s['title'] for s in data['sources']]}")
else:
    print(f"❌ FAILED: {res.status_code}")
    print(res.get_json())
