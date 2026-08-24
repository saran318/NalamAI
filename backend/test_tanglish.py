import os
from dotenv import load_dotenv
load_dotenv()
from app import create_app
from app.services.chat_service import process_message

app = create_app()
with app.app_context():
    res = process_message("dengue kachal ku enna pannanum?", language="tanglish")
    print("Tanglish Reply:", res["reply"])
