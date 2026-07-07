# RiskBrief Agent MVP

RiskBrief Agent is an ADK 2.x financial disclosure workflow that converts public SEC EDGAR filing disclosures into a concise, auditable **risk register** for portfolio risk analysts and investment analysts.

This is a controlled, evidence-grounded agentic workflow equipped with an autonomous planning agent, local NLP preprocessing, rubric scoring, safety guardrails, token/cost telemetry, backend status indicators, and a dark glassmorphic Next.js frontend web UI.

---

## 🛠️ Features

*   **Autonomous Planning Agent**: No manual filing checklist boxes. The agent reads the analyst's custom guidance and dynamically builds a `RetrievalPlan` specifying which ticker(s), years, report types, and sections to query.
*   **Targeted Ticker & Year Resolution**: Intelligently identifies calendar/fiscal report dates and specific quarters (e.g. Q2/Q4) even for companies with offset fiscal calendars (e.g., Apple Inc.).
*   **Pre-retrieval Security Guards**: Instantly intercept and refuse requests exceeding limits (max 2 tickers, report spans exceeding 13 months, or off-topic subjects like weather and trading advice) without invoking expensive LLM retrieval loops.
*   **Dual-Layer Safety Pass**: Rejects invalid, non-public, or predictive statements via Regex rules (Layer 1) and refines output language and metadata formatting using a final Compliance Safety Agent (Layer 2).
*   **Disclosure Risk Scoring**: Grades risks out of 20 using the *Disclosure Risk Score v1* factors (Materiality, Specificity, Evidence, Time Horizon).
*   **Token & Cost Telemetry**: Real-time billing estimation for Gemini models, incorporating planning costs.
*   **Report Exports**: Direct exports to Markdown and CSV files.

---

## 📂 Repository Structure

```text
agy-riskbrief-agent/
  pyproject.toml             # Python backend dependencies
  README.md                  # This local setup and demo guide
  .env.example               # Template environment variables config
  
  docs/                      # Architecture and Reference Guides
    agent_design.md          # Deterministic vs. Agentic flow & cooperation doc
    scoring_rubric.md        # Disclosure Risk Score v1 criteria
    troubleshooting.md       # Setup issues, credentials, and port conflicts
    
  examples/                  # Showcase Artifacts
    sample-risk-register.md  # Sanitized example report
    sample-risk-register.csv # Sanitized example CSV register
    sample-json-response.json # Sample FastAPI response payload
  
  apps/
    web/                     # Next.js React Web Frontend
      src/app/page.tsx       # Polling, states, and health pollers
      src/components/        # Dashboard tables, forms, and progress views
      
  services/
    api/                     # FastAPI Backend API Server
      main.py                # Server entrypoint, startup checks, /api/health
      routes/                # API Endpoints
      
  src/
    riskbrief_agent/         # Core ADK Workflow and Agent Logic
      runner.py              # Main sequential pipeline orchestrator
      nlp_preprocessor.py    # Local text chunking and compression
      workflow/              # Validation, planning, retrieval, cost steps
      agents/                # Cognitive LLM Agents (Extraction, Scoring, Compliance)
      callbacks/             # ADK tool, output, and telemetry callbacks
```

---

## 🚀 Setup & Installation

### 1. Retrieve the Repository
Clone the project from GitHub and navigate to the project root:
```bash
git clone https://github.com/hongchit/agy-riskbrief-agents.git
cd agy-riskbrief-agents
```

### 2. Open in Editor
*   **VS Code / Antigravity IDE**: Open the folder (`File > Open Folder...` and select `agy-riskbrief-agents`).
*   Select the virtual environment python interpreter (`.venv/bin/python`) when prompted.

### 3. Configure Environment Variables
Create a `.env` file in the root directory:
```bash
cp .env.example .env
```
Open `.env` and fill in your GCP credentials and defaults:
```env
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=global
DEFAULT_SEC_EMAIL=analyst@company.com
DEFAULT_SEC_ORGANIZATION=Asset Management LLC
```

### 4. Install Backend Dependencies
Set up the virtual environment and sync Python dependencies:
```bash
uv sync
agents-cli install
```

### 5. Run the Backend API
Start the FastAPI API server (runs on `http://localhost:8000`). Startup checks will verify your credentials:
```bash
uv run python services/api/main.py
```

### 6. Setup and Run the Frontend
Install Node packages and launch the dev server (runs on `http://localhost:3000`):
```bash
cd apps/web
npm install
npm run dev
```

---

## 🎮 Running the Demo

1.  Open your browser to **`http://localhost:3000`**.
2.  Observe the **Backend Status** indicator in the header (polls health status every 10s to verify connection).
3.  Enter a ticker symbol (e.g. `AAPL`, `NVDA`) and write custom guidance in the **Analyst Custom Guidance** field (e.g., *"Show me supply chain risks in 2024 Q2 and 2025 Q2"*).
4.  Submit and watch the **Progress Panel** cycle through stages.
5.  Try entering off-topic queries like `"Is it going to rain?"` or `"Should I buy NVDA?"` and watch the guardrails block it immediately with a redirection notice.

---

## 🖼️ Product Walkthrough

### Main Dashboard

![RiskBrief main dashboard](<docs/screenshots/00 Screenshot Main.png>)

The dashboard keeps the full workflow in one place: SEC identity, request inputs, progress, report results, scoring, costs, exports, and caveat. This lets an analyst move from request to evidence-backed risk register without switching tools.

### SEC Identity

![SEC identity form](<docs/screenshots/01 Screenshot - SEC Identity.png>)

The SEC identity section captures the contact details required for responsible EDGAR access. Requiring an analyst email before retrieval helps the system follow SEC programmatic access expectations and prevents anonymous filing requests.

### RiskBrief Input

![RiskBrief input form](<docs/screenshots/02 Screenshot - Input.png>)

The input area accepts a company ticker, optional risk category filters, and custom analyst instructions. This gives users control over the scope of the review while still allowing the planning agent to determine the correct filings and sections.

### Progress Status

![Progress status panel](<docs/screenshots/09 Screenshot - Progress Status.png>)

The progress panel shows each stage of the workflow as it runs, including validation, retrieval, preprocessing, extraction, scoring, compliance, and export. This improves usability during longer filing analysis runs because the analyst can see that work is advancing.

### Report Overview and Summary

![Report overview and executive summary](<docs/screenshots/03 Screenshot - Report Overview & Summary.png>)

The report overview shows the company name, ticker, filings used, and filing dates. The executive summary condenses the risk register findings, and if NLP preprocessing was applied, the UI indicates that explicitly for transparency.

### Risk Register Table

![Risk register table](<docs/screenshots/04 Screenshot - Report - Risk Register Table.png>)

The risk register table presents the top risks with theme, category, score, rating, summary, evidence, and follow-up action. This makes the output usable as an analyst review artifact rather than a free-form model response.

### Rubric

![Risk scoring rubric](<docs/screenshots/05 Screenshot - Rubrics.png>)

The rubric explains how scores are calculated across Materiality, Specificity, Evidence, and Time Horizon. Showing the scoring basis helps users understand why a risk was rated Critical, High, Medium, or Low.

### Token and Cost Telemetry

![Token and cost telemetry](<docs/screenshots/06 Screenshot - Cost Calculation.png>)

The telemetry panel reports filing-text tokens, prompt/input tokens, generated/output tokens, estimated total LLM cost, and the model used, typically `gemini-2.5-flash`. This gives reviewers operational visibility into cost and model usage.

### Export

![Markdown and CSV exports](<docs/screenshots/07 Screenshot - Export MD CSV.png>)

The export controls provide Markdown and CSV downloads. Markdown is useful for narrative reports and review notes, while CSV supports spreadsheet analysis, filtering, and downstream portfolio-risk workflows.

### Disclaimer

![RiskBrief disclaimer](<docs/screenshots/08 Screenshot - Disclaimer.png>)

The caveat makes the system boundary explicit: RiskBrief is a research-support workflow based on public SEC disclosures and does not provide investment, legal, accounting, tax, trading, or buy/sell/hold advice.

---

## 🧪 Running Tests

Run all unit and integration tests:
```bash
uv run python -m pytest tests/unit tests/integration
```

---

## 📖 Deep-Dive Documentation

*   Read the **[Agent Design Document](file:///workspaces/agy-riskbrief-agents/docs/agent_design.md)** to inspect the hybrid architecture, deterministic versus agentic steps, and cooperative multi-agent flow.
*   Review the **[Scoring Rubric Documentation](file:///workspaces/agy-riskbrief-agents/docs/scoring_rubric.md)** to see the granular criteria for the *Disclosure Risk Score v1*.
*   Refer to the **[Troubleshooting Guide](file:///workspaces/agy-riskbrief-agents/docs/troubleshooting.md)** for GCP permissions, Node build errors, and SEC compliance issues.
