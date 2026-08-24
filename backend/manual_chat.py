import sys
from dotenv import load_dotenv

# Load env variables first
load_dotenv()

from app import create_app
from app.services.chat_service import process_message

app = create_app()

with app.app_context():
    print("=======================================")
    print("🤖 NalamAI Manual Chat Interface")
    print("Type 'quit' or 'exit' to stop.")
    print("=======================================")
    print("Note: Tamil text is automatically detected.")
    
    while True:
        try:
            message = input("\nYou: ").strip()
        except KeyboardInterrupt:
            break
            
        if not message:
            continue
            
        if message.lower() in ["quit", "exit"]:
            break
            
        # Very simple language detection: if it contains non-ASCII characters, assume Tamil
        language = "en"
        
        # Support explicit overrides for testing Tanglish
        if message.lower().startswith("ta:"):
            language = "ta"
            message = message[3:].strip()
        elif message.lower().startswith("en:"):
            language = "en"
            message = message[3:].strip()
        elif any(ord(c) > 127 for c in message):
            language = "ta"
            
        print("🤖 Thinking...")
        try:
            res = process_message(message, language)
            print(f"\nNalamAI: {res['reply']}")
            
            sources = [s.get('title', 'Unknown') for s in res.get('sources', [])]
            if sources:
                print(f"\n[Sources: {', '.join(sources)}]")
        except Exception as e:
            print(f"\n❌ Error: {e}")

print("\nGoodbye!")
