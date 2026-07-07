# Scoring Rubric Documentation

This document defines the **Disclosure Risk Score v1** used by the Scoring Agent to evaluate and score risks extracted from SEC filing disclosures.

---

## 📊 Rubric Overview

Each extracted risk is graded on four distinct dimensions (0 to 5 points each), producing a maximum total score of **20 points**.

```text
Total Disclosure Risk Score = Materiality + Specificity + Evidence + Time Horizon
```

---

## 📈 Evaluation Dimensions

### 1. Materiality (0–5 Points)
Measures the potential financial, operational, or legal impact of the risk on the company's business model, balance sheet, or revenue stream.
*   **5 points**: Catastrophic impact (e.g. potential bankruptcy, loss of a core business segment representing >30% of revenue, critical regulatory shutdown).
*   **3–4 points**: Significant impact (e.g. major supply chain disruption, litigation with material financial penalties, loss of a key customer).
*   **1–2 points**: Moderate/Low impact (e.g. localized operating cost increase, minor regulatory compliance changes).
*   **0 points**: Insignificant or no impact.

### 2. Specificity (0–5 Points)
Assesses how customized the risk is to the company's unique circumstances versus being a generic industry boilerplate warning.
*   **5 points**: Highly specific. Names specific components, customer concentrations, country locations, or specialized technologies (e.g. naming the exact manufacturer or supplier).
*   **3–4 points**: Moderately specific. Grounded in the company's actual operating lines but using some standard industry terms.
*   **1–2 points**: Generic boilerplate. Statements that could apply to any public corporation (e.g. "We face competition in our market").
*   **0 points**: No specificity whatsoever.

### 3. Evidence (0–5 Points)
Measures how strongly and explicitly the risk is backed by facts, figures, or direct disclosures inside the retrieved SEC text.
*   **5 points**: Supported by direct quotes, concrete metrics, or clear factual statements in the filing disclosures.
*   **3–4 points**: Supported by general statements or descriptions in the filing, but lacking exact quotes or numerical figures.
*   **1–2 points**: Loosely implied by the text, requiring speculation or extrapolation.
*   **0 points**: No supporting text or evidence found in the filing.

### 4. Time Horizon (0–5 Points)
Evaluates the immediacy and urgency of the risk.
*   **5 points**: Immediate/Current. The risk is actively occurring or highly likely to materialize within the next 3–6 months.
*   **3–4 points**: Short-term. Likely to materialize within the next 12 months.
*   **1–2 points**: Medium/Long-term. Strategic or systemic risks that may manifest over several years.
*   **0 points**: Theoretical or undefined time horizon.

---

## 🏷️ Rating Labels

Based on the total score out of 20, risks are assigned one of the following priority labels:

| Score Range | Priority Label | Visual Color Code | Action Required |
| :--- | :--- | :--- | :--- |
| **16 – 20** | **CRITICAL** | Red 🔴 | Immediate board-level/portfolio review required. |
| **11 – 15** | **HIGH** | Orange 🟠 | Active monitoring and mitigation required. |
| **6 – 10** | **MEDIUM** | Yellow 🟡 | Routine disclosure tracking. |
| **1 – 5** | **LOW** | Green 🟢 | Acceptable operational risk level. |

---

## 📝 Example Scenarios

### Example 1: Critical Risk (Score: 18/20)
*   **Theme**: Export Control Restrictions (NVIDIA)
*   **Materiality**: **5/5** (U.S. export controls on GPU shipments block access to significant regional markets representing billions in revenue).
*   **Specificity**: **5/5** (Specifically names the exact product families and export restriction licenses).
*   **Evidence**: **5/5** (Explicitly quotes Nvidia's 10-K statement on inventory write-downs and loss of revenue).
*   **Time Horizon**: **3/5** (Ongoing risk over the next 12 months).

### Example 2: Low Risk (Score: 4/20)
*   **Theme**: General Competition
*   **Materiality**: **1/5** (Standard market competition without unique structural disadvantages).
*   **Specificity**: **1/5** (Boilerplate "we face intense competition" without naming peers or specific segments).
*   **Evidence**: **2/5** (General statements in filing).
*   **Time Horizon**: **0/5** (Indefinite timeline).
