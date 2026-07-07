from pydantic import BaseModel, EmailStr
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
