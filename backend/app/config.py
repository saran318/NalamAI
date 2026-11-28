import os


class Config:
    # CORS configuration
    # Comma-separated list of allowed frontend origins (e.g. https://your-project.web.app,https://your-project.firebaseapp.com)
    # When set, ONLY those exact origins are allowed (no wildcard).
    # When unset in local dev, default origins for localhost are used.
    FRONTEND_ORIGINS = os.environ.get("FRONTEND_ORIGINS", None)

    # Rate limiting
    RATE_LIMIT_ENABLED = os.environ.get("RATE_LIMIT_ENABLED", "true").lower() in (
        "true",
        "1",
        "yes",
    )
    RATE_LIMIT_CHAT_PER_MINUTE = int(os.environ.get("RATE_LIMIT_CHAT_PER_MINUTE", "30"))

    # Content length limit (bytes)
    MAX_CONTENT_LENGTH_BYTES = int(
        os.environ.get("MAX_CONTENT_LENGTH_BYTES", "65536")
    )  # 64 KB default

    # Trust count for proxy IP
    TRUST_PROXY_COUNT = int(os.environ.get("TRUST_PROXY_COUNT", "0"))

    # Gemini / Groq config
    GEMINI_API_KEY_1 = os.environ.get("GEMINI_API_KEY_1", "")
    GEMINI_API_KEY_2 = os.environ.get("GEMINI_API_KEY_2", "")
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
    GROQ_MODEL = os.environ.get("GROQ_MODEL", "groq/compound")
    MOCK_MODE = os.environ.get("MOCK_MODE", "false").lower() in ("true", "1", "yes")
    RAG_TOP_K = int(os.environ.get("RAG_TOP_K", "5"))


config = Config()
