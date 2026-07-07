from pydantic import BaseModel, Field
from typing import List

class RetrievalPlan(BaseModel):
    ticker: str = Field(description="Normalized ticker code.")
    primary_filing: str = Field("latest_10k", description="Form type of primary filing, e.g. latest_10k.")
    sections: List[str] = Field(default_factory=lambda: ["Item 1A"], description="Core filing sections to retrieve (e.g. Item 1A).")
    optional_sections: List[str] = Field(default_factory=list, description="Optional filing sections to retrieve (e.g. Item 7, Item 7A).")
    include_10q: bool = Field(False, description="Flag to retrieve latest 10-Q Item 1A.")
    include_8k: bool = Field(False, description="Flag to retrieve latest 8-K summary.")
    compare_previous_10k: bool = Field(False, description="Flag to compare with previous consecutive 10-K.")
