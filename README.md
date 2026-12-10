# INSIGHT 360 - AI-Powered Visual Data Analytics and Agentic Business Intelligence Platform

Transforming business data into intelligent decisions. INSIGHT 360 takes a CSV or
Excel file through one connected workflow: prepare, explore, predict, understand,
act. It supports four business domains out of the box - retail, finance,
inventory and supply chain.

## What the platform does

| Area | What you get | Where |
| --- | --- | --- |
| Data upload and cleaning | CSV/Excel upload, validation, missing values, duplicates, type conversion, dataset metadata | `pages/upload.py`, `pages/cleaning.py`, `modules/data_processing/`, `modules/dataset_management/` |
| Analytics and visualisation | Data profiling, descriptive statistics, correlation heatmap, domain KPIs, plain-language insights, chart recommendations, interactive filters | `modules/analytics/`, `modules/visualization/`, `pages/dashboard.py` |
| Predictive analytics | Regression, classification, clustering and forecasting with model comparison (MAE, MSE, RMSE, R2, accuracy, precision, recall, F1, silhouette, MAPE) | `modules/machine_learning/engine.py`, `pages/prediction.py` |
| AI Agent | Natural-language questions answered through eight approved analytical tools, with the tool calls shown | `modules/ai/agent.py`, `pages/ai_assistant.py` |
| Anomaly detection | Isolation Forest and Local Outlier Factor, each flagged record explained | `modules/ai/anomaly_detection.py` |
| Explainable AI | SHAP feature importance and single-prediction explanations | `modules/ai/explainability.py`, `pages/insights.py` |
| Research evaluation | Experiments 1 to 6 with recorded results | `research/`, `modules/visualization/chart_evaluation.py` |

The React dashboard under `src/` is the frontend for the same backend API.

## Quick start

```bash
pip install -r requirements.txt

# Streamlit app (all the analytics, ML, AI and explainability pages)
streamlit run app.py

# FastAPI backend (for the React frontend and the API docs)
uvicorn backend.app.main:app --reload
# then open http://127.0.0.1:8000/docs
```

Python 3.10 or newer. The four sample datasets are in `datasets/`.

## AI Agent setup

The agent is the only feature that needs a key. Groq is the default provider
because it has a free tier; OpenAI works the same way, since both speak the
OpenAI chat completions API. The key is read from the environment only - never
from code, the frontend or the repository:

```bash
cp .env.example .env
# then set GROQ_API_KEY in .env, or:
export GROQ_API_KEY=gsk_...
```

| Variable | Purpose | Default |
| --- | --- | --- |
| `GROQ_API_KEY` | Groq key (default provider) | none |
| `OPENAI_API_KEY` | OpenAI key (alternative provider) | none |
| `LLM_API_KEY` | provider-neutral key, used if both above are empty | none |
| `LLM_PROVIDER` | `groq` or `openai` | whichever key is set |
| `LLM_MODEL` | model name | `llama-3.3-70b-versatile` (Groq), `gpt-4o-mini` (OpenAI) |
| `LLM_BASE_URL` | any OpenAI-compatible base URL | the provider's |
| `LLM_TIMEOUT` | request timeout in seconds | `60` |

To use OpenAI instead: set `OPENAI_API_KEY` and `LLM_PROVIDER=openai`.
Without any key the AI Assistant page explains what to set and the rest of the
platform works normally.

The agent cannot run code or SQL. It selects one of eight approved tools
(`profile_dataset`, `descriptive_statistics`, `correlation_analysis`,
`domain_kpis`, `recommend_charts`, `build_chart`, `generate_insights`,
`available_filters`), the backend runs it on the active dataset, and the answer
is written from those results. See `docs/API/ai_agent.md`.

## Tests

```bash
python -m pytest
```

Covers profiling and analytics, domain KPIs, chart recommendation, preprocessing,
dataset management, the ML engine, the AI agent guardrails, anomaly detection,
explainability, and the API routes.

## Experiments

| Experiment | Command | Result |
| --- | --- | --- |
| 1 - Intelligent visualisation | `python -m modules.visualization.chart_evaluation` | A suitable chart appears in the top 5 for 40% of 20 tasks (previous recommender 15%) and in the top 10 for 75% (single default chart 10%) |
| 2 - AI Agent evaluation | `python -m research.experiment2_agent_evaluation` | Protocol in place; needs a valid LLM key to produce numbers |
| 3 - Predictive analytics | `python -m research.experiment3_ml_comparison` | Per-task algorithm comparison, see `research/benchmark_results/` |
| 4 - Anomaly detection | `python -m research.experiment4_anomaly_detection` | LOF F1 0.70 vs Isolation Forest 0.61 on injected anomalies across four domains |
| 5 - Explainable AI | `python -m research.experiment5_explainability` | SHAP attribution stability: Spearman 0.96 (regression) and 1.00 (classification) across subsamples |
| 6 - Multi-domain | `python -m research.experiment6_multidomain` | Full analytics pass in about 35 ms per dataset across all four domains |

Run experiments 3 to 6 together with `python -m research.run_experiments`.
Results are written to `research/benchmark_results/`.

## Project structure

```
app.py                     Streamlit entry point and navigation
pages/                     Streamlit pages: home, upload, cleaning, dashboard, prediction, ai_assistant, insights, reports
backend/app/               FastAPI app: api/ routers, services/, core/, schemas/
modules/analytics/         Profiling, statistics, correlation, domain KPIs, insights
modules/visualization/     Chart recommender, charts, dashboard filters, agent tools, chart evaluation
modules/machine_learning/  ML engine, task wrappers, evaluation
modules/data_processing/   Loading, validation, preprocessing
modules/dataset_management/ Registry, storage, metadata, validation
modules/ai/                AI agent, anomaly detection, explainability
src/                       React frontend
research/                  Experiment scripts and recorded results
docs/                      API reference, architecture, testing, usability plan, integration checkpoints
tests/                     pytest suite
```

## Documentation

- `docs/API/ai_agent.md` - AI Agent endpoints and configuration
- `docs/API/intelligence.md` - anomaly detection and explainability endpoints
- `docs/API/agent_tools.md` - the eight approved analytical tools
- `docs/integration_checkpoints.md` - what was verified on main and what is still open
- `docs/usability/evaluation_plan.md` - usability tasks, questionnaire and SUS
- `docs/architecture.md`, `docs/testing.md`, `docs/milestones.md`

## Known limitations

- Role-based access control is not implemented (`backend/app/api/auth.py` is a placeholder).
- The React Reports and Settings pages and the React AI Insights page are not built yet; the Streamlit pages cover the same ground.
- Forecasting uses a naive and a moving-average baseline rather than a seasonal model.
