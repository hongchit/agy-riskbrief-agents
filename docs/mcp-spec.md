# SEC EDGAR MCP Server Specification

## Server Identification
- **Name**: `riskbrief-edgar-mcp`
- **Location**: `mcp_servers/riskbrief_edgar_mcp`
- **Engine**: FastMCP

## Tools Exposed

### `resolve_security`
Resolves ticker symbols to CIK and corporate name. Rejects crypto and non-US listings.
- **Input**: `{"ticker": "NVDA"}`
- **Output**: CIK, name, exchange, is_supported.

### `get_latest_filing_metadata`
Fetches period and accession data for a form type.
- **Input**: `{"ticker": "NVDA", "form_type": "10-K", "user_email": "user@example.com"}`
- **Output**: Filing date, url, CIK.

### `get_filing_section`
Retrieves a normalized item section (e.g. Item 1A).
- **Input**: `{"ticker": "NVDA", "form_type": "10-K", "section": "Item 1A", "user_email": "user@example.com"}`
- **Output**: Raw section text.

### `get_latest_8k_summary`
Summarizes events and listings from the latest current report.
- **Input**: `{"ticker": "NVDA", "max_events": 1, "user_email": "user@example.com"}`
- **Output**: List of items, summary string.

### `get_consecutive_annual_reports`
Extracts sections from two consecutive annual reports if filed within 13 months.
- **Input**: `{"ticker": "NVDA", "section": "Item 1A", "max_month_gap": 13, "user_email": "user@example.com"}`
- **Output**: Text of current and previous reports.

### `estimate_text_tokens`
Deterministic local token count approximation.
- **Input**: `{"text": "..."}`
- **Output**: Token count estimate.
