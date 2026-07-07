# RiskBrief Security and Compliance Guardrails

## SEC EDGAR Access Compliance
- **Identity Enforcement**: Valid User-Agent string containing user email is strictly required. Access is blocked if email is missing or malformed.
- **Throttling**: Maximum of 2 requests per second to SEC servers is enforced in the rate-limiter, preventing IP bans.
- **No Caching**: No custom file storage of filings is used to ensure fresh retrieval and avoid stale data.

## Content Safety & Advice Blockers
- **Strict RegEx Filters**: Pre-execution filters block queries requesting buy, sell, hold recommendations or future stock price forecasting.
- **Final LLM Compliance Pass**: Re-verifies all output segments to remove speculative language and ensure inclusion of the SEC caveat footer.
- **No Insider Info**: The workflow operates exclusively on public disclosures from EDGAR.
