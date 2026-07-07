from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_response import LlmResponse

async def telemetry_after_model_callback(
    callback_context: CallbackContext,
    llm_response: LlmResponse
) -> LlmResponse | None:
    """Interceptors to capture token usage metadata from Gemini model calls and accumulate them in the session state.

    Args:
        callback_context: ADK callback context containing session state.
        llm_response: The model response object.

    Returns:
        None (or unmodified response) to continue execution.
    """
    if llm_response and hasattr(llm_response, "usage_metadata") and llm_response.usage_metadata:
        usage = llm_response.usage_metadata
        prompt_tokens = usage.prompt_token_count or 0
        candidates_tokens = usage.candidates_token_count or 0

        # Accumulate in session state
        state = callback_context.state
        state["total_prompt_tokens"] = state.get("total_prompt_tokens", 0) + prompt_tokens
        state["total_output_tokens"] = state.get("total_output_tokens", 0) + candidates_tokens

    return None
