from pydantic import BaseModel, ConfigDict, Field
from typing import Any, Optional

class KeywordSearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str = Field(..., min_length=1)
    docs: list[int] = Field(..., min_length=1)
    embedding_model: str
    chunker: str
    top_k: int = Field(default=20, ge=1, le=200)


class KeywordSearchResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk_id: int
    content: str
    rank: float
    outcome_link_id: int 
    metadata: dict[str, Any] | None = None
    outcome_id: Optional[int] = None
    molecule: Optional[str] = None
    indication: Optional[str] = None
    agency: Optional[str] = None
    country: Optional[str] = None
    outcome_date: Optional[str] = None
    hta_outcome: Optional[str] = None


class KeywordSearchResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    results: list[KeywordSearchResult]