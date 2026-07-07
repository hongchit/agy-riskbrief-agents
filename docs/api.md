# FastAPI API Reference

This document outlines the API endpoints exposed by the FastAPI backend server, including requests, responses, error handling, and artifact retrieval structures.

---

## 📡 Base URL
The backend API runs by default on:
```text
http://localhost:8000
```

---

## 🚪 Endpoints

### 1. Health Status (`GET /api/health`)
Used for readiness checks, startup validations, and frontend status indicator widgets.

*   **Request**: `GET /api/health`
*   **Response (200 OK - Healthy)**:
    ```json
    {
      "status": "healthy",
      "errors": []
    }
    ```
*   **Response (200 OK - Degraded Config)**:
    ```json
    {
      "status": "degraded",
      "errors": [
        "Google Application Credentials are not configured. Vertex AI calls may fail."
      ]
    }
    ```

---

### 2. Submit Risk Register Request (`POST /api/riskbrief`)
Submits a ticker and custom guidance to the background agent execution queue.

*   **Request**: `POST /api/riskbrief`
*   **Headers**: `Content-Type: application/json`
*   **Body Schema (`RiskBriefRequest`)**:
    ```json
    {
      "ticker": "AAPL",
      "email": "analyst@company.com",
      "organization": "Asset Management LLC",
      "categories": ["Supply chain risk", "Regulatory / legal risk"],
      "analyst_guidance": "Focus on supply chain and digital store fee updates for 2024 Q4 and 2025 Q1."
    }
    ```
*   **Response (202 Accepted)**:
    Returns the unique `task_id` for polling progress.
    ```json
    {
      "task_id": "8b5f3a02-c941-482d-bf06-3829ad4148b1",
      "status": "pending",
      "message": "Workflow task successfully scheduled."
    }
    ```
*   **Response (422 Unprocessable Entity - Validation Error)**:
    Triggers if ticker format is invalid, email format is incorrect, or guidance exceeds 100 characters.
    ```json
    {
      "detail": [
        {
          "loc": ["body", "analyst_guidance"],
          "msg": "ensure this value has at most 100 characters",
          "type": "value_error.any_str.max_length",
          "limit_value": 100
        }
      ]
    }
    ```

---

### 3. Poll Workflow Progress (`GET /api/riskbrief/progress/{task_id}`)
Polls the execution state, percentage completion, and results of a submitted task.

*   **Request**: `GET /api/riskbrief/progress/8b5f3a02-c941-482d-bf06-3829ad4148b1`
*   **Response (200 OK - Running)**:
    ```json
    {
      "task_id": "8b5f3a02-c941-482d-bf06-3829ad4148b1",
      "status": "running",
      "progress": 60,
      "message": "Extracting risks from SEC disclosures...",
      "result": null
    }
    ```
*   **Response (200 OK - Completed)**:
    Includes the full cost summaries, verified risk register, metadata, and artifact download endpoints.
    ```json
    {
      "task_id": "8b5f3a02-c941-482d-bf06-3829ad4148b1",
      "status": "completed",
      "progress": 100,
      "message": "Completed",
      "result": {
        "status": "completed",
        "company": {
          "ticker": "AAPL",
          "company_name": "Apple Inc."
        },
        "filings_reviewed": [
          {
            "form_type": "10-K",
            "filing_date": "2024-10-31",
            "accession_number": "0000320193-24-000123"
          }
        ],
        "preprocessing": { "applied": false, "message": null },
        "executive_summary": "Apple faces supply chain issues...",
        "risk_register": [
          {
            "id": 1,
            "risk_theme": "Supply Chain Concentration",
            "category": "Supply chain risk",
            "priority": "HIGH",
            "total_score": 15,
            "materiality": 4,
            "specificity": 4,
            "evidence_score": 4,
            "time_horizon": 3,
            "evidence": "[AAPL 2024 10-K Item 1A] \"Our manufacturing...\"",
            "follow_up_action": "Diversify supplier base."
          }
        ],
        "sections_reviewed": ["10-K Item 1A"],
        "caveat": "This report is based on public SEC disclosures...",
        "cost_summary": {
          "filing_text_tokens": 12450,
          "input_tokens": 1650,
          "output_tokens": 820,
          "input_cost": 0.000247,
          "output_cost": 0.000492,
          "total_cost": 0.000739,
          "model_used": "gemini-2.5-flash"
        },
        "artifacts": {
          "markdown_url": "/api/artifacts/markdown?filename=riskbrief_AAPL_2024_10K.md",
          "csv_url": "/api/artifacts/csv?filename=riskbrief_AAPL_2024_10K.csv"
        }
      }
    }
    ```

---

### 4. Artifact Retrieval (`GET /api/artifacts/markdown` & `GET /api/artifacts/csv`)
Downloads generated reports.

*   **Request**: `GET /api/artifacts/markdown?filename=riskbrief_AAPL_2024_10K.md`
*   **Response**: Returns the raw Markdown file stream (`text/markdown`) or CSV stream (`text/csv`) with attachment headers for direct browser download.
*   **Response (404 Not Found)**:
    ```json
    {
      "detail": "Artifact file not found."
    }
    ```
