from pydantic import BaseModel, Field
from typing import List, Optional
from google.adk.agents import Agent
from google.adk.models import Gemini

class PlannedFiling(BaseModel):
    ticker: str = Field(description="The ticker symbol (e.g. NVDA, AAPL).")
    form_type: str = Field(description="Filing form type: '10-K', '10-Q', or '8-K'.")
    section: str = Field(description="Section/Item number (e.g., 'Item 1A', 'Item 7', 'Item 7A', or '8-K Event').")
    year: Optional[int] = Field(None, description="The specific calendar year of the filing (e.g. 2025, 2026), or null for the latest available.")

class RetrievalPlan(BaseModel):
    tickers: List[str] = Field(description="List of ticker symbols to process (limit: at most 2 tickers).")
    filings: List[PlannedFiling] = Field(description="List of specific filings and sections to retrieve.")
    compare_mode: bool = Field(False, description="Whether this is a comparative request between two tickers or consecutive years.")

PLANNING_INSTRUCTION = """You are a financial planning coordinator. Your task is to analyze the user's ticker and custom analyst guidance, and formulate a structured RetrievalPlan specifying which tickers, filing forms, sections, and years to retrieve.

Guidelines:
1. Identify the ticker symbols requested (at most 2 tickers). If the user mentions two tickers (e.g., 'compare NVDA and AMD') or inputs a ticker, include them in the 'tickers' list.
2. Identify the filings and sections needed based on the guidance:
   - If the user asks about general risks, retrieve 'Item 1A' of '10-K'.
   - If the user asks about financial, liquidity, debt, or cash flow, retrieve 'Item 7' of '10-K'.
   - If the user asks about market risk, interest rates, commodities, or FX, retrieve 'Item 7A' of '10-K'.
   - If the user asks about recent events, recent quarterly risks, or recent quarters, retrieve 'Item 1A' of '10-Q'.
   - If the user asks about management changes, press releases, or recent event-driven updates, retrieve '8-K Event'.
3. Limit the report span to at most 13 months. If consecutive annual reports are needed, retrieve the latest 10-K and the previous consecutive 10-K (Item 1A).
4. If no specific filing form is mentioned, default to retrieving '10-K' and section 'Item 1A'.
"""

def create_risk_planning_agent(model_name: str = "gemini-2.5-flash") -> Agent:
    return Agent(
        name="risk_planning_agent",
        model=Gemini(model=model_name),
        instruction=PLANNING_INSTRUCTION,
        output_schema=RetrievalPlan,
        output_key="retrieval_plan"
    )
