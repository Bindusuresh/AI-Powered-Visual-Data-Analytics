"""AI Agent: natural-language questions over the active dataset (Member 6).

The agent talks to an external LLM through an OpenAI-compatible chat
completions API, configured only through environment variables (see
config/settings.py). It can act only through the nine approved analytical
tools in modules.visualization.agent_tools: the model chooses a tool and
arguments, the backend runs a fixed function on the dataset, and the tool
result goes back to the model. The dataset itself is never uploaded to the
model, only its schema and the tool results, so answers stay grounded in the
real data and no arbitrary code or SQL is ever executed.

Without an API key the module raises LLMNotConfigured, which the API turns
into a clear 503 so the rest of the platform keeps working.
"""
from __future__ import annotations

import json

import pandas as pd

from config.settings import (
    llm_api_key,
    llm_base_url,
    llm_model,
    llm_settings,
    llm_timeout,
)
from modules.analytics.domain_analytics import detect_domain
from modules.visualization.agent_tools import call_tool, tool_schemas

MAX_STEPS = 6
MODEL_RESULT_CHARS = 4000
PREVIEW_CHARS = 600
EMPTY_ANSWER_RETRY = (
    "Your last reply was empty. Answer the user's question now, using the tool "
    "results above, in two to four sentences. If the tools cannot answer it, "
    "say what is missing."
)

SYSTEM_PROMPT = """You are INSIGHT 360's analytical agent. You answer business questions about one uploaded dataset.

Rules:
1. Act only through the tools you are given. Never invent a column, a figure or a chart.
2. Call a tool before you state any number. Every number in your answer must come from a tool result.
   For a total, average, count, median, minimum, maximum, top-N ranking or trend over time, call
   `aggregate` with the metric, column, filters and grouping the question needs. For a question
   about a period (a month, quarter or year), pass date_column and date_bucket. Grouped and
   bucketed rows come back ranked by value, highest first, and cut to `limit` rows (default 10):
   pass the limit you need for a top-N question, and pass sort='asc' when the question is a
   time series so the periods come back in order.
3. Use the exact column names from the dataset schema you were given.
4. If the tools cannot answer the question, say what is missing instead of guessing.
5. Keep the answer short: two to four sentences, then the key figures as a short list.
6. Never write or execute code, SQL or Python.
7. If a tool returns an error, either retry with corrected arguments or tell the user what could not be computed.
"""


class AgentError(Exception):
    """Base error for the agent."""


class LLMNotConfigured(AgentError):
    """No LLM API key is configured."""


class LLMRequestError(AgentError):
    """The LLM API could not be reached or returned an error."""


class LLMEmptyResponse(LLMRequestError):
    """The LLM returned a completion with no answer text.

    A 200 response whose message is empty is not an answer. Without this guard
    the API would send back an empty success and the user would see a blank
    answer with no error, so the agent retries once and then raises this.
    """


def status() -> dict:
    """Whether the agent can run, without exposing the key."""
    settings = llm_settings()
    settings["tools"] = len(tool_schemas())
    settings["ready"] = settings["configured"]
    return settings


def is_configured() -> bool:
    return bool(llm_api_key())


def dataset_context(df: pd.DataFrame) -> str:
    """Schema summary handed to the model: columns, types, ranges, missing counts."""
    lines = [f"Dataset: {len(df)} rows, {len(df.columns)} columns."]
    try:
        domain = detect_domain(df)
    except Exception:
        domain = None
    if domain:
        lines.append(f"Detected business domain: {domain}")
    lines.append("Columns:")
    for column in df.columns:
        series = df[column]
        missing = int(series.isna().sum())
        if pd.api.types.is_numeric_dtype(series) and series.notna().any():
            low, high = series.min(), series.max()
            detail = f"numeric, range {low:,.4g} to {high:,.4g}"
        else:
            values = [str(v) for v in series.dropna().unique()[:5]]
            detail = "categorical, examples: " + ", ".join(values) if values else "empty column"
        lines.append(f"- {column}: {detail} ({missing} missing)")
    return "\n".join(lines)


def _preview(value, limit: int = PREVIEW_CHARS) -> str:
    text = json.dumps(value, default=str)
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _clip(value, limit: int = MODEL_RESULT_CHARS) -> str:
    text = json.dumps(value, default=str)
    return text if len(text) <= limit else text[: limit - 1] + "…(truncated)"


def _answer_text(message: dict) -> str:
    """The answer text of a completion, or "" when the model returned none."""
    content = message.get("content")
    return content.strip() if isinstance(content, str) else ""


def _retry_empty_completion(messages: list):
    """Ask once more after an empty completion; raise if it is empty again."""
    messages.append({"role": "assistant", "content": ""})
    messages.append({"role": "user", "content": EMPTY_ANSWER_RETRY})
    message, usage = _chat(messages, tool_schemas())
    calls = message.get("tool_calls") or []
    answer = _answer_text(message)
    if not calls and not answer:
        raise LLMEmptyResponse(
            "The model returned no answer. The question was not answered; "
            "please try again."
        )
    return message, usage, calls, answer


def _chat(messages: list, tools: list = None):
    """One chat completion call. Returns (message, usage)."""
    if not is_configured():
        raise LLMNotConfigured(
            "The AI Agent needs an LLM API key. Set LLM_API_KEY in the "
            "environment (see .env.example) and restart the app."
        )
    try:
        import httpx
    except ImportError as exc:  # pragma: no cover - dependency guard
        raise LLMRequestError("httpx is required for the AI Agent: pip install httpx") from exc

    payload = {"model": llm_model(), "messages": messages, "temperature": 0.1}
    if tools:
        payload["tools"] = [{"type": "function", "function": schema} for schema in tools]
        payload["tool_choice"] = "auto"
    url = f"{llm_base_url()}/chat/completions"
    headers = {
        "Authorization": f"Bearer {llm_api_key()}",
        "Content-Type": "application/json",
    }
    try:
        with httpx.Client(timeout=llm_timeout()) as client:
            response = client.post(url, headers=headers, json=payload)
    except Exception as exc:
        raise LLMRequestError(f"Could not reach the LLM API: {exc}") from exc

    if response.status_code == 429:
        raise LLMRequestError("The LLM API is rate limiting requests. Try again in a moment.")
    if response.status_code >= 400:
        raise LLMRequestError(
            f"The LLM API returned {response.status_code}: {response.text[:300]}"
        )
    try:
        body = response.json()
    except ValueError as exc:
        raise LLMRequestError("The LLM API returned a non-JSON response") from exc
    try:
        return body["choices"][0]["message"], body.get("usage", {}) or {}
    except (KeyError, IndexError) as exc:
        raise LLMRequestError("The LLM API response did not contain a message") from exc


def answer_question(df: pd.DataFrame, question: str, max_steps: int = MAX_STEPS) -> dict:
    """Answer a natural-language question about the dataset, grounded in tool results."""
    question = (question or "").strip()
    if not question:
        raise ValueError("Ask a question about the dataset")
    if not is_configured():
        raise LLMNotConfigured(
            "The AI Agent needs an LLM API key. Set LLM_API_KEY in the "
            "environment (see .env.example) and restart the app."
        )

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": dataset_context(df)},
        {"role": "user", "content": question},
    ]
    steps, evidence, charts = [], [], []
    usage = {}
    steps_allowed = max(1, int(max_steps))

    for _ in range(steps_allowed):
        message, usage = _chat(messages, tool_schemas())
        calls = message.get("tool_calls") or []
        answer = _answer_text(message)
        if not calls and not answer:
            message, usage, calls, answer = _retry_empty_completion(messages)
        if not calls:
            return {
                "answer": answer,
                "steps": steps,
                "evidence": evidence,
                "charts": charts,
                "model": llm_model(),
                "usage": usage,
            }

        messages.append(
            {
                "role": "assistant",
                "content": message.get("content") or "",
                "tool_calls": calls,
            }
        )
        for call in calls:
            function = call.get("function") or {}
            name = function.get("name") or ""
            raw = function.get("arguments") or "{}"
            try:
                arguments = json.loads(raw) if isinstance(raw, str) else dict(raw)
            except (json.JSONDecodeError, TypeError, ValueError):
                arguments = {}
            if not isinstance(arguments, dict):
                arguments = {}
            try:
                result = call_tool(df, name, arguments)
                ok = True
            except (KeyError, ValueError, TypeError) as exc:
                result = {"error": str(exc)}
                ok = False
            steps.append({"tool": name, "arguments": arguments, "ok": ok})
            evidence.append(
                {"tool": name, "arguments": arguments, "ok": ok, "result": _preview(result)}
            )
            inner = result.get("result") if isinstance(result, dict) else None
            if isinstance(inner, dict) and isinstance(inner.get("figure"), dict):
                charts.append({"tool": name, "figure": inner["figure"]})
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.get("id") or name,
                    "content": _clip(result),
                }
            )

    raise AgentError(
        f"The agent did not produce an answer within {steps_allowed} tool steps. "
        "Try asking a narrower question."
    )
