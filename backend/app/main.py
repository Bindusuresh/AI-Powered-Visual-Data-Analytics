"""FastAPI entry point. Run from the repo root: uvicorn backend.app.main:app --reload"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import (
    agent_tools,
    ai_assistant,
    auth,
    dashboard,
    datasets,
    domain_analytics,
    intelligence,
    ml,
    preprocessing,
    profiling,
    reports,
    settings as settings_api,
    visualization,
)
from backend.app.core.security import enforce_route_permission
from backend.app.database.models import init_db

app = FastAPI(title="AI-Powered Visual Data Analytics API")

# Create the user store and seed the demo accounts. Done at import time so the
# API works the same under `uvicorn --reload` and under the test client, which
# does not run startup events.
init_db()

# Role-based access control (Member 2). Registered before CORS so the CORS
# middleware stays outermost and 403 responses still carry CORS headers.
app.middleware("http")(enforce_route_permission)

app.add_middleware(
    CORSMiddleware,
    # React dev server, preview server and the loopback spellings, so the app
    # works whether it is opened as localhost or 127.0.0.1.
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
        "http://localhost:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(profiling.router)
app.include_router(visualization.router)
app.include_router(domain_analytics.router)
app.include_router(agent_tools.router)
app.include_router(ai_assistant.router)
app.include_router(intelligence.router)
app.include_router(ml.router)
app.include_router(datasets.router)
app.include_router(preprocessing.router)
app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(settings_api.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}
