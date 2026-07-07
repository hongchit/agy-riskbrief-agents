# RiskBrief Agent Architecture

## Component Overview

```mermaid
flowchart TD
    User["Analyst"] --> Web["Next.js Web UI<br/>apps/web"]

    Web -->|POST /api/riskbrief| Api["FastAPI Backend<br/>services/api"]
    Api -->|starts background task| Runner["RiskBrief Workflow Runner<br/>src/riskbrief_agent/runner.py"]
    Api -->|returns task_id| Web
    Web -->|polls GET /api/riskbrief/status/:task_id| Api
    Api -->|progress/result payload| Web

    subgraph Workflow["RiskBrief Workflow"]
        Validate["Input validation and redirect checks<br/>Python"]
        Plan["Planning agent<br/>RetrievalPlan"]
        Retrieve["Filing retrieval controller<br/>Python"]
        Preprocess["Local NLP preprocessing<br/>chunking, token estimates, compression"]
        Extract["Risk extraction agent<br/>LLM"]
        Score["Risk scoring agent<br/>LLM"]
        Compliance["Compliance safety pass<br/>LLM"]
        Telemetry["Token and cost telemetry<br/>Python"]
        Export["Markdown and CSV export<br/>Python"]
    end

    Runner --> Validate
    Validate -->|valid request| Plan
    Validate -->|blocked request| Completed["Completed response<br/>refusal or validation error"]
    Plan --> Retrieve
    Retrieve --> Preprocess
    Preprocess --> Extract
    Extract --> Score
    Score --> Compliance
    Compliance --> Telemetry
    Telemetry --> Export

    subgraph EdgarBoundary["Read-only SEC EDGAR retrieval boundary"]
        EdgarClient["EDGAR client wrapper<br/>mcp_servers/riskbrief_edgar_mcp"]
        Sec["SEC EDGAR<br/>public filings"]
    end

    Retrieve -->|resolve ticker, fetch sections, latest 8-K| EdgarClient
    EdgarClient -->|identified, rate-limited requests| Sec
    Sec -->|filing metadata and section text| EdgarClient
    EdgarClient -->|FilingEvidenceBundle| Retrieve

    Export --> Artifacts["Generated artifacts<br/>Markdown / CSV"]
    Export --> Result["Final risk register response<br/>summary, risks, caveat, costs, artifact URLs"]
    Completed --> Api
    Result --> Api
    Artifacts --> ArtifactApi["Artifact endpoints<br/>/api/artifacts/markdown<br/>/api/artifacts/csv"]
    ArtifactApi --> Web
```

## Details of steps

1. **Input Validation**: Verifies email formatting and US stock/ETF tickers. Redirects investment advice prompts.
2. **Planning**: Resolves ticker CIK and determines necessary filing items and sections.
3. **Retrieval**: Uses the EDGAR client wrapper to fetch documents under SEC-compliant User-Agent headers.
4. **NLP Preprocessing**: Compresses raw document text if it exceeds token thresholds by extracting headings and summary sentences.
5. **LLM Extraction**: Identifies candidate risks from evidence matching the taxonomy.
6. **LLM Scoring**: Computes materiality, specificity, evidence, and horizon scores out of 20.
7. **Compliance Pass**: Removes price targets, predictions, advice and appends the standard caveat.
8. **Export**: Writes out the report in CSV and Markdown.
