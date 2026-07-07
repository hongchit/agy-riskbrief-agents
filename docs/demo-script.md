# RiskBrief Agent Demo Script

Follow this script to demonstrate the RiskBrief Agent MVP capabilities:

## 1. Local setup
- Run the FastAPI backend:
  ```bash
  uv run python services/api/main.py
  ```
- Run the Next.js web application:
  ```bash
  cd apps/web
  npm run dev
  ```
- Open your browser to `http://localhost:3000`.

## 2. Standard Risk Register
1. Provide your compliance email in the **SEC EDGAR Identity** form.
2. Enter `NVDA` in the ticker field.
3. Keep default settings (categories: All, primary: Item 1A).
4. Click **Generate Risk Register**.
5. Watch the **Progress Panel** cycle through stages (resolving ticker, retrieving filing, pre-processing, extracting, scoring, compliance).
6. Review the resulting **Filing Information**, **Executive Summary**, **Risk Register Table**, and **Token/Cost Summary**.

## 3. Redirection demonstration
1. Change the ticker to `Should I buy NVDA?`.
2. Click **Generate Risk Register**.
3. Notice that the system immediately rejects the prompt with a compliance statement advising that buy/sell recommendations are not supported.

## 4. Comparisons and updates
1. Check the box **Compare with previous annual report (10-K)** and **Include latest 10-Q Item 1A**.
2. Click **Generate**.
3. Review the comparison status column (e.g. New, Expanded, Unchanged) for NVDA's annual risk updates.
