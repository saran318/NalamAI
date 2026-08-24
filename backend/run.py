"""
Application entry point.
"""
import os
from app import create_app

app = create_app()

if __name__ == '__main__':
    # Support development startup appropriately, avoiding debug info in production
    debug_mode = os.environ.get("FLASK_ENV") == "development" or os.environ.get("FLASK_DEBUG") == "1"
    app.run(host="0.0.0.0", port=5000, debug=debug_mode)
