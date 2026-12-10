"""AI Agent endpoints (Member 6).

The agent answers a natural-language question about an uploaded dataset using
an external LLM and the eight approved analytical tools. The API key is read
from the environment only; without it these routes answer 503 and the rest of
the platform keeps working.
"""
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.app.services.dataset_io import read_table
from modules.ai import agent

router = APIRouter(prefix="/api/agent", tags=["ai-agent"])


@router.get("/status")
def agent_status():
    """Whether the agent is configured, which model it uses, and its tool count."""
    return agent.status()


@router.post("/chat")
async def chat(
    file: UploadFile = File(...),
    question: str = Form(..., description="Natural-language question about the dataset"),
    max_steps: int = Form(agent.MAX_STEPS, description="Maximum tool calls before giving up"),
):
    """Answer a question about the uploaded dataset, grounded in tool results."""
    if not agent.is_configured():
        raise HTTPException(
            status_code=503,
            detail=(
                "The AI Agent is not configured: set LLM_API_KEY in the environment "
                "(see .env.example) and restart the API."
            ),
        )
    frame = await read_table(file)
    try:
        return agent.answer_question(frame, question, max_steps=max_steps)
    except agent.LLMNotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    except agent.LLMRequestError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except agent.AgentError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
