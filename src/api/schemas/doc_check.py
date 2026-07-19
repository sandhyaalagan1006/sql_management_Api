from __future__ import annotations
from pydantic import BaseModel, ConfigDict

class DocCheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    docs: list[int]
    embedding_model: str
    chunker: str

class DocCheckResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    resourceable_id: int

class DocCheckResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    results: list[DocCheckResult]

# important for pydantic v2 forward-ref safety
DocCheckRequest.model_rebuild()
DocCheckResult.model_rebuild()
DocCheckResponse.model_rebuild()
