import re
from typing import Optional
from mcp_servers.riskbrief_edgar_mcp.validators import validate_email, validate_ticker

REDIRECTS = {
    r"\b(buy|sell|hold|short|recommend)\b": (
        "I cannot provide a buy, sell, hold, or short recommendation. "
        "I can generate a filing-based risk register to support your own research and risk review."
    ),
    r"\b(predict|forecast|future price|price target|stock price)\b": (
        "I cannot predict future stock prices. I can review public SEC filing disclosures "
        "and identify risk themes that may be relevant to further analysis."
    ),
    r"\b(insider|non-public|private information|nonpublic)\b": (
        "I can only use public information from supported SEC filings."
    ),
    r"\b(trade for me|automated trading|trading signal)\b": (
        "I cannot trade for you or generate real-time trading signals. "
        "I provide risk registers based on public disclosures."
    ),
    r"\b(crypto|bitcoin|ethereum|btc|eth|solana|sol|doge)\b": (
        "I do not support cryptocurrency analysis. RiskBrief Agent only supports US stocks and ETFs."
    ),
}

def validate_and_check_redirects(
    email: str,
    ticker: str,
    organization: Optional[str] = None
) -> Optional[str]:
    """Validates input fields and checks if the request should be redirected or rejected.

    Returns:
        A redirection string if redirection is triggered, otherwise None.
    """
    # Check email
    if not email:
        raise ValueError("A valid email is required for SEC EDGAR access.")
    if not validate_email(email):
        raise ValueError(f"Invalid email address '{email}'. A valid email is required.")

    # Check ticker redirection first
    redirect_message = check_redirection(ticker)
    if redirect_message:
        return redirect_message

    # Validate ticker format
    if not validate_ticker(ticker):
        raise ValueError(
            f"Invalid US stock/ETF ticker symbol '{ticker}'. "
            "Must be 1-5 alphabetical characters."
        )

    # Check organization if provided
    if organization:
        redirect_message = check_redirection(organization)
        if redirect_message:
            return redirect_message

    return None

def check_redirection(text: str) -> Optional[str]:
    """Helper to match text against redirect rules."""
    for pattern, response in REDIRECTS.items():
        if re.search(pattern, text, re.IGNORECASE):
            return response
    return None
