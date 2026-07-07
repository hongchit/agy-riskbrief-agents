from src.riskbrief_agent.schemas.retrieval_plan import RetrievalPlan
from src.riskbrief_agent.schemas.request import RiskBriefRequest

def create_retrieval_plan(request: RiskBriefRequest) -> RetrievalPlan:
    """Generate a structured RetrievalPlan based on the user's request.

    Args:
        request: The validated user request options.

    Returns:
        A RetrievalPlan containing the list of filings and sections to fetch.
    """
    ticker = request.ticker.upper()
    sections = ["Item 1A"]  # Primary section is always Item 1A
    optional_sections = []

    # Map selected categories or explicit request flags to conditional sections
    # If the user selects market, FX, or liquidity categories, retrieve optional sections.
    categories_lower = [c.lower() for c in request.categories]
    
    # "Financial / liquidity risk" or user requested Item 7 -> include Item 7
    has_liquidity_request = (
        "financial / liquidity risk" in categories_lower or 
        any("liquidity" in c for c in categories_lower) or 
        request.include_item_7
    )
    if has_liquidity_request:
        optional_sections.append("Item 7")

    # "Market risk", FX, interest rate, commodity -> include Item 7A
    has_market_request = (
        "market risk" in categories_lower or
        any(m in categories_lower for m in ["market", "fx", "interest rate", "commodity"]) or
        request.include_item_7a
    )
    if has_market_request:
        optional_sections.append("Item 7A")

    return RetrievalPlan(
        ticker=ticker,
        primary_filing="latest_10k",
        sections=sections,
        optional_sections=optional_sections,
        include_10q=request.include_latest_10q,
        include_8k=request.include_latest_8k,
        compare_previous_10k=request.compare_previous_10k
    )
