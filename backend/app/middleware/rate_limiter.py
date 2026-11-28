"""Lightweight in-memory sliding-window rate limiter.

Keyed by client IP. Thread-safe via threading.Lock.
Configurable via app.config / config. State stored on the Flask app object.
"""

import threading
import time
from collections import deque
from flask import jsonify, make_response

from app.config import config


def init_rate_limiter(app):
    """Initialise the rate limiter with the Flask app object.

    Stores per-app state on ``app.rate_limiter_state`` so each
    Flask app instance has its own isolated limiter.
    """
    if hasattr(app, "rate_limiter_state"):
        return

    enabled = app.config.get("RATE_LIMIT_ENABLED", config.RATE_LIMIT_ENABLED)
    per_minute = app.config.get(
        "RATE_LIMIT_CHAT_PER_MINUTE", config.RATE_LIMIT_CHAT_PER_MINUTE
    )

    app.rate_limiter_state = {
        "enabled": enabled,
        "per_minute": per_minute,
        "window_seconds": 60,
        "client_windows": {},
        "client_locks": {},
        "global_lock": threading.Lock(),
    }


def rate_limiter_middleware(req, app):
    """Flask before-request middleware that enforces rate limiting.

    Returns a 429 JSON response with Retry-After when the client exceeds
    the per-minute limit, or None if the request is allowed.
    """
    state = getattr(app, "rate_limiter_state", None)
    if not state:
        return None

    enabled = app.config.get("RATE_LIMIT_ENABLED", state.get("enabled", True))
    if not enabled:
        return None

    limit = app.config.get(
        "RATE_LIMIT_CHAT_PER_MINUTE", state.get("per_minute", 30)
    )
    window_seconds = state["window_seconds"]
    client_ip = getattr(req, "remote_addr", None) or "0.0.0.0"

    with state["global_lock"]:
        locks = state["client_locks"]
        if client_ip not in locks:
            locks[client_ip] = threading.Lock()
        lock = locks[client_ip]

    with lock:
        windows = state["client_windows"]
        if client_ip not in windows:
            windows[client_ip] = deque()
        window = windows[client_ip]

        now = time.monotonic()
        cutoff = now - window_seconds
        while window and window[0] <= cutoff:
            window.popleft()

        if len(window) >= limit:
            retry_after = max(1, int(window_seconds - (now - window[0])))
            resp = make_response(
                jsonify({"error": "Too many requests. Please try again later."}),
                429,
            )
            resp.headers["Retry-After"] = str(retry_after)
            return resp

        window.append(now)
        return None
