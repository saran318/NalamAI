import os
import requests
from dotenv import load_dotenv
load_dotenv()

headers = {
    "Authorization": f"Bearer {os.environ.get('GROQ_API_KEY')}",
    "Content-Type": "application/json"
}

payload = {
    "model": "llama-3.1-8b-instant",
    "messages": [
        {"role": "user", "content": "Test"}
    ],
    "temperature": 0.3,
    "max_tokens": 1024
}

res = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
print(f"Status: {res.status_code}")
print(f"Text: {res.text}")
