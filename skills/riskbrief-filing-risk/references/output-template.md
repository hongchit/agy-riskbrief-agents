# Output Template Reference

RiskBrief outputs are generated in Markdown (.md) and comma-separated value (.csv) formats.

## Markdown Format
Must include:
1. Header metadata
2. Executive Summary (3-5 sentences)
3. Structured Risk Register Table (Theme, Category, Summary, Score, Rating, Evidence, Follow-up)
4. List of sections reviewed
5. Preprocessing note
6. Regulatory safety caveat
7. Token and cost summary

## CSV Format
Columns:
- `ticker`, `company_name`, `filing_form`, `filing_date`, `section`, `risk_theme`, `category`, `summary`, `materiality`, `specificity`, `evidence_strength`, `time_horizon`, `total_score`, `rating`, `evidence`, `follow_up`, `comparison_status`, `preprocessing_applied`
