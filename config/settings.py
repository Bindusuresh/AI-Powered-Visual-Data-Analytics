"""Runtime settings read from environment variables (Member 2 / Member 6).

API keys are only ever read from the environment, never from code, the
frontend, or the repository. Copy `.env.example` to `.env` and fill it in, or
export the variables in the shell before starting the app.

The LLM provider is any OpenAI-compatible chat completions endpoint. Groq is
the default because it has a free tier; OpenAI works the same way.

    GROQ_API_KEY     Groq API key (default provider)
    OPENAI_API_KEY   OpenAI API key (alternative provider)
    LLM_API_KEY      provider-neutral key, used when the two above are empty
    LLM_PROVIDER     "groq" or "openai" (default: whichever key is set)
    LLM_MODEL        model name (default: llama-3.3-70b-versatile on Groq,
                     gpt-4o-mini on OpenAI)
    LLM_BASE_URL     OpenAI-compatible base URL (default: the provider's)
    LLM_TIMEOUT      request timeout in seconds (default: 60)
"""
import os

PROVIDERS = {
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama-3.3-70b-versatile",
        "key_env": "GROQ_API_KEY",
    },
    "openai": {
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o-mini",
        "key_env": "OPENAI_API_KEY",
    },
}
DEFAULT_PROVIDER = "groq"
KEY_ENVS = ("GROQ_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY")


def _env(*names: str) -> str:
    """First non-empty value among the given environment variables."""
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return ""


def llm_api_key() -> str:
    """The LLM API key, from GROQ_API_KEY, LLM_API_KEY or OPENAI_API_KEY."""
    return _env(*KEY_ENVS)


def llm_provider() -> str:
    """Explicit LLM_PROVIDER, else the provider whose key is set."""
    explicit = _env("LLM_PROVIDER").lower()
    if explicit in PROVIDERS:
        return explicit
    if _env("GROQ_API_KEY"):
        return "groq"
    if _env("OPENAI_API_KEY"):
        return "openai"
    return DEFAULT_PROVIDER


def llm_model() -> str:
    return _env("LLM_MODEL") or PROVIDERS[llm_provider()]["model"]


def llm_base_url() -> str:
    return (_env("LLM_BASE_URL") or PROVIDERS[llm_provider()]["base_url"]).rstrip("/")


def llm_timeout() -> float:
    try:
        return float(_env("LLM_TIMEOUT") or 60)
    except ValueError:
        return 60.0


def llm_settings() -> dict:
    """Safe summary for status endpoints. Never includes the key itself."""
    provider = llm_provider()
    return {
        "configured": bool(llm_api_key()),
        "provider": provider,
        "model": llm_model(),
        "base_url": llm_base_url(),
        "api_key_env": PROVIDERS[provider]["key_env"],
        "timeout_seconds": llm_timeout(),
    }
