# Integration Checkpoints (Member 7)

Every checkpoint below was verified on `main` after the listed merges. "Verified"
means the file exists, the route is registered and a test or smoke run exercised it.

## Checkpoint: 2026-12-10, after PR #9, #12, #13 and #14

| Area | Evidence | Status |
| --- | --- | --- |
| Streamlit navigation | `app.py` registers Home, Upload, Cleaning, Dashboard, Machine Learning, AI Assistant, Anomalies & Explainability, Reports | Pass (Cleaning page wired on this date) |
| FastAPI routers | `backend/app/main.py` registers profiling, visualization, domain analytics, agent tools, AI agent, intelligence, ML, datasets, preprocessing | Pass |
| Test suite | `python -m pytest` | 56 tests before this branch, 88 after |
| Upload and preprocessing | `backend/app/api/datasets.py`, `preprocessing.py`, `modules/dataset_management/` (PR #14) | Pass |
| Analytics and visualisation | `modules/analytics/*`, `modules/visualization/*`, `/api/visualization/*` | Pass |
| Predictive models | `modules/machine_learning/engine.py`, `/api/ml/*` | Pass after the default-dataset fallback fix (the committed domain datasets are used when `datasets/milestone3/` is absent) |
| AI Agent | `modules/ai/agent.py`, `/api/agent/chat` | Built and wired; live answers need a valid `OPENAI_API_KEY` |
| Anomaly detection | `modules/ai/anomaly_detection.py`, `/api/intelligence/anomalies` | Pass |
| Explainable AI | `modules/ai/explainability.py`, `/api/intelligence/explain/*` | Pass |
| Experiments | `research/experiment2..6` scripts plus `research/benchmark_results/` | Pass for 3 to 6; 2 needs an LLM key |
| React frontend | `src/` (PR #9) | Pages for upload, cleaning, analytics, visualisation and ML are wired; Reports and Settings are still placeholders in `src/App.jsx`, and `src/pages/AIInsightsPage.jsx` is an empty file |

## Workflow smoke check

Run the API and the app, then walk the documented demo path:

```bash
uvicorn backend.app.main:app --reload          # terminal 1
streamlit run app.py                           # terminal 2
```

1. Upload a sample dataset on the Upload page.
2. Open the Dashboard, apply a filter, open a recommended chart.
3. Open Machine Learning, train a model, read the comparison table.
4. Open AI Assistant and ask a question (needs a key).
5. Open Anomalies & Explainability, detect anomalies, explain a prediction.

## Known gaps

- The AI Agent has no valid LLM key in the repository, by design. Set
  `OPENAI_API_KEY` (or `LLM_API_KEY`) in the environment.
- Role-based access control is listed in the plan as "if included in the agreed
  scope" and is not implemented: `backend/app/api/auth.py` and
  `backend/app/core/security.py` are still placeholders.
- The React Reports and Settings pages and the React AI Insights page are not
  implemented yet.
