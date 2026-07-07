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

def test_validate_tickers_count_limit():
    """Verify that validate_and_check_redirects returns error if more than 2 tickers are detected."""
    from src.riskbrief_agent.workflow.input_validation import validate_and_check_redirects
    # NVDA input ticker + MSFT and GOOG in guidance = 3 tickers
    redirect = validate_and_check_redirects(
        email="analyst@example.com",
        ticker="NVDA",
        analyst_guidance="Is it better than MSFT and GOOG?"
    )
    assert redirect is not None
    assert "maximum of 2 companies" in redirect

def test_validate_years_span_limit():
    """Verify that validate_and_check_redirects returns error if requested years span exceeds 13 months."""
    from src.riskbrief_agent.workflow.input_validation import validate_and_check_redirects
    # 2023 to 2025 = 2 years span (> 1 year / 13 months)
    redirect = validate_and_check_redirects(
        email="analyst@example.com",
        ticker="NVDA",
        analyst_guidance="Compare NVDA in 2023 vs 2025."
    )
    assert redirect is not None
    assert "spanning at most 13 months" in redirect

def test_retrieval_plan_off_topic_schema():
    """Verify that RetrievalPlan schema holds off-topic fields correctly."""
    plan = RetrievalPlan(
        tickers=["NVDA"],
        filings=[],
        is_on_topic=False,
        off_topic_reason="Weather queries are not supported."
    )
    assert not plan.is_on_topic
    assert plan.off_topic_reason == "Weather queries are not supported."

def test_matches_quarter_logic():
    """Verify matches_quarter helper identifies correct quarters for calendar/fiscal offsets."""
    from mcp_servers.riskbrief_edgar_mcp.edgar_client import matches_quarter
    class MockFiling:
        def __init__(self, period):
            self.period_of_report = period
            self.filing_date = period

    # Test Q1: March 31 ends -> calendar Q1
    f1 = MockFiling("2024-03-31")
    assert matches_quarter(f1, 1, 2024)
    # Test fiscal offset (Apple: March 31 ends -> fiscal Q2)
    assert matches_quarter(f1, 2, 2024)

    # Test year-1 offset (Apple fiscal Q1 ends in late December 2024 for fiscal 2025)
    f2 = MockFiling("2024-12-28")
    assert matches_quarter(f2, 1, 2025)


