from pydantic import BaseModel, Field
from typing import List, Optional

class RiskRegisterRow(BaseModel):
    risk_theme: str = Field(description="Brief theme name (e.g. Export controls).")
    category: str = Field(description="Risk taxonomy category (e.g. Regulatory / legal risk).")
    summary: str = Field(description="Concise description of the risk.")
    materiality: int = Field(description="Score from 1 to 5.")
    specificity: int = Field(description="Score from 1 to 5.")
    evidence_strength: int = Field(description="Score from 1 to 5.")
    time_horizon: int = Field(description="Score from 1 to 5.")
    total_score: int = Field(description="Sum of factors (4 to 20).")
    rating: str = Field(description="Rating label: Background, Monitor, Research Priority, High-Priority Risk.")
    evidence: str = Field(description="Filing section or source reference (e.g. Item 1A).")
    follow_up: str = Field(description="Actionable monitoring recommendation for analysts.")
    comparison_status: Optional[str] = Field(None, description="For compared filings: New, Expanded, Intensified, Unchanged, Reduced, Removed.")

class RiskRegister(BaseModel):
    executive_summary: str = Field(description="Short 3-5 sentence executive summary of overall risk profile.")
    risk_register: List[RiskRegisterRow] = Field(default_factory=list, description="List of extracted and scored risks.")
    sections_reviewed: List[str] = Field(default_factory=list, description="Filing sections reviewed (e.g. ['10-K Item 1A', '10-Q Item 1A']).")
    preprocessing_applied: bool = Field(False, description="Whether local NLP preprocessing/compression was applied.")
    preprocessing_message: Optional[str] = Field(None, description="Optional details about preprocessing.")
    caveat: str = Field(description="Required professional safety caveat.")
