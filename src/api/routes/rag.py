from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Body, Request
from typing import Any, List
import pandas as pd
from pathlib import Path
import json

from sqlalchemy import Insert

from src.api.schemas.doc_check import DocCheckRequest, DocCheckResponse, DocCheckResult
from src.api.schemas.vector_search import VectorSearchRequest, VectorSearchResult, VectorSearchResponse
from src.api.schemas.textretrieval import TextRetrievalRequest, TextRetrievalResult, TextRetrievalResponse
from src.api.schemas.upload_result import UploadResultsRequest, UploadResultsResult, UploadResultsResponse
from src.api.schemas.keword_search import KeywordSearchRequest, KeywordSearchResult, KeywordSearchResponse
from src.api.schemas.async_vector_query import AsyncVectorQueryRequest, AsyncVectorQueryResult, AsyncVectorQueryResponse
from src.api.schemas.vector_search_all_docs import VectorSearchALLRequest, VectorSearchALLResult, VectorSearchALLResponse
from src.api.schemas.provider_embeddings import InsertProviderEmbeddingResponse, InsertProviderEmbeddingRequest
from src.api.schemas.provider_embeddings import DeleteProviderEmbeddingsRequest, DeleteProviderEmbeddingsResponse
from src.api.schemas.text_retrieval_sub_link import TextRetrievalSubLinksRequest, TextRetrievalSubLinksResponse
from datetime import date


from ..deps import get_sql_manager, require_api_key
from ..domain.rag_service import doc_check, text_retrieval, vector_search_all_docs, vector_search, upload_results, async_vector_query, keyword_search, insert_provider_embedding, delete_provider_embeddings_for_docs

router = APIRouter(prefix="/rag", tags=["rag"], dependencies=[Depends(require_api_key)])



from datetime import date, datetime
from decimal import Decimal
def _to_jsonable(x: Any) -> Any:
    if x is None or isinstance(x, (str, int, float, bool)):
        return x

    if isinstance(x, (date, datetime)):
        return x.isoformat()

    if isinstance(x, Decimal):
        return float(x)

    # numpy
    try:
        import numpy as np
        if isinstance(x, np.generic):
            return x.item()
        if isinstance(x, np.ndarray):
            return x.tolist()
    except Exception:
        pass

    # pandas
    try:
        import pandas as pd
        if isinstance(x, pd.DataFrame):
            return _to_jsonable(x.to_dict(orient="records"))
        if isinstance(x, pd.Series):
            return _to_jsonable(x.tolist())
    except Exception:
        pass

    if isinstance(x, dict):
        return {str(k): _to_jsonable(v) for k, v in x.items()}

    if isinstance(x, (list, tuple, set)):
        return [_to_jsonable(v) for v in x]

    if hasattr(x, "__dict__"):
        return _to_jsonable(vars(x))

    return str(x)

def _normalize_row(r: dict[str, Any]) -> dict[str, Any]:
    # 1) metadata: sql template returns metadata::text (string)
    # Convert it back to dict for API response.
    m = r.get("metadata")
    if isinstance(m, str):
        try:
            r["metadata"] = json.loads(m)
        except Exception:
            # if not valid JSON for some reason, keep as None instead of crashing
            r["metadata"] = None

    # 2) outcome_date: psycopg returns python date -> convert to ISO string
    d = r.get("outcome_date")
    if isinstance(d, date):
        r["outcome_date"] = d.isoformat()

    return r

def _normalize_upload_result(r: Any) -> dict[str, Any] | None:

    # dict: {"id": 123}
    if isinstance(r, dict):
        return {"id": int(r["id"])}

    # tuple/list: (123,)
    if isinstance(r, (tuple, list)) and len(r) == 1:
        return {"id": int(r[0])}

    # plain int or numeric string
    s = str(r).strip()
    if s.isdigit():
        return {"id": int(s)}

    # skip invalid values like "id"
    return None

@router.post("/doc-check", response_model=DocCheckResponse)
async def rag_doc_check(
    payload: DocCheckRequest = Body(...),
    sql_manager: Any = Depends(get_sql_manager),
) -> DocCheckResponse:
    rows = doc_check(
        sql_manager,
        docs=payload.docs,
        embedding_model=payload.embedding_model,
        chunker=payload.chunker,
    )
    return DocCheckResponse(results=[DocCheckResult(**dict(r)) for r in rows])

from fastapi import Body, Depends, HTTPException
from typing import Any

@router.post("/vector-search", response_model=VectorSearchResponse)
async def rag_vector_search(
    payload: VectorSearchRequest = Body(...),
    sql_manager: Any = Depends(get_sql_manager),
) -> VectorSearchResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = vector_search(
        sql_manager,
        vec=payload.vec,
        docs=payload.docs,
        embedding_model=payload.embedding_model,   #FIXED (= not -)
        chunker=payload.chunker,
        top_k=payload.top_k,
    )

    #Convert DataFrame -> list[dict] (prevents empty results)
    if hasattr(rows, "to_dict"):
        rows = rows.to_dict(orient="records")
    elif rows is None:
        rows = []
    elif not isinstance(rows, list):
        rows = list(rows)

    cleaned = [_normalize_row(r) for r in rows if isinstance(r, dict)]
    return VectorSearchResponse(
        results=[VectorSearchResult(**r) for r in cleaned]
    )
@router.post("/vector-search-all-docs", response_model=VectorSearchALLResponse)
async def rag_vector_search_all_docs(
    payload: VectorSearchALLRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> VectorSearchALLResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = vector_search_all_docs(
        sql_manager,
        vec=payload.vec,
        embedding_model=payload.embedding_model,
        chunker=payload.chunker,
        top_k=payload.top_k,
    )

    cleaned = [_normalize_row(r) for r in rows if isinstance(r, dict)]
    return VectorSearchALLResponse(results=[VectorSearchALLResult(**r) for r in cleaned])


@router.post("/text-retrieval", response_model=TextRetrievalResponse)
async def rag_text_retrieval(
    payload: TextRetrievalRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> TextRetrievalResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = text_retrieval(sql_manager, docs=payload.docs)

    cleaned = [_normalize_row(r) for r in rows if isinstance(r, dict)]
    return TextRetrievalResponse(results=[TextRetrievalResult(**r) for r in cleaned])

from typing import Any
from fastapi import Depends, HTTPException
import pandas as pd  # make sure pandas is imported if you use pd.DataFrame

@router.post("/upload-results", response_model=UploadResultsResponse)
async def rag_upload_results(
    payload: UploadResultsRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> UploadResultsResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = upload_results(
        sql_manager,
        query=payload.query,
        rewritten_query=payload.rewritten_query,
        params=payload.params,
        llm_cost=payload.llm_cost,
        embedding_matches=payload.embedding_matches,
        keyword_matches=payload.keyword_matches,
        merged_matches=payload.merged_matches,
        reranked_matches=payload.reranked_matches,
        response=payload.response,
        query_time=payload.query_time,
        queried_docs=payload.queried_docs,
    )
    # ---- Normalize rows into: list[dict] ----
    if rows is None:
        rows = []
    elif isinstance(rows, pd.DataFrame):
        rows = rows.to_dict(orient="records")
    elif isinstance(rows, dict):
        # sometimes executors return {"rows":[...]} or a single row dict
        rows = rows.get("rows") if isinstance(rows.get("rows"), list) else [rows]
    elif not isinstance(rows, list):
        # generic iterable -> list
        rows = list(rows)

    print("DEBUG rows type:", type(rows))
    print("DEBUG rows first 5:", rows[:5] if isinstance(rows, list) else rows)

    # ---- Normalize each row dict ----
    cleaned: list[dict[str, Any]] = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        x = _normalize_upload_result(r)
        if x is not None:
            cleaned.append(x)

    return UploadResultsResponse(
        results=[UploadResultsResult(**r) for r in cleaned]
    )

@router.post("/keyword-search", response_model=KeywordSearchResponse)
async def rag_keyword_search(
    payload: KeywordSearchRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> KeywordSearchResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = keyword_search(
        sql_manager,
        query=payload.query,
        docs=payload.docs,
        embedding_model=payload.embedding_model,
        chunker=payload.chunker,
        top_k=payload.top_k,
    )

    # normalize rows to list[dict]
    if rows is None:
        records: list[dict] = []
    elif hasattr(rows, "to_dict"):  # DataFrame
        records = rows.to_dict(orient="records")
    else:
        records = [r for r in rows] if isinstance(rows, list) else list(rows)

    cleaned = []
    for r in records:
        if isinstance(r, dict):
            r = _normalize_row(r)
            r.setdefault("outcome_link_id", None)  # ensure required field exists
            cleaned.append(r)

    return KeywordSearchResponse(results=[KeywordSearchResult(**r) for r in cleaned])
    

@router.post("/async-vector-query", response_model=VectorSearchResponse)
async def rag_async_vector_query(
    payload: VectorSearchRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> VectorSearchResponse:
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = async_vector_query(
        sql_manager,
        vec=payload.vec,
        docs=payload.docs,
        embedding_model=payload.embedding_model,
        chunker=payload.chunker,
        top_k=payload.top_k,
    )

    # SAME conversion as vector-search
    if hasattr(rows, "to_dict"):
        rows = rows.to_dict(orient="records")
    elif rows is None:
        rows = []
    elif not isinstance(rows, list):
        rows = list(rows)

    cleaned = [_normalize_row(r) for r in rows if isinstance(r, dict)]
    return VectorSearchResponse(results=[VectorSearchResult(**r) for r in cleaned])

@router.post("/insert-provider-embedding", response_model=InsertProviderEmbeddingResponse)
async def rag_insert_provider_embedding(
    payload: InsertProviderEmbeddingRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> InsertProviderEmbeddingResponse:
    if sql_manager is None:
        raise HTTPException(status_code=500, detail="SQL manager not initialised")

    try:
        id = insert_provider_embedding(
            sql_manager,
            outcome_link_id=payload.outcome_link_id,
            provider=payload.provider,
            model=payload.model,
            embedding=payload.embedding,
            content=payload.content,
            metadata=payload.metadata,
        )
        # optional debug
        # print("Inserted chunk id:", id)
    except Exception as e:
        print(id)
        raise HTTPException(status_code=500, detail=str(e)) from e

    return InsertProviderEmbeddingResponse(id=id)
    


@router.delete("/delete-provider-embeddings", response_model=DeleteProviderEmbeddingsResponse)
async def rag_delete_provider_embeddings(
    payload: DeleteProviderEmbeddingsRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> DeleteProviderEmbeddingsResponse:

    if sql_manager is None:
        raise HTTPException(status_code=500, detail="SQL manager not initialised")

    try:
        deleted_count = delete_provider_embeddings_for_docs(
            sql_manager,
            outcome_link_ids=payload.outcome_link_ids,
            model=payload.model,
            chunker=payload.chunker,
        )

        # convert DataFrame -> int
        if hasattr(deleted_count, "iloc"):
            deleted_count = int(deleted_count.iloc[0]["deleted_count"])

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

    return DeleteProviderEmbeddingsResponse(deleted_count=deleted_count)

@router.post(
    "/text-retrieval-sub-links",
    response_model=List[TextRetrievalSubLinksResponse],
)
def text_retrieval_sub_links(
    payload: TextRetrievalSubLinksRequest,
    sql_manager: Any = Depends(get_sql_manager),
) -> List[TextRetrievalSubLinksResponse]:
    print("rag.py: payload =", payload)
    if sql_manager is None:
        raise HTTPException(
            status_code=500,
            detail="SQL manager not initialised (check TEMPLATES_DIR / DB config)",
        )

    rows = sql_manager.execute(
        "text_retrieval_sub_links",
        {"docs": payload.outcome_link_ids},
    )
    print("rag.py: rows =", rows)
    if hasattr(rows, "to_dict"):
        rows = rows.to_dict(orient="records")
    elif rows is None:
        rows = []
    elif not isinstance(rows, list):
        rows = list(rows)

    return [TextRetrievalSubLinksResponse(**row) for row in rows]