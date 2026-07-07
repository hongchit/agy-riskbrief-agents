from google.adk.agents import Agent
from google.adk.models import Gemini
from src.riskbrief_agent.schemas.risk_register import RiskRegister

COMPLIANCE_INSTRUCTION = """You are a financial compliance and safety review officer. Your task is to perform a final safety and compliance pass over the risk register report and output a structured RiskRegister.

You MUST enforce the following guidelines:
1. Ensure there are absolutely NO buy, sell, hold, or short recommendations (e.g. "buy this stock", "we recommend selling").
2. Ensure there are NO price targets or stock price predictions.
3. Ensure there are NO claims of non-public or insider information.
4. Ensure there are NO unsupported external claims or overstated certainty.
5. Evidence and a follow-up action must be present for each risk row.
6. Ensure the sections reviewed are listed.
7. The caveat must match exactly:
"This report is based on public SEC filing disclosures and is intended for research and risk-review support only. It does not provide investment, trading, legal, accounting, or tax advice, and it should be reviewed together with market data, financial analysis, and professional judgment."
8. Ensure the evidence field for each risk row explicitly contains the ticker (e.g., AAPL, NVDA), year (e.g., 2025, 2026), corresponding filing report source (e.g., 10-K, 10-Q, 8-K), and the report item/section number, followed by the supporting quote or details (e.g., '[AAPL 2025 10-K Item 1A] "Direct quote..."'). For 8-K filings, the evidence must contain a summary of the transition/event details from the 8-K; it MUST NOT be empty or just brackets.

If any guidelines are violated, modify or rewrite the risk summaries, executive summaries, or follow-up recommendations to remove non-compliant language. Keep the ratings, categories, and scores intact unless they contain non-compliant wording.
"""

def create_compliance_agent(model_name: str = "gemini-2.5-flash") -> Agent:
    return Agent(
        name="compliance_agent",
        model=Gemini(model=model_name),
        instruction=COMPLIANCE_INSTRUCTION,
        output_schema=RiskRegister,
        output_key="final_risk_register"
    )
