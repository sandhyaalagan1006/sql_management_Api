from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.api.domain.rag_service import (
    async_vector_query,
    delete_provider_embeddings_for_docs,
    doc_check,
    insert_provider_embedding,
    keyword_search,
    text_retrieval,
    upload_results,
    vector_search,
    vector_search_all_docs,
)


class _FakeSqlManager:
    def __init__(self, rows: Any):
        self._rows = rows
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def execute(self, template_name: str, params: dict[str, Any]):
        self.calls.append((template_name, params))
        return self._rows


def test_doc_check_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [{"resourceable_id": 10}, {"resourceable_id": 11}]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = doc_check(
        sql_manager,
        docs=[10, 11, 12],
        embedding_model="text-embedding-3-small",
        chunker="default",
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "doc_check",
            {
                "docs": [10, 11, 12],
                "embedding_model": "text-embedding-3-small",
                "chunker": "default",
            },
        )
    ]


def test_doc_check_with_no_sql_manager_returns_empty_list() -> None:
    out = doc_check(
        None,
        docs=[1, 2],
        embedding_model="m",
        chunker="c",
    )
    assert out == []


def test_doc_check_with_empty_docs_returns_empty_list() -> None:
    sql_manager = _FakeSqlManager(rows=[{"resourceable_id": 1}])

    out = doc_check(
        sql_manager,
        docs=[],
        embedding_model="m",
        chunker="c",
    )

    assert out == []
    assert sql_manager.calls == []


def test_vector_search_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [
        {
            "chunk_id": 1,
            "outcome_link_id": 10,
            "content": "hello",
            "distance": 0.1,
            "metadata": {},
        }
    ]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = vector_search(
        sql_manager,
        vec=[0.1, 0.2, 0.3],
        docs=[101, 102],
        embedding_model="text-embedding-3-small",
        chunker="default",
        top_k=5,
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "vector_search",
            {
                "vec": [0.1, 0.2, 0.3],
                "docs": [101, 102],
                "embedding_model": "text-embedding-3-small",
                "chunker": "default",
                "top_k": 5,
            },
        )
    ]


def test_vector_search_with_no_sql_manager_returns_empty_list() -> None:
    out = vector_search(
        None,
        vec=[0.1],
        docs=[1],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )
    assert out == []


def test_vector_search_all_docs_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [
        {
            "chunk_id": 1,
            "outcome_link_id": 10,
            "content": "hello",
            "distance": 0.1,
            "metadata": {},
        }
    ]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = vector_search_all_docs(
        sql_manager,
        vec=[0.1, 0.2, 0.3],
        embedding_model="text-embedding-3-small",
        chunker="default",
        top_k=5,
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "vector_search_all_docs",
            {
                "vec": [0.1, 0.2, 0.3],
                "embedding_model": "text-embedding-3-small",
                "chunker": "default",
                "top_k": 5,
            },
        )
    ]


def test_vector_search_all_docs_with_no_sql_manager_returns_empty_list() -> None:
    out = vector_search_all_docs(
        None,
        vec=[0.1],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )
    assert out == []


def test_text_retrieval_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [
        {
            "id": 1,
            "full_text_english": "hello",
            "outcome_id": None,
            "molecule": None,
            "indication": None,
            "agency": None,
            "country": None,
            "outcome_date": None,
            "hta_outcome": None,
        }
    ]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = text_retrieval(sql_manager, docs=[1, 2, 3])

    assert out == fake_rows
    assert sql_manager.calls == [("text_retrieval", {"docs": [1, 2, 3]})]


def test_text_retrieval_with_no_sql_manager_returns_empty_list() -> None:
    out = text_retrieval(None, docs=[1])
    assert out == []


def test_text_retrieval_with_empty_docs_returns_empty_list() -> None:
    sql_manager = _FakeSqlManager(rows=[{"id": 1, "full_text_english": "x"}])

    out = text_retrieval(sql_manager, docs=[])

    assert out == []
    assert sql_manager.calls == []


def test_upload_results_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [{"id": 123}]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = upload_results(
        sql_manager,
        query="hello",
        rewritten_query="hello rewritten",
        params={},
        llm_cost=0.5,
        embedding_matches={},
        keyword_matches={},
        merged_matches={},
        reranked_matches={},
        response="answer",
        query_time=1.2,
        queried_docs={},
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "upload_results",
            {
                "query": "hello",
                "rewritten_query": "hello rewritten",
                "params": "{}",
                "llm_cost": 0.5,
                "embedding_matches": "{}",
                "keyword_matches": "{}",
                "merged_matches": "{}",
                "reranked_matches": "{}",
                "response": "answer",
                "query_time": 1.2,
                "queried_docs": "{}",
            },
        )
    ]


def test_upload_results_with_no_sql_manager_returns_empty_list() -> None:
    out = upload_results(
        None,
        query="q",
        rewritten_query="rq",
        params={},
        llm_cost=0.0,
        embedding_matches={},
        keyword_matches={},
        merged_matches={},
        reranked_matches={},
        response="r",
        query_time=0.1,
        queried_docs={},
    )
    assert out == []


def test_keyword_search_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [
        {
            "chunk_id": 1,
            "content": "hello",
            "rank": 0.42,
            "metadata": {},
        }
    ]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = keyword_search(
        sql_manager,
        query="heart failure",
        docs=[101, 102],
        embedding_model="text-embedding-3-small",
        chunker="default",
        top_k=5,
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "keyword_search",
            {
                "query": "heart failure",
                "docs": [101, 102],
                "embedding_model": "text-embedding-3-small",
                "chunker": "default",
                "top_k": 5,
            },
        )
    ]


def test_keyword_search_with_no_sql_manager_returns_empty_list() -> None:
    out = keyword_search(
        None,
        query="q",
        docs=[1],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )
    assert out == []


def test_keyword_search_with_empty_docs_returns_empty_list() -> None:
    sql_manager = _FakeSqlManager(rows=[{"chunk_id": 1}])

    out = keyword_search(
        sql_manager,
        query="q",
        docs=[],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )

    assert out == []
    assert sql_manager.calls == []


def test_keyword_search_with_empty_query_returns_empty_list() -> None:
    sql_manager = _FakeSqlManager(rows=[{"chunk_id": 1}])

    out = keyword_search(
        sql_manager,
        query="",
        docs=[1],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )

    assert out == []
    assert sql_manager.calls == []


def test_async_vector_query_calls_correct_template_and_returns_rows() -> None:
    fake_rows = [
        {
            "chunk_id": 1,
            "content": "hello",
            "distance": 0.1,
            "metadata": {},
        }
    ]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = async_vector_query(
        sql_manager,
        vec=[0.1, 0.2, 0.3],
        docs=[101, 102],
        embedding_model="text-embedding-3-small",
        chunker="default",
        top_k=5,
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "vector_search",
            {
                "vec": [0.1, 0.2, 0.3],
                "docs": [101, 102],
                "embedding_model": "text-embedding-3-small",
                "chunker": "default",
                "top_k": 5,
            },
        )
    ]


def test_async_vector_query_with_no_sql_manager_returns_empty_list() -> None:
    out = async_vector_query(
        None,
        vec=[0.1],
        docs=[1],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )
    assert out == []


def test_async_vector_query_with_empty_docs_returns_empty_list() -> None:
    sql_manager = _FakeSqlManager(rows=[{"chunk_id": 1}])

    out = async_vector_query(
        sql_manager,
        vec=[0.1],
        docs=[],
        embedding_model="m",
        chunker="c",
        top_k=1,
    )

    assert out == []
    assert sql_manager.calls == []


def test_insert_provider_embedding_calls_correct_template_and_returns_id() -> None:
    fake_rows = [{"id": 999}]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = insert_provider_embedding(
        sql_manager,
        outcome_link_id=123,
        provider="openai",
        model="text-embedding-3-small",
        embedding=[0.1, 0.2, 0.3],
        content="hello world",
        metadata={"chunker": "section_chunker"},
    )

    assert out == 999
    assert sql_manager.calls[0][0] == "insert_provider_embedding"
    assert sql_manager.calls[0][1]["outcome_link_id"] == 123
    assert sql_manager.calls[0][1]["provider"] == "openai"
    assert sql_manager.calls[0][1]["model"] == "text-embedding-3-small"
    assert sql_manager.calls[0][1]["content"] == "hello world"
    assert "embedding" in sql_manager.calls[0][1]
    assert "metadata" in sql_manager.calls[0][1]


def test_insert_provider_embedding_with_no_sql_manager_raises() -> None:
    with pytest.raises(RuntimeError, match="sql_manager is None"):
        insert_provider_embedding(
            None,
            outcome_link_id=1,
            provider="openai",
            model="m",
            embedding=[0.1],
            content="x",
            metadata={},
        )


def test_delete_provider_embeddings_for_docs_calls_correct_template_and_returns_count() -> None:
    fake_rows = [{"id": 1}, {"id": 2}, {"id": 3}]
    sql_manager = _FakeSqlManager(rows=fake_rows)

    out = delete_provider_embeddings_for_docs(
        sql_manager,
        outcome_link_ids=[10, 11],
        model="text-embedding-3-small",
        chunker="section_chunker",
    )

    assert out == fake_rows
    assert sql_manager.calls == [
        (
            "delete_provider_embeddings_for_docs",
            {
                "outcome_link_ids": [10, 11],
                "model": "text-embedding-3-small",
                "chunker": "section_chunker",
            },
        )
    ]


def test_delete_provider_embeddings_for_docs_with_no_sql_manager_raises() -> None:
    with pytest.raises(RuntimeError, match="sql_manager is None"):
        delete_provider_embeddings_for_docs(
            None,
            outcome_link_ids=[1],
            model="m",
            chunker="c",
        )