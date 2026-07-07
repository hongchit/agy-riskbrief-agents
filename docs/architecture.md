# RiskBrief Agent Architecture

## Component Overview

```
Next.js Web UI (apps/web)
       |
       v (HTTP POST/GET)
FastAPI Backend (services/api)
       |
       v (Local Call / Background Process)
RiskBrief Agent Runner (src/riskbrief_agent/runner.py)
       |
       |-- Input Validation & Redirection checks (Python)
       |-- Planning step (Python)
       |-- Filing Retrieval (Python + SEC EDGAR MCP client)
       |-- Local NLP Preprocessor (Python)
       |-- Risk Extraction (LLM Agent)
       |-- Risk Scoring (LLM Agent)
       |-- Compliance Safety Review (LLM Agent)
       |-- Artifact Generation (Python Markdown/CSV)
       |-- Telemetry & Cost calculation (Python)
       |
       v
Markdown / CSV Reports (src/riskbrief_agent/artifacts/generated/)
```

## Details of steps

1. **Input Validation**: Verifies email formatting and US stock/ETF tickers. Redirects investment advice prompts.
2. **Planning**: Resolves ticker CIK and determines necessary filing items and sections.
3. **Retrieval**: Uses `edgar` python library (wrapping EDGAR tools) to fetch documents under SEC complaint User-Agent headers.
4. **NLP Preprocessing**: Compresses raw document text if it exceeds token thresholds by extracting headings and summary sentences.
5. **LLM Extraction**: Identifies candidate risks from evidence matching the taxonomy.
6. **LLM Scoring**: Computes materiality, specificity, evidence, and horizon scores out of 20.
7. **Compliance Pass**: Removes price targets, predictions, advice and appends the standard caveat.
8. **Export**: Writes out the report in CSV and Markdown.
