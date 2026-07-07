# Production Deployment Guide: RiskBrief Agent

This guide covers deploying the RiskBrief Agent MVP to production infrastructure on Google Cloud.

## 1. Choosing a Deployment Target

We support three containerized deployment targets via the `agents-cli` framework:

1.  **Vertex AI Agent Runtime (Recommended)**:
    *   Fully managed by Google Cloud.
    *   Automatic session handling and scaling.
    *   Deploy with: `agents-cli scaffold enhance . --deployment-target agent_runtime`

2.  **Cloud Run**:
    *   For teams requiring standard container execution and custom domain mapping.
    *   Deploy with: `agents-cli scaffold enhance . --deployment-target cloud_run`

3.  **GKE Autopilot**:
    *   For running within an existing Kubernetes cluster.
    *   Deploy with: `agents-cli scaffold enhance . --deployment-target gke`

---

## 2. CI/CD Integration

To configure an automated pipeline, enhance your project using one of the supported runners:

```bash
# Enhance with GitHub Actions (creates workflow yaml in .github/)
agents-cli scaffold enhance . --cicd-runner github_actions

# Enhance with Google Cloud Build (creates cloudbuild.yaml)
agents-cli scaffold enhance . --cicd-runner google_cloud_build
```

For a full one-command deployment pipeline and infrastructure generation, execute:
```bash
agents-cli infra cicd
```

---

## 3. Remote MCP Server Setup

In production, the local stdio connection for the MCP server should be migrated to a **Remote SSE (Server-Sent Events) MCP Server** to handle parallel user requests and scale efficiently.

1.  Deploy `mcp_servers/riskbrief_edgar_mcp` as a standalone Cloud Run service.
2.  Configure your ADK Agent connection parameters in `src/riskbrief_agent/agent.py` to use `SseConnectionParams`:

```python
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import SseConnectionParams

remote_mcp = McpToolset(
    connection_params=SseConnectionParams(
        url="https://riskbrief-edgar-mcp-prod-url.run.app/sse"
    )
)
```

---

## 4. Production Secret Management

Do not commit API keys or GCP credentials to the source code or `.env` files in production.
- Use **Google Cloud Secret Manager** to store secrets (e.g., Gemini API keys or service account keys).
- Mount secrets to the Cloud Run or GKE container as environment variables at runtime.
- For SEC EDGAR access, ensure that the deployment service account is granted appropriate network egress permissions and configured with the organization's official email address.
