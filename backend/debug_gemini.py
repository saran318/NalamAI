import os
from google import genai
from dotenv import load_dotenv
load_dotenv()

key2 = os.environ.get("GEMINI_API_KEY_2")
client = genai.Client(api_key=key2)

try:
    res = client.models.generate_content(
        model="gemini-2.0-flash",
        contents="Say hi"
    )
    print("gemini-2.0-flash SUCCESS:", res.text)
except Exception as e:
    print("gemini-2.0-flash FAILED:", e)

try:
    res = client.models.generate_content(
        model="gemini-1.5-pro",
        contents="Say hi"
    )
    print("gemini-1.5-pro SUCCESS:", res.text)
except Exception as e:
    print("gemini-1.5-pro FAILED:", e)
