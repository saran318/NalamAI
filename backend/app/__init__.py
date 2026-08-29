"""
Flask application factory and setup.
"""
from flask import Flask
from flask_cors import CORS
import logging

from app.config import config
from app.routes.health import health_bp
from app.routes.chat import chat_bp

logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    
    # Initialize CORS for all domains to support local development
    CORS(app)
    
    # Preload the retrieval embedding model
    try:
        from data_pipeline.pipeline.retrieve import get_context
        logger.info("Preloading retrieval model...")
        get_context("warmup", top_k=1)
        logger.info("Retrieval model preloaded successfully.")
    except Exception as e:
        logger.warning(f"Could not preload retrieval model: {e}")

    # Register blueprints
    app.register_blueprint(health_bp)
    app.register_blueprint(chat_bp)
    
    return app
