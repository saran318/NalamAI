"""
Flask application factory and setup.
"""
from flask import Flask
from flask_cors import CORS
import logging

from app.config import config
from app.routes.health import health_bp
from app.routes.chat import chat_bp
from app.services.faiss_service import faiss_service

logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    
    # Initialize CORS for all domains to support local development
    CORS(app)
    
    # Load RAG FAISS index on startup if in real mode
    if config.RAG_MODE == "real":
        logger.info("Initializing Real RAG Mode...")
        success = faiss_service.load_index()
        if not success:
            raise RuntimeError("RAG_MODE is 'real' but the FAISS index could not be loaded. Please build the index first.")
        logger.info("Real RAG Mode initialized successfully.")
    
    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(chat_bp)
    
    return app
