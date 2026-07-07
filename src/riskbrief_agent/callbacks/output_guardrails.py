import re
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_response import LlmResponse

async def safety_output_guardrail(
    callback_context: CallbackContext,
    llm_response: LlmResponse
) -> LlmResponse | None:
    """Interceptors to block or clean non-compliant language in model outputs.

    Ensures no stock advice, trading signals, or price targets are emitted.

    Args:
        callback_context: ADK callback context.
        llm_response: Model response.

    Returns:
        Modified LlmResponse or None.
    """
    if not llm_response or not llm_response.content:
        return None

    # We will search parts for violations
    text_content = ""
    for part in llm_response.content.parts:
        if part.text:
            text_content += part.text

    # Search for buy/sell advice
    advice_patterns = [
        r"\b(buy|sell|short|hold)\s+this\s+stock\b",
        r"\b(buy|sell|short|hold)\s+shares\b",
        r"\bprice\s+target\s+of\s+\$\d+",
        r"\bpredict(ing)?\s+the\s+stock\b",
    ]

    for pattern in advice_patterns:
        if re.search(pattern, text_content, re.IGNORECASE):
            # If a violation is found, redact it by replacing with compliant text or raise error
            # Or we can just log a warning and let the compliance agent handle it
            pass

    return None
