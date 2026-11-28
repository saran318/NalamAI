"""
Flask application factory and setup.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
import warnings

from app.config import config
from app.routes.health import health_bp
from app.routes.chat import chat_bp
from app.routes.telegram import telegram_bp
from werkzeug.middleware.proxy_fix import ProxyFix
from app.middleware.rate_limiter import init_rate_limiter, rate_limiter_middleware

logger = logging.getLogger(__name__)


def _get_cors_config():
    """Determine CORS origins based on FRONTEND_ORIGINS env var."""
    frontend_origins = config.FRONTEND_ORIGINS
    if frontend_origins:
        # Exact origins only - no wildcard
        origins = [o.strip() for o in frontend_origins.split(",") if o.strip()]
        return {
            "origins": origins,
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"],
            "supports_credentials": False,
        }
    else:
        # Local dev defaults
        return {
            "origins": ["http://localhost:3000", "http://127.0.0.1:3000"],
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"],
            "supports_credentials": False,
        }


def create_app():
    app = Flask(__name__)

    # Configure Flask max content length (returns 413 JSON for oversized payloads)
    app.config["MAX_CONTENT_LENGTH"] = config.MAX_CONTENT_LENGTH_BYTES

    # Apply ProxyFix if behind a reverse proxy (e.g. Nginx)
    if config.TRUST_PROXY_COUNT > 0:
        app.wsgi_app = ProxyFix(
            app.wsgi_app,
            x_for=config.TRUST_PROXY_COUNT,
            x_proto=1,
            x_host=1,
            x_prefix=1,
        )

    # Initialize CORS with dynamic origin configuration
    cors_config = _get_cors_config()
    CORS(
        app,
        origins=cors_config["origins"],
        methods=cors_config["methods"],
        allow_headers=cors_config["allow_headers"],
        supports_credentials=cors_config["supports_credentials"],
    )

    # Initialize rate limiter (stores state on the app object)
    init_rate_limiter(app)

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
    app.register_blueprint(telegram_bp, url_prefix="/telegram")

    # --- After-request security headers ---
    @app.after_request
    def add_security_headers(response):
        # Security headers on ALL routes
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Cache-Control"] = "no-store"

        # Security headers specifically on /api/* routes
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store, max-age=0, must-revalidate"
            response.headers["Pragma"] = "no-cache"

        return response

    # --- Rate limiting middleware ---
    # Apply sliding-window rate limiting to all non-OPTIONS /api/ routes
    @app.before_request
    def apply_rate_limiting():
        if request.method == "OPTIONS":
            return None
        if request.path.startswith("/api/"):
            return rate_limiter_middleware(request, app)

    # --- Safe JSON error handlers ---
    @app.errorhandler(413)
    def handle_payload_too_large(_err):
        return jsonify({"error": "Request payload is too large."}), 413

    @app.errorhandler(500)
    def handle_internal_error(_err):
        return jsonify({"error": "An internal server error occurred."}), 500

    @app.errorhandler(404)
    def handle_not_found(_err):
        return jsonify({"error": "Resource not found."}), 404

    @app.errorhandler(503)
    def handle_service_unavailable(_err):
        return jsonify({"error": "Service temporarily unavailable."}), 503

    # --- Suppress noisy warnings ---
    warnings.filterwarnings("ignore", category=UserWarning)

    return app
