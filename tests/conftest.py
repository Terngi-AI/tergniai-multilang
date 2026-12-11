"""
Shared test fixtures
"""

import os
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient

# Make the project root importable and provide dummy credentials
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
# Tests that hit upstream errors shouldn't really wait out the retry backoff
os.environ.setdefault("UPSTREAM_RETRY_BASE_DELAY", "0")
# Never read a developer's local .env during tests
os.environ["ENV_FILE"] = os.devnull
# The test suite leaves API_KEYS empty by default; local development is the only
# context where unauthenticated startup is allowed.
os.environ.setdefault("ALLOW_UNAUTHENTICATED", "true")
os.environ.setdefault("AZURE_TRANSLATOR_KEY", "test-azure-key")
os.environ.setdefault("GROQ_API_KEY", "test-groq-key")
# Keying secret for personal identifiers; the app refuses to start without it
os.environ.setdefault("HASH_SECRET", "test-hash-secret")

from main import app  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


GROQ_URL = "https://api.groq.com/openai/v1"


@pytest.fixture(autouse=True)
def reset_state(monkeypatch):
    """
    Give every test the same configuration, independent of any local .env:
    Azure with one key, and one Groq provider with one key and one model.
    Translation and detection use Azure only unless a test opts into the LLM chain.
    """
    import config
    from middleware import auth_failure_limiter, rate_limiter
    from services import conversations, feedback, usage, whatsapp
    from services.keypool import key_pool
    from services.translator import translation_cache

    monkeypatch.setattr(config, "ALLOW_UNAUTHENTICATED", True)

    monkeypatch.setattr(config, "AZURE_TRANSLATOR_KEYS", ["test-azure-key"])
    monkeypatch.setattr(
        config,
        "LLM_PROVIDERS",
        {
            "groq": config.LLMProvider(
                name="groq",
                kind="openai",
                base_url=GROQ_URL,
                api_keys=("test-groq-key",),
                models=("model-a",),
            )
        },
    )
    monkeypatch.setattr(config, "CHAT_PROVIDERS", ["groq"])
    monkeypatch.setattr(config, "AGENT_PROVIDERS", ["groq"])
    # Tests never sleep waiting for rate limits unless they opt in
    monkeypatch.setattr(config, "RATE_LIMIT_MAX_WAIT_SECONDS", 0)
    monkeypatch.setattr(config, "TRANSLATION_PROVIDERS", ["azure"])
    monkeypatch.setattr(config, "DETECTION_PROVIDERS", ["azure"])

    translation_cache.clear()
    rate_limiter.reset()
    auth_failure_limiter.reset()
    key_pool.reset()
    conversations.clear()
    whatsapp.clear()
    usage.usage_store.clear()
    feedback.limits_store.clear()
    usage.begin(None)
    yield
    translation_cache.clear()
    rate_limiter.reset()
    auth_failure_limiter.reset()
    key_pool.reset()
    conversations.clear()
    whatsapp.clear()
    usage.usage_store.clear()
    feedback.limits_store.clear()
    usage.begin(None)


@pytest_asyncio.fixture(autouse=True)
async def reset_shared_http_client():
    """Reset shared HTTP client after each test to prevent respx mock leaks."""
    yield
    from services import http
    from services.http import close_http_client

    try:
        await close_http_client()
    except RuntimeError:
        # The client was opened on a TestClient event loop that has already closed, so
        # its connections cannot be closed from here. Drop it; the next test opens a new one.
        http._client = None
