"""Runtime settings read from environment variables (Member 2 / Member 6).

API keys are only ever read from the environment, never from code, the
frontend, or the repository. Copy `.env.example` to `.env` and fill it in, or
export the variables in the shell before starting the app.

    LLM_API_KEY    API key for the LLM provider (required for the AI Agent)
    LLM_MODEL      model name (default: gpt-4o-mini)
    LLM_BASE_URL   OpenAI-compatible base URL (default: https://api.openai.com/v1)
    LLM_TIMEOUT    request timeout in seconds (default: 60)
"""
import os

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-4o-mini"
API_KEY_ENV = "LLM_API_KEY"


def _env(*names: str) -> str:
    """First non-empty value among the given environment variables."""
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return ""


def llm_api_key() -> str:
    """The LLM API key, from LLM_API_KEY or OPENAI_API_KEY."""
    return _env(API_KEY_ENV, "OPENAI_API_KEY")


def llm_model() -> str:
    return _env("LLM_MODEL") or DEFAULT_MODEL


def llm_base_url() -> str:
    return (_env("LLM_BASE_URL") or DEFAULT_BASE_URL).rstrip("/")


def llm_timeout() -> float:
    try:
        return float(_env("LLM_TIMEOUT") or 60)
    except ValueError:
        return 60.0


def llm_settings() -> dict:
    """Safe summary for status endpoints. Never includes the key itself."""
    return {
        "configured": bool(llm_api_key()),
        "model": llm_model(),
        "base_url": llm_base_url(),
        "api_key_env": API_KEY_ENV,
        "timeout_seconds": llm_timeout(),
    }
