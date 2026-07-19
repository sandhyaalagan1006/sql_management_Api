from __future__ import annotations
from pydantic import BaseModel, ConfigDict, Field
from typing import  Optional    

class TextRetrievalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    docs: list[int] = Field(min_length=1)

class TextRetrievalResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int
    full_text_english: str
    outcome_id: Optional[int] = None
    molecule: Optional[str] = None
    indication: Optional[str] = None
    agency: Optional[str] = None
    country: Optional[str] = None
    outcome_date: Optional[str] = None
    hta_outcome: Optional[str] = None

class TextRetrievalResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    results: list[TextRetrievalResult]