from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class SectionEvidence(BaseModel):
    ticker: str
    form_type: str
    section: str
    filing_date: str
    accession_number: str
    text: str
    char_count: int
    token_estimate: int
    source: str = "SEC EDGAR"
    preprocessed: bool = False
    preprocessing_message: Optional[str] = None

class FilingEvidenceBundle(BaseModel):
    ticker: str
    company_name: str
    primary_sections: List[SectionEvidence] = Field(default_factory=list)
    optional_sections: List[SectionEvidence] = Field(default_factory=list)
    latest_10q_section: Optional[SectionEvidence] = None
    latest_8k_summary: Optional[Dict[str, Any]] = None
    comparison_previous_10k: Optional[Dict[str, Any]] = None
