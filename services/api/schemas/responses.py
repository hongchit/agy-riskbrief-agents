from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class CompanySchema(BaseModel):
    ticker: str
    company_name: str

class FilingReviewedSchema(BaseModel):
    form_type: str
    filing_date: str
    accession_number: str

class PreprocessingSchema(BaseModel):
    applied: bool
    message: Optional[str]

class RiskBriefResponseSchema(BaseModel):
    status: str
    company: CompanySchema
    filings_reviewed: List[FilingReviewedSchema] = []
    preprocessing: PreprocessingSchema
    executive_summary: str
    risk_register: List[Dict[str, Any]] = []
    sections_reviewed: List[str] = []
    caveat: str
    cost_summary: Dict[str, Any] = {}
    artifacts: Dict[str, str] = {}
