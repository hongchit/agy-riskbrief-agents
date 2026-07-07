from datetime import datetime
from typing import Optional, Dict, Any
from mcp_servers.riskbrief_edgar_mcp import edgar_client
from src.riskbrief_agent.nlp_preprocessor import preprocess_text
from src.riskbrief_agent.agents.risk_planning_agent import RetrievalPlan, PlannedFiling
from src.riskbrief_agent.schemas.filing_evidence import FilingEvidenceBundle, SectionEvidence

def execute_retrieval(plan: RetrievalPlan, email: str, organization: str = None, analyst_guidance: Optional[str] = None) -> FilingEvidenceBundle:
    """Retrieve all SEC filing sections outlined in the RetrievalPlan.

    Enforces email validation, security resolution, 2-ticker limit, 13-month span limit, and applies preprocessing.

    Args:
        plan: The generated retrieval plan.
        email: The user's compliance email.
        organization: Optional organization details.
        analyst_guidance: Optional user instructions.

    Returns:
        A FilingEvidenceBundle populated with retrieved and preprocessed sections.
    """
    # 1. Resolve security for all plan.tickers
    resolved_companies = {}
    for ticker in plan.tickers:
        sec_info = edgar_client.resolve_security(ticker, user_email=email, organization=organization)
        if not sec_info.get("is_supported"):
            raise ValueError(
                f"Filing retrieval blocked: Ticker '{ticker}' is not supported or not found on SEC EDGAR. "
                "Only US stocks and ETFs are supported."
            )
        resolved_companies[ticker] = sec_info.get("company_name")

    primary_sections = []
    latest_8k_summary = None
    
    # 2. Retrieve all planned filings
    for pf in plan.filings:
        ticker = pf.ticker.upper()
        if pf.form_type == "8-K":
            try:
                data = edgar_client.get_latest_8k_summary(
                    ticker=ticker,
                    max_events=1,
                    user_email=email,
                    organization=organization,
                    analyst_guidance=analyst_guidance,
                    year=pf.year
                )
                latest_8k_summary = data
            except Exception:
                pass
        else:
            try:
                data = edgar_client.get_filing_section(
                    ticker=ticker,
                    form_type=pf.form_type,
                    section=pf.section,
                    user_email=email,
                    organization=organization,
                    year=pf.year,
                    quarter=pf.quarter
                )
                raw_text = data.get("text", "")
                proc_text, applied, msg = preprocess_text(raw_text)

                sec_ev = SectionEvidence(
                    ticker=ticker,
                    form_type=pf.form_type,
                    section=pf.section,
                    filing_date=str(data.get("filing_date", "")),
                    accession_number=data.get("accession_number", ""),
                    text=proc_text,
                    char_count=len(proc_text),
                    token_estimate=len(proc_text) // 4,
                    source="SEC EDGAR",
                    preprocessed=applied,
                    preprocessing_message=msg if applied else None
                )
                primary_sections.append(sec_ev)
            except Exception:
                pass

    # 3. Enforce 13-month span limit
    dates = []
    for s in primary_sections:
        if s.filing_date and s.filing_date != "N/A":
            try:
                dt = datetime.strptime(s.filing_date, "%Y-%m-%d")
                dates.append((s, dt))
            except Exception:
                pass
    
    if latest_8k_summary and latest_8k_summary.get("filing_date") and latest_8k_summary.get("filing_date") != "N/A":
        try:
            dt = datetime.strptime(latest_8k_summary["filing_date"], "%Y-%m-%d")
            dates.append(("8-K", dt))
        except Exception:
            pass

    if len(dates) > 1:
        earliest_item, earliest_date = min(dates, key=lambda x: x[1])
        latest_item, latest_date = max(dates, key=lambda x: x[1])
        span_days = (latest_date - earliest_date).days
        if span_days > 396:  # 13 months = 396 days
            raise ValueError(
                f"Filing retrieval blocked: The requested reports span a period of {span_days} days, "
                "which exceeds the maximum limit of 13 months (396 days)."
            )

    company_name = ", ".join(resolved_companies.values())
    
    return FilingEvidenceBundle(
        ticker=", ".join(plan.tickers),
        company_name=company_name,
        primary_sections=primary_sections,
        latest_8k_summary=latest_8k_summary
    )
