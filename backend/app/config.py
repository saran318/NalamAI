import os

class Config:
    GEMINI_API_KEY_1 = os.environ.get("GEMINI_API_KEY_1", "")
    GEMINI_API_KEY_2 = os.environ.get("GEMINI_API_KEY_2", "")
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
    GROQ_MODEL = os.environ.get("GROQ_MODEL", "groq/compound")
    GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.6-flash")
    MOCK_MODE = os.environ.get("MOCK_MODE", "false").lower() in ("true", "1", "yes")
    RAG_MODE = os.environ.get("RAG_MODE", "mock")
    RAG_TOP_K = int(os.environ.get("RAG_TOP_K", "5"))
    
    NVIDIA_API_KEY = os.environ.get("NVIDIA_API_KEY", "")
    NVIDIA_BASE_URL = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
    NVIDIA_EMBEDDING_MODEL = os.environ.get("NVIDIA_EMBEDDING_MODEL", "nvidia/llama-nemotron-embed-1b-v2")

config = Config()
