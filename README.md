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
| AI Agent | Natural-language questions answered through nine approved analytical tools, with the tool calls shown | `modules/ai/agent.py`, `pages/ai_assistant.py` |
| Anomaly detection | Isolation Forest and Local Outlier Factor, each flagged record explained | `modules/ai/anomaly_detection.py` |
| Explainable AI | SHAP feature importance and single-prediction explanations | `modules/ai/explainability.py`, `pages/insights.py` |

The React dashboard under `src/` is the frontend for the same backend API.

## Quick start

```bash
pip install -r requirements.txt

# Streamlit app (all the analytics, ML, AI and explainability pages)
streamlit run app.py

# FastAPI backend (for the React frontend and the API docs)
uvicorn backend.app.main:app --reload
# then open http://127.0.0.1:8000/docs

# React dashboard (sign-in page, role-based pages)
npm install
npm run dev
# then open http://localhost:3000
```

Python 3.10 or newer. The four sample datasets are in `datasets/`.

## Signing in

The React app opens on a login page. Sign in with one of the demo accounts;
each role sees a different set of pages and the API enforces the same limits.

| Role | Username | Password |
| --- | --- | --- |
| Admin | `admin` | `Admin@123` |
| Business Analyst | `analyst` | `Analyst@123` |
| Manager | `manager` | `Manager@123` |
| Viewer | `viewer` | `Viewer@123` |

The accounts are seeded on first start (`backend/app/database/models.py`) into
`data/insight360.db`. Passwords are stored only as argon2id hashes, never in
plain text or a reversible form, and an existing account is never overwritten,
so a password changed in the app survives a restart.

How it works:

1. `POST /api/auth/login` checks the password against the stored hash and
   returns a session token.
2. The React app keeps the token and sends it as
   `Authorization: Bearer <token>` on every request.
3. The middleware in `backend/app/core/security.py` reads the role from the
   account behind the token and refuses a route the role may not use with `403`.
   A request with no valid token gets `401`. The old `X-User-Role` header is
   ignored.
4. `POST /api/auth/logout` invalidates the token on the server, and
   `POST /api/auth/password` changes the password and signs out the account's
   other sessions.

| Variable | Purpose | Default |
| --- | --- | --- |
| `INSIGHT360_DB_PATH` | SQLite file holding users and sessions | `data/insight360.db` |
| `INSIGHT360_SESSION_TTL_MINUTES` | How long a login token stays valid | `480` (8 hours) |
| `INSIGHT360_SEED_DEMO_USERS` | Set to `0` to skip the demo accounts | `1` |

Demo accounts are for showing the platform, not for production: change their
passwords (Settings page or `POST /api/auth/password`) before putting the app
anywhere public.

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
| `LLM_MODEL` | model name | `openai/gpt-oss-120b` (Groq), `gpt-4o-mini` (OpenAI) |
| `LLM_BASE_URL` | any OpenAI-compatible base URL | the provider's |
| `LLM_TIMEOUT` | request timeout in seconds | `60` |

To use OpenAI instead: set `OPENAI_API_KEY` and `LLM_PROVIDER=openai`.
Without any key the AI Assistant page explains what to set and the rest of the
platform works normally.

The agent cannot run code or SQL. It selects one of nine approved tools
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
docs/                      API reference, architecture, testing, milestones
tests/                     pytest suite
```

## Documentation

- `docs/API/ai_agent.md` - AI Agent endpoints and configuration
- `docs/API/intelligence.md` - anomaly detection and explainability endpoints
- `docs/API/agent_tools.md` - the nine approved analytical tools
- `docs/API/rbac.md` - roles, permissions and the login flow
- `docs/architecture.md`, `docs/testing.md`, `docs/milestones.md`

## Known limitations

- Logins are handled by the platform itself (argon2 hashes plus server-side
  sessions), not an external identity provider: there is no email verification,
  password reset by email, or rate limiting on the login endpoint.
- The Streamlit app (`streamlit run app.py`) does not use the login system; the
  role-based pages and sign-in are in the React dashboard and the API.
- Forecasting uses a naive and a moving-average baseline rather than a seasonal model.
