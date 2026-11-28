import os
import sys

# Ensure repo root is on sys.path so data_pipeline can be imported in pytest
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

# Ensure MOCK_MODE is true for all tests (mocks the LLM providers)
os.environ["MOCK_MODE"] = "true"

import pytest

from app import create_app


@pytest.fixture(autouse=True)
def set_telegram_env():
    """Set Telegram env vars for tests."""
    os.environ["TELEGRAM_BOT_TOKEN"] = "test_bot_token"
    os.environ["TELEGRAM_WEBHOOK_SECRET_TOKEN"] = ""
    yield
    # Clean up after test
    os.environ.pop("TELEGRAM_BOT_TOKEN", None)
    os.environ.pop("TELEGRAM_WEBHOOK_SECRET_TOKEN", None)


@pytest.fixture
def client():
    app = create_app()
    with app.test_client() as test_client:
        yield test_client
