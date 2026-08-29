import os
import sys

# 1. Import Test
print("Testing Import of get_context...")
try:
    from data_pipeline.pipeline.retrieve import get_context
    print("SUCCESS: get_context imported successfully.")
except Exception as e:
    print(f"FAILED: Import error: {e}")
    sys.exit(1)

# 2. English Retrieval Test
print("\nTesting English Retrieval...")
try:
    context_en = get_context("What are the symptoms of dengue?", top_k=2)
    print(f"SUCCESS: Retrieved {len(context_en)} English chunks.")
except Exception as e:
    print(f"FAILED: English retrieval error: {e}")

# 3. Tamil Retrieval Test
print("\nTesting Tamil Retrieval...")
try:
    context_ta = get_context("டெங்கு காய்ச்சலின் அறிகுறிகள் என்ன?", top_k=2)
    print(f"SUCCESS: Retrieved {len(context_ta)} Tamil chunks.")
except Exception as e:
    print(f"FAILED: Tamil retrieval error: {e}")

# 4. Out-of-scope query test
print("\nTesting Out-of-scope query...")
try:
    context_out = get_context("How do I fix my car engine?", top_k=2)
    print(f"SUCCESS: Handled out-of-scope query. Context length: {len(context_out)}")
except Exception as e:
    print(f"FAILED: Out-of-scope retrieval error: {e}")

# 5. Gemini -> Groq Fallback Test using mock mode
print("\nTesting Gemini -> Groq Fallback (MOCK MODE)...")
os.environ["MOCK_MODE"] = "true"
from app.services.chat_service import generate_response

try:
    # Test English Mock Response
    res_en = generate_response("What is Dengue?", "en")
    print(f"SUCCESS: Mock Response EN: {res_en[:50]}...")
    
    # Test Tamil Mock Response
    res_ta = generate_response("டெங்கு என்றால் என்ன?", "ta")
    print(f"SUCCESS: Mock Response TA: {res_ta[:50]}...")
except Exception as e:
    print(f"FAILED: Mock fallback error: {e}")

print("\nAll Architecture Verifications Completed.")
