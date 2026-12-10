"""FastAPI entry point. Run from the repo root: uvicorn backend.app.main:app --reload"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import (
    agent_tools,
    ai_assistant,
    datasets,
    domain_analytics,
    intelligence,
    ml,
    preprocessing,
    profiling,
    visualization,
)
app = FastAPI(title="AI-Powered Visual Data Analytics API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profiling.router)
app.include_router(visualization.router)
app.include_router(domain_analytics.router)
app.include_router(agent_tools.router)
app.include_router(ai_assistant.router)
app.include_router(intelligence.router)
app.include_router(ml.router)
app.include_router(datasets.router)
app.include_router(preprocessing.router)

@app.get("/api/health")
def health():
    return {"status": "ok"}
