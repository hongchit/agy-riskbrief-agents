import os
import sys

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from services.api.routes.riskbrief import router as riskbrief_router
from services.api.routes.artifacts import router as artifacts_router

# Load environment configuration
load_dotenv()
os.environ.pop("GOOGLE_GENAI_USE_ENTERPRISE", None)

app = FastAPI(
    title="RiskBrief Agent MVP API",
    description="FastAPI Backend serving the RiskBrief SEC filing workflow agent"
)

# Allow CORS for Next.js Web UI running locally
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all for local dev ease; can be restricted via ALLOW_ORIGINS env
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes
app.include_router(riskbrief_router)
app.include_router(artifacts_router)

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

@app.on_event("startup")
def startup_event():
    print("=== RiskBrief API Startup Verification ===")
    status = check_dependent_services()
    if status["errors"]:
        print("⚠️ Warning: Degraded startup state detected:")
        for err in status["errors"]:
            print(f"  - {err}")
    else:
        print("🟢 All dependencies and credentials verified successfully.")
    print("==========================================")

@app.get("/")
def index_check():
    return {"status": "ok", "app": "riskbrief-api"}

@app.get("/api/health")
def health_check():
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
    return {
        "default_email": os.getenv("NEXT_PUBLIC_DEFAULT_EMAIL") or os.getenv("SEC_USER_EMAIL") or "analyst@riskbrief.com",
        "default_org": os.getenv("NEXT_PUBLIC_DEFAULT_ORG") or os.getenv("SEC_ORGANIZATION") or ""
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("services.api.main:app", host="0.0.0.0", port=port, reload=True)
