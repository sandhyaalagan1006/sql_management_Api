from __future__ import annotations
 
import json
 
from pydantic import BaseModel, ConfigDict, field_validator
from typing import Any

class UploadResultsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    query: str
    rewritten_query: str
    params: dict[str, Any]
    llm_cost: float
    embedding_matches: dict[str, Any]
    keyword_matches: dict[str, Any]
    merged_matches: dict[str, Any]
    reranked_matches: dict[str, Any]
    response: str
    query_time: float
    queried_docs: dict[str, Any]

    @field_validator(
        "embedding_matches",
        "keyword_matches",
        "merged_matches",
        "reranked_matches",
        "queried_docs",
        mode="before",
    )
    @classmethod
    def _normalize_id_collections(cls, v: Any) -> dict[str, Any]:
        if v is None:
            return {"ids": []}

        # Allow JSON string payloads
        if isinstance(v, str):
            s = v.strip()
            if not s:
                return {"ids": []}
            try:
                v = json.loads(s)
            except Exception as e:
                raise ValueError("Invalid JSON string") from e

        # Allow list/tuple/set of ids
        if isinstance(v, (list, tuple, set)):
            ids: list[int] = []
            for x in v:
                if x is None:
                    continue
                try:
                    ids.append(int(x))
                except Exception as e:
                    raise ValueError("IDs must be coercible to int") from e
            return {"ids": ids}

        # Dict payloads
        if isinstance(v, dict):
            # New format already: {"ids": [1,2,3]}
            if "ids" in v:
                raw_ids = v.get("ids") or []
                if not isinstance(raw_ids, (list, tuple, set)):
                    raise ValueError('"ids" must be a list')
                ids: list[int] = []
                for x in raw_ids:
                    if x is None:
                        continue
                    try:
                        ids.append(int(x))
                    except Exception as e:
                        raise ValueError("IDs must be coercible to int") from e
                return {"ids": ids}

            # Old format: {"391": 1, "427": 2} -> keep keys, but ensure they are ints
            cleaned: dict[str, Any] = {}
            for k, val in v.items():
                try:
                    cleaned[str(int(k))] = val
                except Exception:
                    cleaned[str(k)] = val
            return cleaned

        raise ValueError("Must be dict, list, JSON string, or None")

    @field_validator("llm_cost", "query_time", mode="before")
    @classmethod
    def _coerce_non_negative_float(cls, v: Any) -> float:
        try:
            f = float(v)
        except Exception as e:
            raise ValueError("Must be a float") from e
        if f < 0:
            raise ValueError("Must be non-negative")
        return f
    
class UploadResultsResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: int

    @field_validator("id", mode="before")
    @classmethod
    def _coerce_positive_int(cls, v: Any) -> int:
        try:
            i = int(v)
        except Exception as e:
            raise ValueError("id must be an int") from e
        if i <= 0:
            raise ValueError("id must be positive")
        return i

class UploadResultsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    results: list[UploadResultsResult]




