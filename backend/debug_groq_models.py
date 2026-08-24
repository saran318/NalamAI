import os
import requests
from dotenv import load_dotenv
load_dotenv()

headers = {
    "Authorization": f"Bearer {os.environ.get('GROQ_API_KEY')}",
}

res = requests.get("https://api.groq.com/openai/v1/models", headers=headers)
print(f"Status: {res.status_code}")
try:
    models = res.json()
    for m in models.get("data", []):
        print(m["id"])
except Exception as e:
    print(res.text)
