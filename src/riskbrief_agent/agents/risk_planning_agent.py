from pydantic import BaseModel, Field
from typing import List, Optional
from google.adk.agents import Agent
from google.adk.models import Gemini

class PlannedFiling(BaseModel):
    ticker: str = Field(description="The ticker symbol (e.g. NVDA, AAPL).")
    form_type: str = Field(description="Filing form type: '10-K', '10-Q', or '8-K'.")
    section: str = Field(description="Section/Item number (e.g., 'Item 1A', 'Item 7', 'Item 7A', or '8-K Event').")
    year: Optional[int] = Field(None, description="The specific calendar year of the filing (e.g. 2025, 2026), or null for the latest available.")
    quarter: Optional[int] = Field(None, description="The specific quarter of the filing (1, 2, 3, or 4 for Q1, Q2, Q3, Q4) for 10-Q filings, or null/None.")

class RetrievalPlan(BaseModel):
    tickers: List[str] = Field(description="List of ticker symbols to process (limit: at most 2 tickers).")
    filings: List[PlannedFiling] = Field(description="List of specific filings and sections to retrieve.")
    compare_mode: bool = Field(False, description="Whether this is a comparative request between two tickers or consecutive years.")
    is_on_topic: bool = Field(True, description="Set to False if the request is off-topic (e.g., weather, general knowledge, sports, commodity prices like physical gold, stock directions like 'going higher', or out-of-scope).")
    off_topic_reason: Optional[str] = Field(None, description="Clear, professional explanation of why the request is off-topic and cannot be processed.")

PLANNING_INSTRUCTION = """You are a financial planning coordinator. Your task is to analyze the user's ticker and custom analyst guidance, and formulate a structured RetrievalPlan.

Scope Guidelines:
1. The request MUST be on-topic. On-topic requests involve analyzing US listed stocks, ETFs, corporate risk profiles, or public SEC disclosures.
2. Off-topic requests include:
   - Weather queries (e.g., 'Is it going to rain?').
   - General trivia, recipes, sports, or chit-chat.
   - Predictions of stock direction or price movements (e.g., 'Is it going higher?', 'Will NVDA stock rise?').
   - Cryptocurrencies (e.g., Bitcoin) or physical commodity price speculation (e.g. physical gold commodity, gold price trends). Note: The stock ticker 'GOLD' representing Barrick Gold Corporation (a stock) is in-scope. However, discussing physical gold prices is off-topic.
3. If the request is off-topic, set 'is_on_topic' to False and write a friendly explanation in 'off_topic_reason' explaining that RiskBrief Agent only supports US stock/ETF filing risk analysis.

Plan Guidelines:
1. Identify the ticker symbols requested (at most 2 tickers). If the user mentions two tickers (e.g., 'compare NVDA and AMD') or inputs a ticker, include them in the 'tickers' list.
2. Identify the filings and sections needed based on the guidance:
   - If the user asks about general risks, retrieve 'Item 1A' of '10-K'.
   - If the user asks about financial, liquidity, debt, or cash flow, retrieve 'Item 7' of '10-K'.
   - If the user asks about market risk, interest rates, commodities, or FX, retrieve 'Item 7A' of '10-K'.
   - If the user asks about recent events, recent quarterly risks, or recent quarters, retrieve 'Item 1A' of '10-Q'.
   - If the user asks about management changes, press releases, or recent event-driven updates, retrieve '8-K Event'.
3. Limit the report span to at most 13 months. If consecutive annual reports are needed, retrieve the latest 10-K and the previous consecutive 10-K (Item 1A).
4. If the user specifies a calendar or fiscal year in the guidance (e.g. 'management change in 2025', '2025 10-K'), extract that year and set the 'year' field of the corresponding PlannedFiling(s) to that integer (e.g., 2025). Otherwise, leave it as null.
5. If the user specifies one or multiple quarters with years (e.g., '2024 Q2 and 2025 Q2', 'second quarter of 2024', 'Q3 2025'), create a separate PlannedFiling for each quarter, and pair it with its exact requested year (e.g. PlannedFiling(quarter=2, year=2024) and PlannedFiling(quarter=2, year=2025)). Set the 'form_type' to '10-Q' (or '10-K' for Q4 if appropriate) and set 'quarter' to the integer value (1, 2, 3, or 4).
6. If no specific filing form is mentioned, default to retrieving '10-K' and section 'Item 1A'.
"""

def create_risk_planning_agent(model_name: str = "gemini-2.5-flash") -> Agent:
    return Agent(
        name="risk_planning_agent",
        model=Gemini(model=model_name),
        instruction=PLANNING_INSTRUCTION,
        output_schema=RetrievalPlan,
        output_key="retrieval_plan"
    )
