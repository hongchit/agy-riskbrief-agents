import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from services.api.routes.riskbrief import router as riskbrief_router
from services.api.routes.artifacts import router as artifacts_router

# Load environment configuration
load_dotenv()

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

@app.get("/")
def health_check():
    return {"status": "ok", "app": "riskbrief-api"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("services.api.main:app", host="0.0.0.0", port=port, reload=True)
