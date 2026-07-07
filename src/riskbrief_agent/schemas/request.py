from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

class RiskBriefRequest(BaseModel):
    email: EmailStr = Field(description="Valid user email for SEC EDGAR access compliance.")
    organization: Optional[str] = Field(None, description="Optional organization name for SEC User-Agent header.")
    ticker: str = Field(description="US stock or ETF ticker (e.g., NVDA, AAPL).")
    request_type: str = Field("create_risk_register", description="Request type, e.g. create_risk_register.")
    categories: List[str] = Field(default_factory=lambda: ["All"], description="Risk categories to extract or filter.")
    include_item_7: bool = Field(False, description="Whether to include 10-K Item 7 (MD&A).")
    include_item_7a: bool = Field(False, description="Whether to include 10-K Item 7A (Market Risk).")
    include_latest_10q: bool = Field(False, description="Whether to include the latest 10-Q Item 1A (Recent Risks).")
    include_latest_8k: bool = Field(False, description="Whether to include latest 8-K event summary.")
    compare_previous_10k: bool = Field(False, description="Whether to compare the latest 10-K with the previous consecutive 10-K.")
    analyst_guidance: Optional[str] = Field(None, description="Optional custom guidance from the analyst (max 100 chars).")
