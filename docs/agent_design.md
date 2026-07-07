# Agent Design Document

This document outlines the architectural patterns and cooperation model of the **RiskBrief Agent** system. It details the hybrid deterministic-agentic design, cognitive workflow, and compliance guardrails.

---

## 🏗️ Architecture & Data Flow

```mermaid
flowchart TD
    User["User request with ticker and guidance"] --> Validate["Input validation and redirection check"]
    Validate -->|Valid request| PlanAgent["Planning agent builds retrieval plan"]
    Validate -->|Blocked request| Refusal["Return refusal or validation error"]
    PlanAgent --> SpanCheck["Constraint guardrail checks report span and ticker count"]
    SpanCheck --> Retrieve["SEC EDGAR retrieval through MCP client"]
    Retrieve --> LocalNLP["NLP preprocessing summarizes large filing text"]
    LocalNLP --> ExtractAgent["Extraction agent identifies raw risks"]
    ExtractAgent --> ScoreAgent["Scoring agent applies disclosure risk rubric"]
    ScoreAgent --> ComplianceAgent["Compliance agent refines language and caveat"]
    ComplianceAgent --> Export["Markdown and CSV artifact exporters"]
    Export --> UI["Dashboard UI view"]
```

---

## ⚖️ Deterministic Python vs. LLM Agents

To minimize costs, optimize latency, and maximize reliability, RiskBrief uses a **hybrid design** that divides tasks between deterministic Python code and LLM agents.

| Step | Type | Implementation | Rationale for Choice |
| :--- | :--- | :--- | :--- |
| **Input Validation** | Deterministic | Regex matches, length checks, script filters | Fast, cost-free fast-path rejection of obvious off-topic/dangerous inputs before invoking expensive LLM calls. |
| **Filing Planning** | Agentic | Planning Agent (`gemini-2.5-flash`) | Analyzes unstructured analyst guidance to dynamically extract tickers, filing forms, sections, and target years. |
| **Constraint Guardrails** | Deterministic | Date comparisons, list length checks | Guarantees compliance with constraints (e.g. max 2 tickers, report span $\le 13$ months) with absolute certainty. |
| **SEC EDGAR Retrieval** | Deterministic | SEC EDGAR MCP Client | Fetches filings using stable, secure SEC rate-limiting and identity enforcement protocols. |
| **NLP Preprocessing** | Deterministic | Text chunking, token estimation, truncation | Low-latency reduction of context length prior to passing disclosures to the LLM. |
| **Risk Extraction** | Agentic | Extraction Agent (`gemini-2.5-flash`) | Cognitive analysis of disclosures to identify grounded, company-specific risks matching taxonomy. |
| **Risk Scoring** | Agentic | Scoring Agent (`gemini-2.5-flash`) | Multi-dimensional rubric evaluation against the *Disclosure Risk Score v1*. |
| **Compliance Pass** | Agentic | Compliance Agent (`gemini-2.5-flash`) | Final audit to strip price targets, buy/sell recommendations, and format evidence metadata. |

---

## 🤝 Cooperative Agent Model

Three specialized LLM agents cooperate in a sequential chain to construct the final risk register:

1.  **Planning Agent (`risk_planning_agent`)**: Formulates the data-gathering plan. It translates the analyst's goals into specific SEC filings, quarters, and years to fetch.
2.  **Extraction Agent (`risk_extraction_agent`)**: Acts as the reader. It reviews the retrieved, preprocessed filing disclosures to extract key risk themes matching a 12-category taxonomy. It directly addresses the analyst's guidance in its initial `executive_summary`.
3.  **Scoring Agent (`risk_scoring_agent`)**: Acts as the evaluator. It takes the candidate risks and evaluates each one against the scoring rubric (out of 20), outputting granular scores for Materiality, Specificity, Evidence, and Time Horizon.
4.  **Compliance Agent (`compliance_agent`)**: Acts as the editor and safety officer. It reviews the scored risk list and initial executive summary, formats evidence brackets with exact provenance metadata (e.g., `[AAPL 2025 10-K Item 1A]`), and strips any non-compliant investment recommendations or price predictions, appending the strict regulatory caveat.

---

## 🛡️ Guardrails & Safety Deep Dive

*   **Blocked Investment Advice**: Regex rules in Layer 1 block recommendations immediately. The Compliance Agent (Layer 2) rewires any sentences expressing "buy", "sell", or "hold" intent.
*   **SEC EDGAR Identity Enforcement**: The MCP client rejects requests unless a valid analyst email is provided. This satisfies the SEC EDGAR user-agent policy, preventing IP bans.
*   **No Private / Insider Data**: The workflow only communicates with the public SEC EDGAR database. It refuses requests asking for "non-public" or "insider" data.
*   **Output Caveat**: The final response always appends a strict regulatory disclaimer warning users that the report is for research support only.
