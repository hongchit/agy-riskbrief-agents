from src.riskbrief_agent.schemas.risk_register import RiskRegister
from src.riskbrief_agent.schemas.cost_summary import CostSummary

def generate_markdown(
    register: RiskRegister,
    ticker: str,
    company_name: str,
    form_type: str,
    filing_date: str,
    cost: CostSummary
) -> str:
    """Generate Markdown content for the risk register report matching the required template.

    Args:
        register: The RiskRegister data.
        ticker: Ticker symbol (e.g. NVDA).
        company_name: Name of the company.
        form_type: Primary form type (e.g. 10-K).
        filing_date: The date of the primary filing.
        cost: Token and cost summary.

    Returns:
        Formatted Markdown string.
    """
    # 1. Base header
    md = f"""# RiskBrief: SEC Filing Risk Register

Company: {company_name}  
Ticker: {ticker}  
Primary filing: {form_type}  
Primary section: Item 1A Risk Factors  
Filing date: {filing_date}  

## Executive Summary

{register.executive_summary}

## Risk Register

| # | Risk Theme | Category | Summary | Score | Rating | Evidence | Follow-up |
|---|---|---|---|---:|---|---|---|
"""
    # 2. Risk register table rows
    for i, row in enumerate(register.risk_register, start=1):
        md += f"| {i} | {row.risk_theme} | {row.category} | {row.summary} | {row.total_score}/20 | {row.rating} | {row.evidence} | {row.follow_up} |\n"

    # 3. Sections reviewed
    md += "\n## Sections Reviewed\n\n"
    for sec in register.sections_reviewed:
        md += f"- {sec}\n"

    # 4. Preprocessing note
    prep_status = "Yes" if register.preprocessing_applied else "No"
    prep_details = f" ({register.preprocessing_message})" if register.preprocessing_message else ""
    md += f"\n## Preprocessing Note\n\nApplied: {prep_status}{prep_details}\n"

    # 5. Professional Caveat
    md += f"\n## Professional Caveat\n\n{register.caveat}\n"

    # 6. Token and Cost Summary
    formatted_cost = f"${cost.total_cost:.4f}"
    md += f"""
## Token and Cost Summary

Input tokens: {cost.input_tokens:,}  
Output tokens: {cost.output_tokens:,}  
Estimated cost: {formatted_cost}  
Model: {cost.model_used}
"""
    return md
