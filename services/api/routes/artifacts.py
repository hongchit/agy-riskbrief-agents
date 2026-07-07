import os
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from src.riskbrief_agent.runner import ARTIFACTS_DIR

router = APIRouter(tags=["artifacts"])

@router.get("/api/artifacts/markdown")
def get_markdown_artifact(filename: str):
    """Retrieve a generated Markdown risk register report file."""
    # Sanitize the input filename to prevent directory traversal attacks
    filename = os.path.basename(filename)
    file_path = os.path.join(ARTIFACTS_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"Markdown artifact '{filename}' not found.")
        
    return FileResponse(
        path=file_path,
        media_type="text/markdown",
        filename=filename
    )

@router.get("/api/artifacts/csv")
def get_csv_artifact(filename: str):
    """Retrieve a generated CSV risk register file."""
    filename = os.path.basename(filename)
    file_path = os.path.join(ARTIFACTS_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"CSV artifact '{filename}' not found.")
        
    return FileResponse(
        path=file_path,
        media_type="text/csv",
        filename=filename
    )
