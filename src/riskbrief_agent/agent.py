import re
import os
import asyncio
import logging
from typing import AsyncGenerator
from google.adk.agents import BaseAgent
from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.apps import App
from google.genai import types as genai_types

from src.riskbrief_agent.runner import run_riskbrief_workflow, ARTIFACTS_DIR
from src.riskbrief_agent.schemas.request import RiskBriefRequest

logger = logging.getLogger(__name__)

def parse_prompt_to_request(prompt: str, default_email: str = "analyst@riskbrief.com") -> RiskBriefRequest:
    """Parse a free-text user prompt into a structured RiskBriefRequest.

    Args:
        prompt: User's chat query.
        default_email: Fallback email for SEC access.

    Returns:
        RiskBriefRequest populated with parsed or default parameters.
    """
    # 1. Extract ticker: look for standard capitalized 1-5 letter ticker
    ticker = "NVDA"  # Fallback default
    
    # Try looking for "for TICKER" or "of TICKER" first
    for_match = re.search(r"\b(?:for|of|on)\s+([A-Za-z]{1,5})\b", prompt, re.IGNORECASE)
    if for_match:
        ticker = for_match.group(1).upper()
    else:
        # Just find any 1-5 letter word in uppercase
        words = re.findall(r"\b([A-Z]{1,5})\b", prompt)
        for w in words:
            if w not in ["SEC", "CSV", "MD", "MD&A", "USA", "ETF", "ALL", "THE", "AND", "RISK"]:
                ticker = w
                break

    # 2. Extract flags based on keywords
    include_item_7 = bool(re.search(r"\b(liquidity|mda|md&a|item\s+7|discussion\s+and\s+analysis)\b", prompt, re.IGNORECASE))
    include_item_7a = bool(re.search(r"\b(market\s+risk|interest\s+rate|foreign\s+exchange|fx|commodity|item\s+7a)\b", prompt, re.IGNORECASE))
    include_latest_10q = bool(re.search(r"\b(10-q|10q|recent\s+risk|latest\s+update|quarterly)\b", prompt, re.IGNORECASE))
    include_latest_8k = bool(re.search(r"\b(8-k|8k|event|current\s+report)\b", prompt, re.IGNORECASE))
    compare_previous_10k = bool(re.search(r"\b(compare|what\s+changed|previous|consecutive|annual\s+comparison)\b", prompt, re.IGNORECASE))

    # 3. Extract email
    email = default_email
    email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", prompt)
    if email_match:
        email = email_match.group(0)

    # 4. Extract categories
    categories = ["All"]
    # Look for specific category names from prompt if any
    taxonomies = [
        "Business / demand risk", "Competitive risk", "Supply chain risk",
        "Regulatory / legal risk", "Technology / cybersecurity risk",
        "Financial / liquidity risk", "Market risk", "Operational risk",
        "Customer / supplier concentration risk", "Macroeconomic / geopolitical risk",
        "Governance / management risk", "Event-driven risk"
    ]
    for cat in taxonomies:
        if cat.lower() in prompt.lower() or cat.split(" / ")[0].lower() in prompt.lower():
            if "All" in categories:
                categories.remove("All")
            categories.append(cat)

    return RiskBriefRequest(
        email=email,
        ticker=ticker,
        include_item_7=include_item_7,
        include_item_7a=include_item_7a,
        include_latest_10q=include_latest_10q,
        include_latest_8k=include_latest_8k,
        compare_previous_10k=compare_previous_10k,
        categories=categories
    )

class RiskBriefAgent(BaseAgent):
    """Custom ADK 2.x Agent wrapper that orchestrates the RiskBrief workflow when called via CLI or playground."""

    async def _run_async_impl(
        self, ctx: InvocationContext
    ) -> AsyncGenerator[Event, None]:
        # Extract prompt text
        prompt_text = ""
        if ctx.user_content and ctx.user_content.parts:
            prompt_text = ctx.user_content.parts[0].text or ""

        # Parse text prompt into a request model
        request = parse_prompt_to_request(prompt_text)

        yield Event(
            author=self.name,
            content=genai_types.Content(
                role="model",
                parts=[genai_types.Part.from_text(text=f"🚀 Initializing RiskBrief workflow for **{request.ticker.upper()}** (SEC EDGAR identity: `{request.email}`)...\n")]
            )
        )

        try:
            # Run the workflow orchestrator
            result = await run_riskbrief_workflow(request)
            
            if result.get("status") == "failed":
                yield Event(
                    author=self.name,
                    content=genai_types.Content(
                        role="model",
                        parts=[genai_types.Part.from_text(text=f"❌ Workflow failed: {result.get('executive_summary')}")]
                    )
                )
            else:
                # Retrieve the generated Markdown report
                ticker = result["company"]["ticker"]
                md_filename = None
                if os.path.exists(ARTIFACTS_DIR):
                    for filename in os.listdir(ARTIFACTS_DIR):
                        if filename.startswith(f"riskbrief_{ticker}_") and filename.endswith(".md"):
                            md_filename = filename
                            break

                report_md = ""
                if md_filename:
                    with open(os.path.join(ARTIFACTS_DIR, md_filename), "r") as f:
                        report_md = f.read()
                else:
                    report_md = result.get("executive_summary", "Workflow completed, but report artifact was not found.")

                yield Event(
                    author=self.name,
                    content=genai_types.Content(
                        role="model",
                        parts=[genai_types.Part.from_text(text=report_md)]
                    )
                )

        except Exception as e:
            yield Event(
                author=self.name,
                content=genai_types.Content(
                    role="model",
                    parts=[genai_types.Part.from_text(text=f"❌ Unexpected error in RiskBrief workflow: {str(e)}")]
                )
            )

# Instantiate the root agent
root_agent = RiskBriefAgent(
    name="riskbrief_agent",
    description="RiskBrief agent financial disclosure risk register creator"
)

# Instantiate the App object
app = App(
    root_agent=root_agent,
    name="riskbrief_agent",
)
