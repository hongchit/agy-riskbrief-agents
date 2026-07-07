import csv
import io
from src.riskbrief_agent.schemas.risk_register import RiskRegister

def generate_csv(
    register: RiskRegister,
    ticker: str,
    company_name: str,
    form_type: str,
    filing_date: str
) -> str:
    """Generate CSV content for the risk register matching the required columns.

    Args:
        register: The RiskRegister data.
        ticker: Ticker symbol (e.g. NVDA).
        company_name: Name of the company.
        form_type: Primary form type (e.g. 10-K).
        filing_date: Filing date.

    Returns:
        CSV string content.
    """
    output = io.StringIO()
    writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL)

    # Columns as specified in section 15
    columns = [
        "ticker",
        "company_name",
        "filing_form",
        "filing_date",
        "section",
        "risk_theme",
        "category",
        "summary",
        "materiality",
        "specificity",
        "evidence_strength",
        "time_horizon",
        "total_score",
        "rating",
        "evidence",
        "follow_up",
        "comparison_status",
        "preprocessing_applied"
    ]
    
    writer.writerow(columns)

    for row in register.risk_register:
        writer.writerow([
            ticker,
            company_name,
            form_type,
            filing_date,
            row.evidence, # section name where evidence lies
            row.risk_theme,
            row.category,
            row.summary,
            row.materiality,
            row.specificity,
            row.evidence_strength,
            row.time_horizon,
            row.total_score,
            row.rating,
            row.evidence, # evidence snippet / ref
            row.follow_up,
            row.comparison_status or "",
            "True" if register.preprocessing_applied else "False"
        ])

    return output.getvalue()
