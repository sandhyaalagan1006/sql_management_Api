from pydantic import BaseModel, ConfigDict, Field
from typing import Any, Optional


class VectorSearchALLRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    vec: list[float] | str
    embedding_model: str
    chunker: str
    top_k: int = Field(default=20, ge=1, le=200)


class VectorSearchALLResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    chunk_id: int
    outcome_link_id: int
    content: str
    distance: float
    metadata: dict[str, Any] | None = None
    outcome_id: Optional[int] = None
    molecule: Optional[str] = None
    indication: Optional[str] = None
    agency: Optional[str] = None
    country: Optional[str] = None
    outcome_date: Optional[str] = None
    hta_outcome: Optional[str] = None



class VectorSearchALLResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    results: list[VectorSearchALLResult]