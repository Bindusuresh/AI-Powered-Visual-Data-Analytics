"""Tests for the AI Agent (Member 6).

The LLM call is stubbed, so these tests never touch the network or need a key:
they check the guardrails (no key, tool-only execution, step cap, error
handling) and that the answer comes back with its tool evidence attached.
"""
import json
from pathlib import Path

import pandas as pd
import pytest

from modules.ai import agent

DATA = Path(__file__).resolve().parents[1] / "datasets" / "retail" / "sample_sales.csv"


@pytest.fixture()
def frame() -> pd.DataFrame:
    return pd.read_csv(DATA)


@pytest.fixture()
def with_key(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test-key-not-real")
    return "test-key-not-real"


def reply(content=None, tool_calls=None):
    message = {"role": "assistant", "content": content or ""}
    if tool_calls:
        message["tool_calls"] = tool_calls
    return message, {"total_tokens": 10}


def tool_call(name: str, arguments: str, call_id: str = "call_1"):
    return {"id": call_id, "type": "function", "function": {"name": name, "arguments": arguments}}


def test_status_without_key(monkeypatch):
    for env in ("GROQ_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(env, raising=False)
    status = agent.status()
    assert status["configured"] is False
    assert status["ready"] is False
    assert status["tools"] == 9
    assert "api_key" not in status, "status must never expose the key"


def test_answer_needs_a_key(monkeypatch, frame):
    for env in ("GROQ_API_KEY", "LLM_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(env, raising=False)
    with pytest.raises(agent.LLMNotConfigured):
        agent.answer_question(frame, "Which product sells the most?")


def test_empty_question_rejected(with_key, frame):
    with pytest.raises(ValueError):
        agent.answer_question(frame, "   ")


def test_answer_is_grounded_in_tool_results(with_key, frame, monkeypatch):
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            return reply(tool_calls=[tool_call("recommend_charts", '{"max_items": 3}')])
        return reply("Laptop has the highest sales.")

    monkeypatch.setattr(agent, "_chat", fake_chat)
    result = agent.answer_question(frame, "Which product has the highest sales?")

    assert result["answer"] == "Laptop has the highest sales."
    assert result["steps"] == [
        {"tool": "recommend_charts", "arguments": {"max_items": 3}, "ok": True}
    ]
    assert result["evidence"][0]["ok"] is True
    assert "recommendations" in result["evidence"][0]["result"]
    # the tool result was handed back to the model before the final answer
    assert calls[1][-1]["role"] == "tool"


def test_unknown_tool_is_reported_not_executed(with_key, frame, monkeypatch):
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            return reply(tool_calls=[tool_call("drop_everything", "{}")])
        return reply("I could not do that with the approved tools.")

    monkeypatch.setattr(agent, "_chat", fake_chat)
    result = agent.answer_question(frame, "Delete the dataset")
    assert result["steps"][0]["ok"] is False
    assert "Unknown tool" in result["evidence"][0]["result"]


def test_bad_arguments_are_reported(with_key, frame, monkeypatch):
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            return reply(tool_calls=[tool_call("build_chart", '{"chart": "donut"}')])
        return reply("A donut chart is not supported.")

    monkeypatch.setattr(agent, "_chat", fake_chat)
    result = agent.answer_question(frame, "Draw a donut chart")
    assert result["steps"][0]["ok"] is False
    assert "chart must be one of" in result["evidence"][0]["result"]


def test_invalid_json_arguments_do_not_crash(with_key, frame, monkeypatch):
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            return reply(tool_calls=[tool_call("profile_dataset", "not json")])
        return reply("Here is the profile.")

    monkeypatch.setattr(agent, "_chat", fake_chat)
    result = agent.answer_question(frame, "Profile this dataset")
    assert result["steps"][0]["arguments"] == {}
    assert result["steps"][0]["ok"] is True


def test_step_cap_stops_a_runaway_agent(with_key, frame, monkeypatch):
    def fake_chat(messages, tools=None):
        return reply(tool_calls=[tool_call("profile_dataset", "{}")])

    monkeypatch.setattr(agent, "_chat", fake_chat)
    with pytest.raises(agent.AgentError):
        agent.answer_question(frame, "Loop forever", max_steps=3)


def test_dataset_context_lists_columns(with_key, frame):
    context = agent.dataset_context(frame)
    assert "rows" in context and "Columns:" in context
    for column in frame.columns:
        assert column in context
    assert "retail" in context.lower()

def test_agent_can_answer_an_aggregate_question(with_key, frame, monkeypatch):
    """End to end: the agent now computes a real total instead of refusing."""
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            assert any(tool["name"] == "aggregate" for tool in tools)
            return reply(tool_calls=[
                tool_call("aggregate", '{"metric": "sum", "column": "Sales"}')
            ])
        return reply("Total sales are 343,300.")

    monkeypatch.setattr(agent, "_chat", fake_chat)
    result = agent.answer_question(frame, "What are total sales?")

    assert result["steps"] == [
        {"tool": "aggregate", "arguments": {"metric": "sum", "column": "Sales"}, "ok": True}
    ]
    total = str(round(float(frame["Sales"].sum()), 6))
    assert total in result["evidence"][0]["result"]
    assert result["answer"] == "Total sales are 343,300."


def test_system_prompt_points_at_the_aggregate_tool():
    assert "aggregate" in agent.SYSTEM_PROMPT


def test_empty_completion_is_retried_once(with_key, frame, monkeypatch):
    """An empty model reply is asked again, and the retry's answer is returned."""
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            return reply()  # a 200 response with no answer text
        return reply("Laptop has the highest sales.")

    monkeypatch.setattr(agent, "_chat", fake_chat)
    result = agent.answer_question(frame, "Which product has the highest sales?")

    assert result["answer"] == "Laptop has the highest sales."
    assert len(calls) == 2, "an empty completion is retried exactly once"
    # the retry tells the model its previous reply was empty
    assert calls[1][-1]["role"] == "user"
    assert "empty" in calls[1][-1]["content"].lower()


def test_empty_completion_returns_an_error_not_an_empty_answer(with_key, frame, monkeypatch):
    """Two empty replies in a row fail the request instead of returning ""."""
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        return reply("   \n  ")  # whitespace only

    monkeypatch.setattr(agent, "_chat", fake_chat)
    with pytest.raises(agent.LLMEmptyResponse) as error:
        agent.answer_question(frame, "Which product has the highest sales?")

    assert "no answer" in str(error.value).lower()
    assert len(calls) == 2, "one retry, then the request fails"


def test_empty_answer_after_tool_calls_is_an_error(with_key, frame, monkeypatch):
    """Tool calls that finish with no answer text are an error, not a blank success."""
    calls = []

    def fake_chat(messages, tools=None):
        calls.append(messages)
        if len(calls) == 1:
            return reply(tool_calls=[tool_call("profile_dataset", "{}")])
        return reply()

    monkeypatch.setattr(agent, "_chat", fake_chat)
    with pytest.raises(agent.LLMEmptyResponse):
        agent.answer_question(frame, "Profile this dataset")

    # the tool really ran before the empty answer
    assert any(message["role"] == "tool" for message in calls[-1])
