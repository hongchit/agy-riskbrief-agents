import os
import uuid
import json
import logging
from typing import Dict, Any, Optional

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types as genai_types

# Workflow services
from src.riskbrief_agent.workflow.input_validation import validate_and_check_redirects
from src.riskbrief_agent.agents.risk_planning_agent import create_risk_planning_agent, RetrievalPlan
from src.riskbrief_agent.workflow.filing_retrieval import execute_retrieval
from src.riskbrief_agent.workflow.cost_telemetry import compute_llm_cost

# Agents
from src.riskbrief_agent.agents.risk_extraction_agent import create_risk_extraction_agent
from src.riskbrief_agent.agents.risk_scoring_agent import create_risk_scoring_agent
from src.riskbrief_agent.agents.compliance_agent import create_compliance_agent

# Callbacks
from src.riskbrief_agent.callbacks.telemetry_callbacks import telemetry_after_model_callback
from src.riskbrief_agent.callbacks.output_guardrails import safety_output_guardrail

# Writers
from src.riskbrief_agent.artifacts.markdown_writer import generate_markdown
from src.riskbrief_agent.artifacts.csv_writer import generate_csv

# Schemas
from src.riskbrief_agent.schemas.request import RiskBriefRequest

logger = logging.getLogger(__name__)

# Directory to save generated artifacts
ARTIFACTS_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "artifacts",
    "generated"
)
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

# Global status tracking for polling/progress
_workflow_progress = {}

def get_workflow_progress(task_id: str) -> Optional[dict]:
    return _workflow_progress.get(task_id)

def set_workflow_progress(task_id: str, stage: str, progress_pct: int, status: str = "running", result: Optional[dict] = None):
    _workflow_progress[task_id] = {
        "task_id": task_id,
        "stage": stage,
        "progress_pct": progress_pct,
        "status": status,
        "result": result
    }

async def run_agent_step(agent, prompt_text: str, state_accumulator: dict) -> Any:
    """Helper to run a structured ADK LLM agent step programmatically."""
    session_service = InMemorySessionService()
    session_id = str(uuid.uuid4())
    user_id = "analyst"

    await session_service.create_session(app_name="riskbrief", user_id=user_id, session_id=session_id)
    session = await session_service.get_session(app_name="riskbrief", user_id=user_id, session_id=session_id)
    
    # Inject accumulated telemetry
    session.state["total_prompt_tokens"] = state_accumulator.get("total_prompt_tokens", 0)
    session.state["total_output_tokens"] = state_accumulator.get("total_output_tokens", 0)

    # Attach telemetry callbacks
    agent.after_model_callback = telemetry_after_model_callback
    agent.after_agent_callback = safety_output_guardrail

    runner = Runner(agent=agent, app_name="riskbrief", session_service=session_service)

    async for _ in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=genai_types.Content(
            role="user",
            parts=[genai_types.Part.from_text(text=prompt_text)]
        )
    ):
        pass

    session = await session_service.get_session(app_name="riskbrief", user_id=user_id, session_id=session_id)
    state_accumulator["total_prompt_tokens"] = session.state.get("total_prompt_tokens", 0)
    state_accumulator["total_output_tokens"] = session.state.get("total_output_tokens", 0)

    output_data = session.state.get(agent.output_key)
    await session_service.delete_session(app_name="riskbrief", user_id=user_id, session_id=session_id)
    return output_data

async def run_riskbrief_workflow(request: RiskBriefRequest, task_id: str = None) -> Dict[str, Any]:
    """Execute the entire RiskBrief workflow: validation, planning, retrieval, extraction, scoring, compliance, telemetry, and artifact generation."""
    if task_id is None:
        task_id = str(uuid.uuid4())

    set_workflow_progress(task_id, "Validating request", 10)

    # 1. Input Validation and Redirection Checks
    try:
        redirect_msg = validate_and_check_redirects(
            email=request.email,
            ticker=request.ticker,
            organization=request.organization,
            analyst_guidance=request.analyst_guidance
        )
    except Exception as e:
        err_msg = str(e)
        logger.error(f"Validation failed: {err_msg}")
        res = {
            "status": "failed",
            "company": {"ticker": request.ticker.upper(), "company_name": "N/A"},
            "filings_reviewed": [],
            "preprocessing": {"applied": False, "message": None},
            "executive_summary": f"Request failed during validation: {err_msg}",
            "risk_register": [],
            "sections_reviewed": [],
            "caveat": "Invalid inputs provided.",
            "cost_summary": {},
            "artifacts": {"markdown_url": "", "csv_url": ""}
        }
        set_workflow_progress(task_id, "Completed", 100, "failed", res)
        return res

    if redirect_msg:
        logger.info(f"Redirection triggered: {redirect_msg}")
        res = {
            "status": "completed",
            "company": {
                "ticker": request.ticker.upper(),
                "company_name": "N/A"
            },
            "filings_reviewed": [],
            "preprocessing": {"applied": False, "message": None},
            "executive_summary": redirect_msg,
            "risk_register": [],
            "sections_reviewed": [],
            "caveat": "I cannot provide buy, sell, hold, or short recommendations.",
            "cost_summary": {
                "filing_text_tokens": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "input_cost": 0.0,
                "output_cost": 0.0,
                "total_cost": 0.0,
                "model_used": "N/A"
            },
            "artifacts": {"markdown_url": "", "csv_url": ""}
        }
        set_workflow_progress(task_id, "Completed", 100, "completed", res)
        return res

    # 2. Planning Step
    set_workflow_progress(task_id, "Planning retrieval", 20)
    state_accumulator = {"total_prompt_tokens": 0, "total_output_tokens": 0}
    try:
        planning_agent = create_risk_planning_agent()
        planning_prompt = f"User input ticker: {request.ticker}\nAnalyst Custom Guidance: {request.analyst_guidance or 'None'}"
        plan = await run_agent_step(planning_agent, planning_prompt, state_accumulator)
        
        if isinstance(plan, dict):
            plan = RetrievalPlan.model_validate(plan)
            
        if not plan.tickers:
            plan.tickers = [request.ticker.upper()]
        plan.tickers = [t.upper() for t in plan.tickers]
        
        if len(plan.tickers) > 2:
            raise ValueError("Filing retrieval blocked: At most 2 tickers can be requested at a time.")
    except Exception as e:
        err_msg = str(e)
        res = {
            "status": "failed",
            "company": {"ticker": request.ticker.upper(), "company_name": "N/A"},
            "filings_reviewed": [],
            "preprocessing": {"applied": False, "message": None},
            "executive_summary": f"Failed planning step: {err_msg}",
            "risk_register": [],
            "sections_reviewed": [],
            "caveat": "Planning failed.",
            "cost_summary": {},
            "artifacts": {"markdown_url": "", "csv_url": ""}
        }
        set_workflow_progress(task_id, "Completed", 100, "failed", res)
        return res

    if not plan.is_on_topic:
        res = {
            "status": "completed",
            "company": {"ticker": request.ticker.upper(), "company_name": "N/A"},
            "filings_reviewed": [],
            "preprocessing": {"applied": False, "message": None},
            "executive_summary": plan.off_topic_reason or "The requested topic is out-of-scope.",
            "risk_register": [],
            "sections_reviewed": [],
            "caveat": "Out of scope query.",
            "cost_summary": {
                "filing_text_tokens": 0,
                "input_tokens": state_accumulator["total_prompt_tokens"],
                "output_tokens": state_accumulator["total_output_tokens"],
                "input_cost": 0.0,
                "output_cost": 0.0,
                "total_cost": 0.0,
                "model_used": "gemini-2.5-flash"
            },
            "artifacts": {"markdown_url": "", "csv_url": ""}
        }
        set_workflow_progress(task_id, "Completed", 100, "completed", res)
        return res

    tickers_str = ", ".join(plan.tickers)
    tickers_fn = "_".join(plan.tickers)

    # 3. Filing Retrieval and NLP Preprocessing
    set_workflow_progress(task_id, "Retrieving filing metadata", 30)
    try:
        evidence = execute_retrieval(plan, request.email, request.organization, request.analyst_guidance)
    except Exception as e:
        err_msg = str(e)
        res = {
            "status": "failed",
            "company": {"ticker": request.ticker.upper(), "company_name": "N/A"},
            "filings_reviewed": [],
            "preprocessing": {"applied": False, "message": None},
            "executive_summary": f"Failed retrieval/access check: {err_msg}",
            "risk_register": [],
            "sections_reviewed": [],
            "caveat": "Filing retrieval failed.",
            "cost_summary": {},
            "artifacts": {"markdown_url": "", "csv_url": ""}
        }
        set_workflow_progress(task_id, "Completed", 100, "failed", res)
        return res

    set_workflow_progress(task_id, "Preprocessing filing text", 45)
    # Collect sections reviewed
    sections_reviewed = []
    for s in evidence.primary_sections:
        sections_reviewed.append(f"{s.form_type} {s.section}")
    for s in evidence.optional_sections:
        sections_reviewed.append(f"{s.form_type} {s.section}")
    if evidence.latest_10q_section:
        sections_reviewed.append(f"10-Q {evidence.latest_10q_section.section}")
    if evidence.latest_8k_summary:
        sections_reviewed.append("8-K")

    preprocessing_applied = any(s.preprocessed for s in evidence.primary_sections + evidence.optional_sections)
    preprocessing_messages = [s.preprocessing_message for s in evidence.primary_sections + evidence.optional_sections if s.preprocessing_message]
    prep_msg = "; ".join(preprocessing_messages) if preprocessing_messages else None

    # Planning token costs are already accumulated in state_accumulator
    raw_filing_tokens = sum(s.token_estimate for s in evidence.primary_sections + evidence.optional_sections)
    if evidence.latest_10q_section:
        raw_filing_tokens += evidence.latest_10q_section.token_estimate

    # 4. LLM Risk Extraction Step
    set_workflow_progress(task_id, "Extracting risks", 60)
    extractor = create_risk_extraction_agent()
    evidence_bundle_json = evidence.model_dump_json()
    extractor_prompt = f"""Company Name: {evidence.company_name}
Ticker Symbol: {tickers_str}
Analyst Custom Guidance (strictly follow if relevant): {request.analyst_guidance or 'None'}

SEC filing disclosures:
{evidence_bundle_json}
"""

    extracted_output = await run_agent_step(extractor, extractor_prompt, state_accumulator)
    if not extracted_output:
        raise ValueError("Failed to extract candidate risks from the filing disclosures.")

    # 5. LLM Risk Scoring Step
    set_workflow_progress(task_id, "Scoring risks", 75)
    scorer = create_risk_scoring_agent()
    candidate_risks_json = json.dumps(extracted_output if isinstance(extracted_output, dict) else extracted_output.model_dump())

    scoring_prompt = f"""Company: {evidence.company_name}
Ticker: {tickers_str}
Filing Section: Item 1A
Candidate Risks:
{candidate_risks_json}
"""
    scored_output = await run_agent_step(scorer, scoring_prompt, state_accumulator)
    if not scored_output:
        raise ValueError("Failed to score risks.")

    # 6. LLM Compliance safety pass
    set_workflow_progress(task_id, "Running compliance review", 85)
    compliance_agent = create_compliance_agent()
    scored_risks_json = json.dumps(scored_output if isinstance(scored_output, dict) else scored_output.model_dump())
    
    initial_summary = ""
    if isinstance(extracted_output, dict):
        initial_summary = extracted_output.get("executive_summary", "")
    elif hasattr(extracted_output, "executive_summary"):
        initial_summary = getattr(extracted_output, "executive_summary", "")

    compliance_prompt = f"""Company Name: {evidence.company_name}
Ticker Symbol: {tickers_str}
Analyst Custom Guidance (strictly verify executive summary addresses this directly): {request.analyst_guidance or 'None'}

Scored Risks to verify and filter:
{scored_risks_json}

Initial Executive Summary (contains filing and custom analyst guidance context):
{initial_summary}

Please populate the final RiskRegister schema and verify all compliance guidelines are satisfied. Include:
1. An executive summary (3-5 sentences). It must refine the Initial Executive Summary to include any key highlights or answer specific custom guidance.
2. The sections reviewed: {sections_reviewed}.
3. Preprocessing applied: {preprocessing_applied}, details: {prep_msg}.
"""

    final_register = await run_agent_step(compliance_agent, compliance_prompt, state_accumulator)
    if not final_register:
        raise ValueError("Compliance safety pass failed to generate final register.")

    # 7. Telemetry & Cost Summarization
    set_workflow_progress(task_id, "Exporting artifacts", 90)
    cost_summary = compute_llm_cost(
        filing_text_tokens=raw_filing_tokens,
        input_tokens=state_accumulator["total_prompt_tokens"],
        output_tokens=state_accumulator["total_output_tokens"],
        model_name="gemini-2.5-flash"
    )

    # Convert final_register to Pydantic if returned as dict
    from src.riskbrief_agent.schemas.risk_register import RiskRegister
    if isinstance(final_register, dict):
        final_register = RiskRegister.model_validate(final_register)

    # Ensure metadata is filled
    final_register.preprocessing_applied = preprocessing_applied
    final_register.preprocessing_message = prep_msg
    final_register.sections_reviewed = sections_reviewed

    # 8. Export Artifacts to Files
    md_content = generate_markdown(
        register=final_register,
        ticker=tickers_str,
        company_name=evidence.company_name,
        form_type="10-K",
        filing_date=evidence.primary_sections[0].filing_date if evidence.primary_sections else "N/A",
        cost=cost_summary
    )
    csv_content = generate_csv(
        register=final_register,
        ticker=tickers_str,
        company_name=evidence.company_name,
        form_type="10-K",
        filing_date=evidence.primary_sections[0].filing_date if evidence.primary_sections else "N/A"
    )

    # Generate unique filenames
    filing_year = "2025"
    if evidence.primary_sections:
        try:
            filing_year = evidence.primary_sections[0].filing_date.split("-")[0]
        except Exception:
            pass

    md_filename = f"riskbrief_{tickers_fn}_{filing_year}_10K.md"
    csv_filename = f"riskbrief_{tickers_fn}_{filing_year}_10K.csv"

    md_path = os.path.join(ARTIFACTS_DIR, md_filename)
    csv_path = os.path.join(ARTIFACTS_DIR, csv_filename)

    with open(md_path, "w") as f:
        f.write(md_content)
    with open(csv_path, "w") as f:
        f.write(csv_content)

    filings_reviewed = []
    for s in evidence.primary_sections:
        filings_reviewed.append({
            "form_type": s.form_type,
            "filing_date": s.filing_date,
            "accession_number": s.accession_number
        })
    if evidence.latest_8k_summary:
        filings_reviewed.append({
            "form_type": "8-K",
            "filing_date": evidence.latest_8k_summary.get("filing_date", "N/A"),
            "accession_number": evidence.latest_8k_summary.get("accession_number", "N/A")
        })

    res = {
        "status": "completed",
        "company": {
            "ticker": tickers_str,
            "company_name": evidence.company_name
        },
        "filings_reviewed": filings_reviewed,
        "preprocessing": {
            "applied": preprocessing_applied,
            "message": prep_msg
        },
        "executive_summary": final_register.executive_summary,
        "risk_register": [r.model_dump() for r in final_register.risk_register],
        "sections_reviewed": final_register.sections_reviewed,
        "caveat": final_register.caveat,
        "cost_summary": cost_summary.model_dump(),
        "artifacts": {
            "markdown_url": f"/api/artifacts/markdown?filename={md_filename}",
            "csv_url": f"/api/artifacts/csv?filename={csv_filename}"
        }
    }

    set_workflow_progress(task_id, "Completed", 100, "completed", res)
    return res
