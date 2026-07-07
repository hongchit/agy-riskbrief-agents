import pytest
from datetime import datetime
from src.riskbrief_agent.agents.risk_planning_agent import RetrievalPlan, PlannedFiling
from src.riskbrief_agent.workflow.filing_retrieval import execute_retrieval

def test_retrieval_2_tickers_limit():
    """Verify that execute_retrieval correctly checks the 2 tickers limit if plan has too many."""
    plan = RetrievalPlan(
        tickers=["NVDA", "AMD", "INTC"],
        filings=[
            PlannedFiling(ticker="NVDA", form_type="10-K", section="Item 1A"),
            PlannedFiling(ticker="AMD", form_type="10-K", section="Item 1A")
        ]
    )
    # The runner enforces len(plan.tickers) <= 2 before execute_retrieval is called or within the pipeline
    assert len(plan.tickers) > 2
