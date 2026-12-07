"""AI Agent tool endpoints.

The AI Agent (Member 6) integrates the LLM. These endpoints are the controlled
analytical layer it calls: a list of approved tool schemas for the LLM prompt,
and a single call endpoint that runs one approved tool on an uploaded dataset.
The LLM never executes arbitrary code; every answer can be grounded in the
returned values or charts.
"""
import io
import json

import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from modules.visualization.agent_tools import call_tool, tool_schemas

router = APIRouter(prefix="/api/agent", tags=["ai-agent-tools"])


@router.get("/tools")
def list_tools():
    """Approved analytical tools, as function-calling schemas for the LLM."""
    return {"tools": tool_schemas()}


@router.post("/tools/call")
async def call(
    file: UploadFile = File(...),
    tool: str = Form(..., description="Name of an approved tool from /api/agent/tools"),
    arguments: str = Form("{}", description="JSON object of tool arguments"),
):
    """Run one approved analytical tool on the uploaded CSV dataset."""
    try:
        df = pd.read_csv(io.BytesIO(await file.read()))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read CSV: {exc}")
    try:
        args = json.loads(arguments) if arguments else {}
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="arguments must be valid JSON")
    if not isinstance(args, dict):
        raise HTTPException(status_code=400, detail="arguments must be a JSON object")
    try:
        return call_tool(df, tool, args)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
