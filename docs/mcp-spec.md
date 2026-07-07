# SEC EDGAR Model Context Protocol (MCP) Specification

This document details the read-only **SEC EDGAR MCP Server** specifications, safety design, tools catalog, and operations.

---

## 🎯 Purpose
The SEC EDGAR MCP Server exposes SEC filing metadata and report section text to AI agents via the Model Context Protocol (MCP). It abstracts EDGAR's search queries and document structure parsing into structured, secure API endpoints.

---

## 🛡️ Safety & Identity Model
1.  **Read-Only Integrity**: The server exposes only retrieval tools. No writing, submitting, or modifying of filings is possible.
2.  **Identified Access Policy**: Under the SEC EDGAR user-agent policy, all programmatic crawlers must declare a valid contact email and organization. The MCP server enforces identity validation before each call; requests with missing or invalid emails are blocked instantly.
3.  **Strict Local Rate-Limiting**: A token-bucket rate limiter enforces the SEC guideline of at most **10 requests per second** to prevent automated IP throttling or temporary blocks.

---

## 🛠️ Tools Catalog

### 1. `resolve_security`
Translates a company ticker symbol into a CIK and metadata, asserting support scope.
*   **Input Schema**:
    ```json
    {
      "ticker": "AAPL",
      "user_email": "analyst@company.com",
      "organization": "Asset Management LLC"
    }
    ```
*   **Output Shape**:
    ```json
    {
      "ticker": "AAPL",
      "cik": "0000320193",
      "company_name": "Apple Inc.",
      "security_type": "Stock",
      "exchange": "NASDAQ",
      "is_supported": true
    }
    ```

---

### 2. `get_filing_section`
Retrieves a specific section or item from a 10-K or 10-Q filing.
*   **Input Schema**:
    ```json
    {
      "ticker": "AAPL",
      "form_type": "10-Q",
      "section": "Item 1A",
      "user_email": "analyst@company.com",
      "organization": "Asset Management LLC",
      "year": 2025,
      "quarter": 1
    }
    ```
*   **Output Shape**:
    ```json
    {
      "ticker": "AAPL",
      "form_type": "10-Q",
      "section": "Item 1A",
      "filing_date": "2025-01-30",
      "accession_number": "0000320193-25-000005",
      "text": "Cybersecurity risks continue to evolve...",
      "char_count": 82500,
      "token_estimate": 20625,
      "source": "SEC EDGAR"
    }
    ```

---

### 3. `get_latest_8k_summary`
Fetches a brief summary of current events from recent 8-K filings, scanning for governance or leadership events if requested.
*   **Input Schema**:
    ```json
    {
      "ticker": "AAPL",
      "max_events": 1,
      "user_email": "analyst@company.com",
      "organization": "Asset Management LLC",
      "analyst_guidance": "management transition",
      "year": 2025
    }
    ```
*   **Output Shape**:
    ```json
    {
      "ticker": "AAPL",
      "form_type": "8-K",
      "filing_date": "2025-03-10",
      "items": ["Item 5.02"],
      "summary": "On March 10, 2025, Apple Inc. announced a CEO transition plan...",
      "accession_number": "0000320193-25-000088",
      "source": "SEC EDGAR"
    }
    ```

---

## 🔄 Integration Flow

```mermaid
sequenceDiagram
    participant Agent as Planning Agent
    participant Client as MCP Client (FastAPI)
    participant Server as MCP Server (FastMCP)
    participant SEC as SEC EDGAR Server
    
    Agent->>Client: Formulates RetrievalPlan
    Client->>Server: Call get_filing_section(ticker, form, section, email, year, quarter)
    Note over Server: RateLimiter waits if request pool is full
    Server->>SEC: HTTP GET to SEC archives (using Identity Headers)
    SEC-->>Server: Return raw document content
    Server->>Server: Parse & extract section HTML to plain text
    Server-->>Client: Return Section text and metadata
    Client->>Client: Deterministic text summarization (if length > threshold)
```

---

## ⚙️ Operational Notes

### 📋 Environment Requirements
The MCP server must run within an environment possessing outgoing internet access to connect to:
`https://www.sec.gov/Archives/edgar/data/...`

### ⏳ Rate Limits & Throttling
*   Enforces a strict **10 requests per second** limit.
*   If requests burst, the local client delays execution (cooperative yield) using token-bucket checks to ensure SEC servers never return a **429 Too Many Requests** error.

### ❌ Failure Modes
*   **Missing Identity**: Returns `ValueError("A valid email is required...")` immediately.
*   **Unlisted/Foreign Ticker**: `resolve_security` returns `is_supported: false`.
*   **Invalid Section**: If `get_filing_section` fails to parse a requested item (e.g. `Item 7` inside a `10-Q`), it returns a clear `ValueError("Section not found in filing")`.
