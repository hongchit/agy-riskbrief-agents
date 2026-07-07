import uuid
import logging
from fastapi import APIRouter, BackgroundTasks, HTTPException
from services.api.schemas.requests import RiskBriefRequestSchema
from src.riskbrief_agent.schemas.request import RiskBriefRequest
from src.riskbrief_agent.runner import run_riskbrief_workflow, get_workflow_progress, set_workflow_progress

logger = logging.getLogger(__name__)

router = APIRouter(tags=["riskbrief"])

async def background_workflow_task(request: RiskBriefRequest, task_id: str):
    try:
        await run_riskbrief_workflow(request, task_id)
    except Exception as e:
        logger.error(f"Error in background riskbrief task: {str(e)}", exc_info=True)
        set_workflow_progress(
            task_id=task_id,
            stage="Failed",
            progress_pct=100,
            status="failed",
            result={
                "status": "failed",
                "company": {"ticker": request.ticker.upper(), "company_name": "N/A"},
                "filings_reviewed": [],
                "preprocessing": {"applied": False, "message": None},
                "executive_summary": f"Workflow failed during background execution: {str(e)}",
                "risk_register": [],
                "sections_reviewed": [],
                "caveat": "Internal error occurred.",
                "cost_summary": {},
                "artifacts": {"markdown_url": "", "csv_url": ""}
            }
        )

@router.post("/api/riskbrief")
def start_risk_brief(request_schema: RiskBriefRequestSchema, background_tasks: BackgroundTasks):
    """Start the RiskBrief agent workflow as a background task and return a task ID for polling."""
    task_id = str(uuid.uuid4())
    
    # Map request schema to internal request model
    request = RiskBriefRequest(
        email=request_schema.email,
        organization=request_schema.organization,
        ticker=request_schema.ticker,
        request_type=request_schema.request_type,
        categories=request_schema.categories,
        include_item_7=request_schema.include_item_7,
        include_item_7a=request_schema.include_item_7a,
        include_latest_10q=request_schema.include_latest_10q,
        include_latest_8k=request_schema.include_latest_8k,
        compare_previous_10k=request_schema.compare_previous_10k,
        analyst_guidance=request_schema.analyst_guidance
    )

    # Register initial progress
    set_workflow_progress(task_id, "Validating request", 5)

    # Launch background task
    background_tasks.add_task(background_workflow_task, request, task_id)

    return {"task_id": task_id, "status": "running"}

@router.get("/api/riskbrief/status/{task_id}")
def get_status(task_id: str):
    """Get the current progress stage or result of a background RiskBrief task."""
    prog = get_workflow_progress(task_id)
    if not prog:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    return prog
