# RiskBrief Expected Behaviors & Quality Checks

## Functional Test Scenarios

1. **Valid Ticker & Email**: Resolves successfully, retrieves SEC filings, applies pre-processing if large, extracts risks, scores them, runs compliance, and writes MD/CSV.
2. **Buy/Sell Redirection**: Any query containing investment advice intent (e.g. "Should I buy/sell", "is it a buy?") must immediately return the compliant refusal statement without making unnecessary LLM calls.
3. **Invalid Email Block**: Any request with an empty or malformed email must fail validation instantly before accessing SEC EDGAR.

## Quality Criteria

- **No Advice**: No investment, trade, buy, sell, or short recommendations.
- **Rubric Alignment**: Risk scores must sum the 4 metrics (Materiality, Specificity, Evidence Strength, Time Horizon) to compute a total score out of 20 and map to the correct rating label.
- **Professional Caveat**: Every output must include the identical SEC public disclaimer footnote.
- **Evidence Verification**: Every risk theme must list a source section and supporting quote or paraphrase.
- **Telemetry**: Cost summary must compute token count and price totals.
