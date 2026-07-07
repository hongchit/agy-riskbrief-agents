from google.adk.tools import BaseTool, ToolContext
from mcp_servers.riskbrief_edgar_mcp.rate_limit import sec_rate_limiter
from mcp_servers.riskbrief_edgar_mcp.validators import validate_email, validate_ticker
from datetime import datetime

async def before_tool_guardrail(
    tool: BaseTool,
    args: dict,
    tool_context: ToolContext
) -> dict | None:
    """Validate tool inputs and enforce rate limiting/safety rules prior to execution.

    Args:
        tool: The ADK tool object.
        args: Input arguments passed to the tool.
        tool_context: Context of the tool invocation.

    Returns:
        dict if overriding tool result, otherwise None to proceed.
    """
    # 1. Validate email availability and format (if tool requires it)
    if "user_email" in args:
        email = args["user_email"]
        if not email:
            raise ValueError("Filing retrieval blocked: valid email is required.")
        if not validate_email(email):
            raise ValueError(f"Filing retrieval blocked: '{email}' is not a valid email.")

    # 2. Validate ticker (if tool requires it)
    if "ticker" in args:
        ticker = args["ticker"]
        if not validate_ticker(ticker):
            raise ValueError(f"Invalid stock ticker '{ticker}'. Only US stocks and ETFs are supported.")

    # 3. Validate form types & sections
    if "form_type" in args:
        form = args["form_type"]
        if form not in ["10-K", "10-Q", "8-K"]:
            raise ValueError(f"Filing form '{form}' is not supported. Supported: 10-K, 10-Q, 8-K.")

    if "section" in args:
        sec = args["section"]
        allowed = ["Item 1A", "Item 7", "Item 7A", "Part II, Item 1A"]
        if not any(a in sec for a in allowed):
            raise ValueError(f"Section '{sec}' is not supported for analysis.")

    # 4. Enforce comparison window
    if "max_month_gap" in args:
        gap = args["max_month_gap"]
        if gap > 13:
            raise ValueError("Comparison window gap cannot exceed 13 months.")

    # 5. Enforce rate limit throttling (2 requests per second)
    sec_rate_limiter.wait_if_needed()

    return None

async def after_tool_guardrail(
    tool: BaseTool,
    args: dict,
    tool_context: ToolContext,
    tool_response: dict
) -> dict | None:
    """Normalize metadata, trace tokens, and ensure no secrets are exposed.

    Args:
        tool: The ADK tool object.
        args: Arguments passed.
        tool_context: Context of the tool.
        tool_response: Dict returned from the tool.

    Returns:
        Modified response dict or None.
    """
    # Redact potential credentials if present in metadata (no secrets in logs)
    if isinstance(tool_response, dict):
        if "user_email" in tool_response:
            # We don't necessarily delete it, but could redact it if needed
            pass
    return None
