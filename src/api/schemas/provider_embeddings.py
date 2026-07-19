from pydantic import BaseModel, ConfigDict, Field
from typing import Any


class InsertProviderEmbeddingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    outcome_link_id: int
    provider: str
    model: str
    embedding: list[float]
    content: str
    metadata: dict[str, Any]

class  InsertProviderEmbeddingResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int | None = None

class DeleteProviderEmbeddingsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    outcome_link_ids: list[int]
    model: str
    chunker: str

class DeleteProviderEmbeddingsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    deleted_count: int | None = None


