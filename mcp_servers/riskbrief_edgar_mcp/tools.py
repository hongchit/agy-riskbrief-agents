from typing import Optional
from mcp_servers.riskbrief_edgar_mcp import edgar_client

def resolve_security(
    ticker: str,
    user_email: Optional[str] = None,
    organization: Optional[str] = None
) -> dict:
    """Resolve ticker to company identity and supported security type.

    Args:
        ticker: The US stock or ETF ticker symbol (e.g. NVDA, AAPL).
        user_email: Optional user email for SEC compliance.
        organization: Optional organization or name.

    Returns:
        A dictionary with resolution details and is_supported flag.
    """
    return edgar_client.resolve_security(ticker, user_email, organization)

def get_latest_filing_metadata(
    ticker: str,
    form_type: str,
    user_email: str,
    organization: Optional[str] = None
) -> dict:
    """Get metadata for the latest filing of a specific form type.

    Args:
        ticker: The stock ticker.
        form_type: The SEC form type (e.g. 10-K, 10-Q).
        user_email: Valid user email for SEC compliance.
        organization: Optional organization or name.

    Returns:
        Filing metadata.
    """
    return edgar_client.get_latest_filing_metadata(
        ticker=ticker,
        form_type=form_type,
        user_email=user_email,
        organization=organization
    )

def get_filing_section(
    ticker: str,
    form_type: str,
    section: str,
    filing_selector: str,
    user_email: str,
    organization: Optional[str] = None
) -> dict:
    """Retrieve the raw text content of a specific SEC filing section.

    Args:
        ticker: The stock ticker.
        form_type: The form type, e.g. 10-K or 10-Q.
        section: The section name (e.g., 'Item 1A', 'Item 7', 'Item 7A').
        filing_selector: E.g., 'latest'.
        user_email: Valid user email for SEC compliance.
        organization: Optional organization or name.

    Returns:
        Filing section content and metadata.
    """
    return edgar_client.get_filing_section(
        ticker=ticker,
        form_type=form_type,
        section=section,
        user_email=user_email,
        organization=organization
    )

def get_latest_8k_summary(
    ticker: str,
    max_events: int,
    user_email: str,
    organization: Optional[str] = None
) -> dict:
    """Retrieve and summarize the latest 8-K filing events.

    Args:
        ticker: The stock ticker.
        max_events: Maximum number of events to process.
        user_email: Valid user email for SEC compliance.
        organization: Optional organization or name.

    Returns:
        8-K events summary.
    """
    return edgar_client.get_latest_8k_summary(
        ticker=ticker,
        max_events=max_events,
        user_email=user_email,
        organization=organization
    )

def get_consecutive_annual_reports(
    ticker: str,
    section: str,
    max_month_gap: int,
    user_email: str,
    organization: Optional[str] = None
) -> dict:
    """Get sections from the two most recent consecutive annual 10-K reports.

    Args:
        ticker: The stock ticker.
        section: The filing section to compare (e.g., 'Item 1A').
        max_month_gap: Maximum allowed filing month gap (default 13).
        user_email: Valid user email for SEC compliance.
        organization: Optional organization or name.

    Returns:
        Current and previous filing sections if gap <= max_month_gap.
    """
    return edgar_client.get_consecutive_annual_reports(
        ticker=ticker,
        section=section,
        max_month_gap=max_month_gap,
        user_email=user_email,
        organization=organization
    )

def estimate_text_tokens(text: str) -> dict:
    """Estimate token count for a block of text.

    Args:
        text: The text content to estimate.

    Returns:
        A dictionary with token_estimate and method.
    """
    # Simple rule of thumb: ~4 characters per token
    estimate = max(1, len(text) // 4)
    return {
        "token_estimate": estimate,
        "method": "model_or_local_estimator"
    }
