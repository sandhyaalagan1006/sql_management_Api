from __future__ import annotations

from typing import Any, Iterable


import json
from datetime import date, datetime
from typing import Any, Iterable



def _rows_to_dicts(rows: Any) -> list[dict[str, Any]]:
    """Convert sql_manager output into list[dict] for JSON."""

    if rows is None:
        return []

    # DataFrame → list[dict]
    if hasattr(rows, "to_dict"):
        rows = rows.to_dict(orient="records")

    if not isinstance(rows, Iterable):
        return []

    cleaned = []

    for r in rows:
        if not isinstance(r, dict):
            continue

        r = dict(r)

        # metadata JSON string → dict
        if isinstance(r.get("metadata"), str):
            try:
                r["metadata"] = json.loads(r["metadata"])
            except Exception:
                r["metadata"] = None

        # normalize values
        for k, v in r.items():
            if isinstance(v, (date, datetime)):
                r[k] = v.isoformat()
            elif hasattr(v, "item"):
                try:
                    r[k] = v.item()
                except Exception:
                    pass

        cleaned.append(r)

    return cleaned

def doc_check(
    sql_manager: Any,
    *,
    docs: list[int],
    embedding_model: str,
    chunker: str,
) -> list[dict[str, Any]]:

    if sql_manager is None or not docs:
        return []

    rows = sql_manager.execute(
        "doc_check",
        {
            "docs": docs,
            "embedding_model": embedding_model,
            "chunker": chunker,
        },
    )

    return _rows_to_dicts(rows)

def vector_search(
    sql_manager: Any,
    *,
    vec: list[float] | str,
    docs: list[int],
    embedding_model: str,
    chunker: str,
    top_k: int,
) -> list[dict]:
    if sql_manager is None:
        return []
    if not docs:
        return []

    return sql_manager.execute(
        "vector_search",
        {
            "vec": vec,
            "docs": docs,
            "embedding_model": embedding_model,
            "chunker": chunker,
            "top_k": top_k,
        },
    )
def vector_search_all_docs(
    sql_manager: Any,
    *,
    vec: list[float] | str,
    embedding_model: str,
    chunker: str,
    top_k: int,
) -> list[dict[str, Any]]:
    if sql_manager is None:
        return []

    rows = sql_manager.execute(
        "vector_search_all_docs",
        {
            "vec": vec,
            "embedding_model": embedding_model,
            "chunker": chunker,
            "top_k": top_k,
        },
    )
    return _rows_to_dicts(rows)


def text_retrieval(sql_manager: Any, *, docs: list[int]) -> list[dict[str, Any]]:
    if sql_manager is None:
        return []

    # prevents SQL like: WHERE id IN ()
    if not docs:
        return []

    rows = sql_manager.execute("text_retrieval", {"docs": docs})
    return _rows_to_dicts(rows)

import json
from typing import Any

import json
from typing import Any

def _dict_to_pg_int_array_literal(d: Any) -> str:
    # Accept: {"ids":[1,2]} OR {"391": 1, "427": 2} OR [1,2] OR None
    if d is None:
        return "{}"

    # New format: {"ids": [1,2,3]}
    if isinstance(d, dict) and "ids" in d:
        ids = d.get("ids") or []
        return "{" + ",".join(str(int(x)) for x in ids) + "}"

    # Old format: {"391": 1, "427": 2} -> use keys
    if isinstance(d, dict):
        keys = [int(k) for k in d.keys()]
        return "{" + ",".join(map(str, keys)) + "}"

    # If list[int]
    if isinstance(d, list):
        return "{" + ",".join(str(int(x)) for x in d) + "}"

    raise TypeError(f"Unsupported type for int array conversion: {type(d)}")


def upload_results(
    sql_manager: Any,
    *,
    query: str,
    rewritten_query: str,
    params: dict,
    llm_cost: float,
    embedding_matches: Any,
    keyword_matches: Any,
    merged_matches: Any,
    reranked_matches: Any,
    response: str,
    query_time: float,
    queried_docs: Any,
) -> list[dict]:
    if sql_manager is None:
        return []

    return sql_manager.execute(
        "upload_results",
        {
            "query": query,
            "rewritten_query": rewritten_query,

            # DB column is jsonb but template expects string → send JSON string
            "params": json.dumps(params, ensure_ascii=False),

            "llm_cost": llm_cost,

            # DB columns are int[] but template expects string → send "{1,2,3}"
            "embedding_matches": _dict_to_pg_int_array_literal(embedding_matches),
            "keyword_matches": _dict_to_pg_int_array_literal(keyword_matches),
            "merged_matches": _dict_to_pg_int_array_literal(merged_matches),
            "reranked_matches": _dict_to_pg_int_array_literal(reranked_matches),

            "response": response,
            "query_time": query_time,

            "queried_docs": _dict_to_pg_int_array_literal(queried_docs),
        },
    )

def keyword_search(
    sql_manager: Any,
    *,
    query: str,
    docs: list[int],
    embedding_model: str,
    chunker: str,
    top_k: int,
) -> list[dict]:
    if sql_manager is None:
        return []
    if not docs:
        return []
    if not query:
        return []

    query = query.strip()
    docs = [int(d) for d in docs]

    return sql_manager.execute(
        "keyword_search",
        {
            "query": query,
            "docs": docs,
            "embedding_model": embedding_model,
            "chunker": chunker,
            "top_k": top_k,
        },
    )

def async_vector_query(
    sql_manager: Any,
    *,
    vec: list[float] | str,
    docs: list[int],
    embedding_model: str,
    chunker: str,
    top_k: int,
) -> list[dict]:
    if sql_manager is None:
        return []
    if not docs:
        return []
    if not vec:
        return []

    return sql_manager.execute(
        "vector_search",
        {
            "vec": vec,
            "docs": docs,
            "embedding_model": embedding_model,
            "chunker": chunker,
            "top_k": top_k,
        },
    )

def _vector_to_str(vec: list[float] | str) -> str:
    if isinstance(vec, str):
        return vec
    return "[" + ",".join(str(float(x)) for x in vec) + "]"


def insert_provider_embedding(
    sql_manager: Any,
    *,
    outcome_link_id: int,
    provider: str,
    model: str,
    embedding: list[float] | str,
    content: str,
    metadata: dict[str, Any],
) -> int:
    if sql_manager is None:
        raise RuntimeError("sql_manager is None")

    rows = sql_manager.execute(
        "insert_provider_embedding",
        {
            "outcome_link_id": outcome_link_id,
            "provider": provider,
            "model": model,  # ✅ only once
            "embedding": _vector_to_str(embedding),
            "content": content,
            "metadata": json.dumps(metadata, ensure_ascii=False, default=str),
        },
    )

    # sql_manager might return list[dict] OR dataframe-like object
    if hasattr(rows, "to_dict"):
        rows = rows.to_dict(orient="records")

    if isinstance(rows, list) and rows and isinstance(rows[0], dict) and "id" in rows[0]:
        return int(rows[0]["id"])

    raise RuntimeError(f"Insert returned unexpected rows: {rows!r}")

def delete_provider_embeddings_for_docs(
    sql_manager: Any,
    *,
    outcome_link_ids: list[int],
    model: str,
    chunker: str,
) -> None:

    if sql_manager is None:
        raise RuntimeError("sql_manager is None")

    try:
        return sql_manager.execute(
            "delete_provider_embeddings_for_docs",
            {
                "outcome_link_ids": outcome_link_ids,
                "model": model,
                "chunker": chunker,
            },
        )
    except Exception as e:
        # ignore result conversion errors for DELETE queries
        if "Failed to convert results" in str(e):
            return
        raise

def text_retrieval_sub_links(
    sql_manager: Any,
    *,
    outcome_link_ids: list[int],
) -> list[dict[str, Any]]:

    if sql_manager is None or not outcome_link_ids:
        return []

    rows = sql_manager.execute(
        "text_retrieval_sub_links",
        {
            "outcome_link_ids": outcome_link_ids,
        },
    )

    return _rows_to_dicts(rows)