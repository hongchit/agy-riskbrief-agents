from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List

class RiskBriefRequestSchema(BaseModel):
    email: EmailStr
    organization: Optional[str] = None
    ticker: str
    request_type: str = "create_risk_register"
    categories: List[str] = ["All"]
    include_item_7: bool = False
    include_item_7a: bool = False
    include_latest_10q: bool = False
    include_latest_8k: bool = False
    compare_previous_10k: bool = False
    analyst_guidance: Optional[str] = Field(None, max_length=100, description="Optional custom guidance from the analyst (max 100 chars).")
