from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any

class ResolveSecurityInput(BaseModel):
    ticker: str = Field(description="The stock or ETF ticker to resolve.")

class ResolveSecurityOutput(BaseModel):
    ticker: str
    cik: str
    company_name: str
    security_type: str = "stock"
    exchange: str = "NASDAQ"  # Or NYSE
    is_supported: bool

class GetLatestFilingMetadataInput(BaseModel):
    ticker: str
    form_type: str = Field("10-K", description="Form type, e.g. 10-K or 10-Q.")
    user_email: str
    organization: Optional[str] = None

class GetLatestFilingMetadataOutput(BaseModel):
    ticker: str
    form_type: str
    filing_date: str
    period_end: str
    accession_number: str
    primary_document_url: str
    source: str = "SEC EDGAR"

class GetFilingSectionInput(BaseModel):
    ticker: str
    form_type: str = "10-K"
    section: str = "Item 1A"
    filing_selector: str = "latest"
    user_email: str
    organization: Optional[str] = None

class GetFilingSectionOutput(BaseModel):
    ticker: str
    form_type: str
    section: str
    filing_date: str
    accession_number: str
    text: str
    char_count: int
    token_estimate: int
    source: str = "SEC EDGAR"

class GetLatest8kSummaryInput(BaseModel):
    ticker: str
    max_events: int = 1
    user_email: str
    organization: Optional[str] = None

class GetLatest8kSummaryOutput(BaseModel):
    ticker: str
    form_type: str = "8-K"
    filing_date: str
    items: List[str]
    summary: str
    accession_number: str
    source: str = "SEC EDGAR"

class GetConsecutiveAnnualReportsInput(BaseModel):
    ticker: str
    section: str = "Item 1A"
    max_month_gap: int = 13
    user_email: str
    organization: Optional[str] = None

class FilingReportDetail(BaseModel):
    form_type: str = "10-K"
    filing_date: str
    text: str

class GetConsecutiveAnnualReportsOutput(BaseModel):
    ticker: str
    section: str
    current: FilingReportDetail
    previous: FilingReportDetail
    comparison_allowed: bool

class EstimateTextTokensInput(BaseModel):
    text: str

class EstimateTextTokensOutput(BaseModel):
    token_estimate: int
    method: str = "model_or_local_estimator"
