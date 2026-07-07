# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import contextlib
import os
from collections.abc import AsyncIterator

import google.auth
from a2a.server.tasks import InMemoryTaskStore
from dotenv import load_dotenv
from fastapi import FastAPI
from google.adk.cli.fast_api import get_fast_api_app
from google.adk.runners import Runner
from google.cloud import logging as google_cloud_logging

from riskbrief_agent.app_utils import services
from riskbrief_agent.app_utils.a2a import attach_a2a_routes
from riskbrief_agent.app_utils.telemetry import setup_telemetry
from riskbrief_agent.app_utils.typing import Feedback

load_dotenv()
import os
os.environ.pop("GOOGLE_GENAI_USE_ENTERPRISE", None)
setup_telemetry()
_, project_id = google.auth.default()
logging_client = google_cloud_logging.Client()
logger = logging_client.logger(__name__)
allow_origins = (
    os.getenv("ALLOW_ORIGINS", "").split(",") if os.getenv("ALLOW_ORIGINS") else None
)

AGENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    from riskbrief_agent.agent import app as adk_app
    from riskbrief_agent.agent import root_agent

    runner = Runner(
        app=adk_app,
        session_service=services.get_session_service(),
        artifact_service=services.get_artifact_service(),
        auto_create_session=True,
    )
    app.state.runner = runner
    app.state.agent_app_name = adk_app.name
    await attach_a2a_routes(
        app,
        agent=root_agent,
        runner=runner,
        task_store=InMemoryTaskStore(),
        rpc_path=f"/a2a/{adk_app.name}",
    )
    yield


app: FastAPI = get_fast_api_app(
    agents_dir=AGENT_DIR,
    web=True,
    artifact_service_uri=services.ARTIFACT_SERVICE_URI,
    allow_origins=allow_origins,
    session_service_uri=services.SESSION_SERVICE_URI,
    otel_to_cloud=False,
    lifespan=lifespan,
)
app.title = "agy-riskbrief-agents"
app.description = "API for interacting with the Agent agy-riskbrief-agents"


@app.post("/feedback")
def collect_feedback(feedback: Feedback) -> dict[str, str]:
    """Collect and log feedback.

    Args:
        feedback: The feedback data to log

    Returns:
        Success message
    """
    try:
        logger.log_struct(feedback.model_dump(), severity="INFO")
    except Exception as e:
        import logging as local_logging
        local_logging.info(f"Feedback collected (local fallback): {feedback.model_dump()}")
    return {"status": "success"}


def check_dependent_services():
    """Verify that credentials and dependencies are correctly configured without calling active endpoints."""
    status = {"vertex_ai": "configured", "mcp_server": "ready", "errors": []}
    
    # 1. Check Vertex AI / Gemini API Credentials
    use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("true", "1")
    if use_vertex:
        cred_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if cred_path and not os.path.exists(cred_path):
            status["errors"].append(f"Vertex AI credentials file not found: {cred_path}")
            status["vertex_ai"] = "missing_credentials"
        else:
            try:
                import google.auth
                google.auth.default()
            except Exception as e:
                status["errors"].append(f"Failed to load Vertex AI default credentials: {str(e)}")
                status["vertex_ai"] = "auth_error"
    else:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            status["errors"].append("GEMINI_API_KEY is not set in environment.")
            status["vertex_ai"] = "missing_api_key"
            
    # 2. Check local SEC EDGAR library availability
    try:
        import edgar
    except ImportError as e:
        status["errors"].append(f"SEC EDGAR library import failed: {str(e)}")
        status["mcp_server"] = "missing_dependency"
        
    return status

@app.get("/api/health")
def health_check():
    """Endpoint for checking api config health."""
    status = check_dependent_services()
    if status["errors"]:
        return {
            "status": "degraded",
            "vertex_ai": status["vertex_ai"],
            "mcp_server": status["mcp_server"],
            "errors": status["errors"]
        }
    return {
        "status": "healthy",
        "vertex_ai": "ready",
        "mcp_server": "ready"
    }

@app.get("/api/config")
def get_config():
    """Return default email and organization configuration."""
    return {
        "default_email": os.getenv("NEXT_PUBLIC_DEFAULT_EMAIL") or os.getenv("SEC_USER_EMAIL") or "analyst@riskbrief.com",
        "default_org": os.getenv("NEXT_PUBLIC_DEFAULT_ORG") or os.getenv("SEC_ORGANIZATION") or ""
    }


# Main execution
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
