# RiskBrief Agent Architecture

## Component Overview

```mermaid
flowchart TD
    User["Analyst"] --> Web["Next.js Web UI"]

    Web -->|Submit request| Api["FastAPI Backend"]
    Api -->|Start background task| Runner["RiskBrief Workflow Runner"]
    Api -->|Return task ID| Web
    Web -->|Poll status endpoint| Api
    Api -->|Return progress or result| Web

    subgraph Workflow["RiskBrief Workflow"]
        Validate["Input validation and redirect checks"]
        Plan["Planning agent"]
        Retrieve["Filing retrieval controller"]
        Preprocess["Local NLP preprocessing"]
        Extract["Risk extraction agent"]
        Score["Risk scoring agent"]
        Compliance["Compliance safety pass"]
        Telemetry["Token and cost telemetry"]
        Export["Markdown and CSV export"]
    end

    Runner --> Validate
    Validate -->|Valid request| Plan
    Validate -->|Blocked request| Completed["Refusal or validation error"]
    Plan --> Retrieve
    Retrieve --> Preprocess
    Preprocess --> Extract
    Extract --> Score
    Score --> Compliance
    Compliance --> Telemetry
    Telemetry --> Export

    subgraph EdgarBoundary["Read-only SEC EDGAR retrieval boundary"]
        EdgarClient["EDGAR client wrapper"]
        Sec["SEC EDGAR public filings"]
    end

    Retrieve -->|Resolve ticker and fetch filing sections| EdgarClient
    EdgarClient -->|Identified rate-limited requests| Sec
    Sec -->|Filing metadata and section text| EdgarClient
    EdgarClient -->|FilingEvidenceBundle| Retrieve

    Export --> Artifacts["Generated Markdown and CSV artifacts"]
    Export --> Result["Final risk register response"]
    Completed --> Api
    Result --> Api
    Artifacts --> ArtifactApi["Artifact download endpoints"]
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
