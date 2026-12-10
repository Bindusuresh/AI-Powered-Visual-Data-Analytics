"""AI Assistant page (Member 6).

Ask a question about a dataset in plain English. The answer comes from the
LLM agent, which can only act through the eight approved analytical tools, so
every figure is grounded in the dataset and the tool steps are shown with the
answer. The page works without an API key: it then explains how to set one.
"""
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules.ai import agent
from modules.ai.agent import AgentError, LLMNotConfigured, LLMRequestError

ROOT = Path(__file__).resolve().parent.parent

SAMPLE_DATASETS = {
    "Retail": "datasets/retail/sample_sales.csv",
    "Finance": "datasets/finance/financial_transactions.csv",
    "Inventory": "datasets/inventory/inventory_management.csv",
    "Supply Chain": "datasets/supply_chain/supply_chain_shipments.csv",
}

EXAMPLES = [
    "Which products have the highest sales?",
    "Which records look unusual in this dataset?",
    "What is the monthly revenue trend?",
    "Summarise the data quality of this dataset.",
]


def load_data() -> pd.DataFrame:
    choice = st.selectbox("Dataset", ["Upload my own CSV"] + list(SAMPLE_DATASETS))
    if choice == "Upload my own CSV":
        uploaded = st.file_uploader("Upload a CSV file", type=["csv"])
        if uploaded is None:
            st.info("Upload a CSV, or pick one of the sample datasets above.")
            st.stop()
        return pd.read_csv(uploaded)
    return pd.read_csv(ROOT / SAMPLE_DATASETS[choice])


def show_answer(entry: dict) -> None:
    st.markdown(entry["answer"] or "_The model returned an empty answer._")
    for chart in entry.get("charts", []):
        try:
            st.plotly_chart(go.Figure(chart["figure"]), use_container_width=True)
        except Exception:
            st.caption("A chart was returned but could not be rendered here.")
    if entry.get("steps"):
        with st.expander(f"Tool calls ({len(entry['steps'])})"):
            for step in entry["steps"]:
                state = "ok" if step["ok"] else "failed"
                st.markdown(f"- `{step['tool']}` {step['arguments']} — {state}")


def main() -> None:
    st.title("🤖 AI Assistant")
    st.caption("Ask about your data in plain English. Answers are built from approved analytical tools.")

    status = agent.status()
    if not status["configured"]:
        st.warning(
            "The agent has no LLM key yet. Set the environment variable "
            f"`{status['api_key_env']}` (see .env.example) and restart Streamlit. "
            "Everything else in the platform works without it."
        )
    else:
        st.caption(f"Model: `{status['model']}` · {status['tools']} approved tools")

    frame = load_data()
    st.caption(f"{len(frame)} rows × {len(frame.columns)} columns")

    example = st.selectbox("Example question", ["(type my own)"] + EXAMPLES)
    default = "" if example.startswith("(") else example
    with st.form("ask"):
        question = st.text_input("Your question", value=default)
        asked = st.form_submit_button("Ask")

    history = st.session_state.setdefault("agent_history", [])
    if asked and question.strip():
        with st.spinner("Thinking through the dataset..."):
            try:
                result = agent.answer_question(frame, question)
                history.insert(0, result)
            except LLMNotConfigured as exc:
                st.error(str(exc))
            except LLMRequestError as exc:
                st.error(f"The LLM request failed: {exc}")
            except AgentError as exc:
                st.error(str(exc))
            except ValueError as exc:
                st.warning(str(exc))

    for entry in history[:5]:
        st.divider()
        show_answer(entry)

    if not history:
        st.info("Ask a question to see the answer, the tool calls behind it and any charts.")


main()
