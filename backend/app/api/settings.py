"""Platform settings and configuration state (Member 1 Settings page).

Reports what the running platform actually has: supported domains, registered
datasets, the AI provider in use (never the key), anomaly methods, SHAP
availability and the role catalogue the API enforces.
"""
from fastapi import APIRouter

from backend.app.core.security import Role, permissions_for
from backend.app.services.dataset_service import DatasetService
from modules.ai import agent
from modules.ai.anomaly_detection import METHODS
from modules.ai.explainability import shap_available

router = APIRouter(prefix="/api/settings", tags=["settings"])

_service = DatasetService()


@router.get("/status")
def status():
    """Configuration state for the Settings page."""
    domains = _service.list_domains()
    datasets = _service.list_datasets()
    llm = agent.status()
    return {
        "platform": {
            "name": "INSIGHT 360",
            "api": "AI-Powered Visual Data Analytics",
        },
        "domains": [
            {
                "domain": item["domain"],
                "name": item.get("display_name", item["domain"]),
                "required_columns": item.get("required_columns", []),
            }
            for item in domains
        ],
        "datasets": {
            "count": len(datasets),
            "items": [
                {
                    "dataset_id": item["dataset_id"],
                    "domain": item.get("domain"),
                    "name": item.get("name", item["dataset_id"]),
                    "is_builtin": bool(item.get("is_builtin")),
                }
                for item in datasets
            ],
        },
        "llm": {
            "provider": llm.get("provider"),
            "model": llm.get("model"),
            "base_url": llm.get("base_url"),
            "api_key_env": llm.get("api_key_env"),
            "configured": bool(llm.get("configured")),
            "tools": llm.get("tools"),
        },
        "anomaly": {
            "methods": list(METHODS),
            "shap_available": bool(shap_available()),
        },
        "roles": [
            {"role": role.value, "permissions": permissions_for(role)}
            for role in Role
        ],
    }
