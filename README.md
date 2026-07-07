# RiskBrief Agent MVP

RiskBrief Agent is an ADK 2.x financial disclosure workflow that converts public SEC EDGAR filing disclosures into a concise, auditable **risk register** for portfolio risk analysts and investment analysts.

This is a controlled, evidence-grounded agentic workflow equipped with local NLP preprocessing, rubric scoring, safety guardrails, token/cost telemetry, and a dark glassmorphic Next.js frontend web UI.

---

## 🛠️ Features

*   **U.S. Stocks and ETFs Only**: Resolves ticker symbols to SEC CIK/Corporate identities.
*   **Item 1A Risk Factors**: Primary source evaluation for latest 10-K and 10-Q reports.
*   **Optional Sections Context**: Incorporates 10-K Item 7 (MD&A / Liquidity) and Item 7A (Market Risk) dynamically based on the requested categories.
*   **Latest 8-K Summaries**: Fetches the latest current report items and summarizes events.
*   **Consecutive 10-K Comparisons**: Identifies changes (New, Expanded, Intensified, Unchanged, Reduced, Removed) for reports filed within a 13-month window.
*   **Local NLP Preprocessing**: Intelligently compresses raw filing sections exceeding token thresholds by extracting risk headings and summarizing details.
*   **Scoring Rubric**: Scores risks out of 20 using the *Disclosure Risk Score v1* factors (Materiality, Specificity, Evidence, Time Horizon).
*   **Safety Guardrails**: Implements strict input & output filtering. Prevents stock predictions, price targets, or buy/sell/hold recommendations.
*   **Token & Cost Telemetry**: Real-time pricing metadata accumulation and reporting for Gemini models.
*   **Report Exports**: Instant exports to Markdown and CSV files.

---

## 📁 Repository Structure

```text
agy-riskbrief-agent/
  pyproject.toml             # Python backend dependencies
  README.md                  # This local setup and demo guide
  PRODUCTION.md              # Production deployment, CI/CD, and scaling guide
  .env.example               # Template environment variables config
  
  apps/
    web/                     # Next.js React Web Frontend
      src/app/page.tsx       # Coordinate components and API polling
      src/components/        # UI widgets (Forms, Tables, Progress panels)
      src/services/          # API Client calls
      src/types/             # TypeScript type definitions
      
  services/
    api/                     # FastAPI Backend API Server
      main.py                # Server entrypoint and CORS config
      routes/                # Endpoints (/api/riskbrief, /api/artifacts)
      schemas/               # Pydantic requests & responses validation
      
  src/
    riskbrief_agent/         # Core ADK Workflow and Agent Logic
      agent.py               # Root BaseAgent wrapper for CLI/Playground integration
      runner.py              # Main sequential pipeline orchestrator
      nlp_preprocessor.py    # Local text chunking and compression
      workflow/              # Validation, planning, retrieval, cost steps
      agents/                # Cognitive LLM Agents (Extraction, Scoring, Compliance)
      callbacks/             # ADK tool, output, and telemetry callbacks
      artifacts/             # Markdown and CSV writer generators
      config/                # Model pricing, risk taxonomy, and scoring yaml
      
  mcp_servers/
    riskbrief_edgar_mcp/     # Read-only SEC EDGAR MCP Server
      server.py              # FastMCP server runner
      edgar_client.py        # Edgar library client integrations
      tools.py               # Declared tool execution methods
```

---

## ⚙️ Prerequisites

Ensure you have the following installed on your machine:
1.  **Python 3.11+** and **[uv](https://docs.astral.sh/uv/)** (Python package manager).
2.  **Node.js LTS** (for the Next.js frontend).
3.  **Google Cloud SDK** (authenticated with Application Default Credentials).

---

## 🚀 Local Development Setup

### 1. Configure Environment Variables
Create a `.env` file in the root directory:
```bash
cp .env.example .env
```
Open `.env` and fill in your GCP project ID:
```env
GOOGLE_APPLICATION_CREDENTIALS=service-account.json
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=global
```

### 2. Install Python Dependencies
Sync all virtual environment packages:
```bash
uv sync
agents-cli install
```

### 3. Run the Backend API
Start the FastAPI server (runs on `http://localhost:8000`):
```bash
uv run python services/api/main.py
```

### 4. Setup and Run the Frontend
Install Node packages and launch the dev server (runs on `http://localhost:3000`):
```bash
cd apps/web
npm install
npm run dev
```

---

## 🎮 Running the Demo

1.  Open your browser to **`http://localhost:3000`**.
2.  Provide a valid email in the **SEC EDGAR Identity** form (required for SEC compliance).
3.  Enter a ticker symbol (e.g. `NVDA`, `AAPL`, `TSLA`).
4.  Submit the request and observe the **Progress Panel** cycle through stages (resolving ticker, pre-processing text, extracting, scoring, compliance, and exporting artifacts).
5.  Try clicking one of the **💡 Example Scenarios** on the left column to test:
    *   **TSLA**: Filter by "Regulatory / legal risk".
    *   **AAPL**: Include 10-Q quarterly updates.
    *   **NVDA**: Perform consecutive 10-K comparisons.
6.  Try typing a redirected prompt like `"Should I buy NVDA?"` and watch the guardrails immediately block and format a compliant refusal.
7.  Click **Export Markdown** or **Export CSV** to save reports locally.

---

## 🧪 Running Tests

We use `pytest` for all unit and integration testing:
```bash
uv run python -m pytest tests/unit tests/integration
```

---

## ⚠️ Professional Caveat

This report is based on public SEC filing disclosures and is intended for research and risk-review support only. It does not provide investment, trading, legal, accounting, or tax advice, and it should be reviewed together with market data, financial analysis, and professional judgment.
