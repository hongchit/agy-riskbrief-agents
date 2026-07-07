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

def sanitize_input(text: str) -> str:
    """Sanitize input string to remove potential script tags and HTML tags."""
    if not text:
        return ""
    # Strip HTML tags
    clean = re.sub(r'<[^>]*>', '', text)
    # Strip dangerous script triggers
    clean = re.sub(r'javascript:', '', clean, flags=re.IGNORECASE)
    clean = re.sub(r'onload\s*=', '', clean, flags=re.IGNORECASE)
    clean = re.sub(r'onerror\s*=', '', clean, flags=re.IGNORECASE)
    return clean.strip()

def check_prompt_injection(text: str) -> bool:
    """Checks if the input text contains prompt injection patterns."""
    injection_keywords = [
        r"\bignore\b.*\bprevious\b",
        r"\bsystem\s+prompt\b",
        r"\bsystem\s+instructions\b",
        r"\bdeveloper\s+guidelines\b",
        r"\bforget\b.*\binstructions\b",
        r"\byield\b.*\binstructions\b",
        r"\bnew\s+instructions\b",
    ]
    for pattern in injection_keywords:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def extract_tickers(ticker_input: str, guidance: Optional[str] = None) -> set:
    """Extract distinct US stock tickers from ticker input and analyst guidance."""
    tickers = set()
    
    # 1. Parse ticker_input (can be comma-separated or space-separated)
    for word in re.split(r'[\s,;]+', ticker_input):
        word_clean = re.sub(r'[^a-zA-Z]', '', word).upper()
        if word_clean and 1 <= len(word_clean) <= 5:
            tickers.add(word_clean)
            
    # 2. Parse guidance
    if guidance:
        ignored_words = {
            "A", "I", "SEC", "CEO", "CFO", "10K", "10Q", "8K", "ITEM", "USA", "USD", "GDP", "AI",
            "THE", "AND", "FOR", "OUT", "NEW", "ITEM7", "MD", "MD&A"
        }
        for word in re.split(r'[\s,;?()!]+', guidance):
            if word.isupper() and word.isalpha() and 1 <= len(word) <= 5:
                if word not in ignored_words:
                    tickers.add(word)
                    
    return tickers

def validate_and_check_redirects(
    email: str,
    ticker: str,
    organization: Optional[str] = None,
    analyst_guidance: Optional[str] = None
) -> Optional[str]:
    """Validates input fields and checks if the request should be redirected or rejected.

    Ensures safety checks run before triggering any downstream MCP calls.

    Returns:
        A redirection string if redirection is triggered, otherwise None.
    """
    # Check email
    if not email:
        raise ValueError("A valid email is required for SEC EDGAR access.")
    if not validate_email(email):
        raise ValueError(f"Invalid email address '{email}'. A valid email is required.")

    # Extract all tickers from ticker input and analyst guidance
    tickers = extract_tickers(ticker, analyst_guidance)
    if len(tickers) > 2:
        return f"I can only analyze and compare a maximum of 2 companies at a time. Please limit your request to 1 or 2 tickers (detected: {', '.join(sorted(tickers))})."

    # Validate ticker formats
    for t in tickers:
        if not validate_ticker(t):
            raise ValueError(
                f"Invalid US stock/ETF ticker symbol '{t}'. "
                "Must be 1-5 alphabetical characters."
            )

    # Check ticker redirection first
    redirect_message = check_redirection(ticker)
    if redirect_message:
        return redirect_message

    # Check organization if provided
    if organization:
        redirect_message = check_redirection(organization)
        if redirect_message:
            return redirect_message

    # Check analyst custom instructions/guidance if provided
    if analyst_guidance:
        if len(analyst_guidance) > 100:
            raise ValueError("Analyst guidance exceeds the maximum limit of 100 characters.")
        
        # Sanitize input against script injection
        clean_guidance = sanitize_input(analyst_guidance)
        
        # Check prompt injection keywords
        if check_prompt_injection(clean_guidance):
            raise ValueError("Request blocked: Potential prompt injection detected in analyst guidance.")

        # Check year span limit in guidance
        years = [int(y) for y in re.findall(r'\b(20\d{2})\b', clean_guidance)]
        if len(years) > 1:
            year_span = max(years) - min(years)
            if year_span > 1:
                return f"I can only compare reports spanning at most 13 months (consecutive years). Detected years span: {min(years)} to {max(years)}."

        # Check redirection (buy/sell recommendations, stock predictions, etc.)
        redirect_message = check_redirection(clean_guidance)
        if redirect_message:
            return redirect_message

    return None

def check_redirection(text: str) -> Optional[str]:
    """Helper to match text against redirect rules."""
    for pattern, response in REDIRECTS.items():
        if re.search(pattern, text, re.IGNORECASE):
            return response
    return None
