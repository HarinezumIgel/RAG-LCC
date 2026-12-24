# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeArgument=false
"""Tests for configurable dedup scope in RAGChatImpl._merge_and_select.

Heavy transitive imports are avoided via source extraction. Only
_merge_and_select is compiled from RetrievalContextBuilder source and bound to a shell
object with lightweight stubs.
"""

import os
import re
import sys
import textwrap
import types
from typing import Any, cast
from unittest.mock import Mock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorTypes import FusionSummary, LocalDocs
from Orchestrator.FlowVisionalizer import FlowVisionalizer

_RAG_IMPL_SRC = os.path.join(
    os.path.dirname(__file__), "..", "src", "Chat", "RetrievalContextBuilder.py"
)


def _extract_method(method_name: str) -> str:
    with open(_RAG_IMPL_SRC, encoding="utf-8") as fh:
        source = fh.read()
    match = re.search(
        rf"(    def {re.escape(method_name)}\(.*?)(?=\n    def |\nclass |\Z)",
        source,
        re.DOTALL,
    )
    assert match, f"Could not find {method_name}() in RetrievalContextBuilder.py"
    return textwrap.dedent(match.group(1))


class _StubChunkSelectionService:
    def __init__(self, session: Any) -> None:
        _ = session

    def select_chunks(self, chunks: list[Any]) -> list[Any]:
        return list(chunks)


class _StubBM25Retriever:
    @staticmethod
    def reciprocal_rank_fusion(*args: Any, **kwargs: Any) -> list[Any]:
        _ = (args, kwargs)
        return []


class _StubDebugHelper:
    @staticmethod
    def check_session(session: Any, level: int) -> bool:
        _ = (session, level)
        return False


def _load_merge_func() -> Any:
    ns: dict[str, Any] = {
        "Any": Any,
        "Session": Any,
        "cast": cast,
        "ChunkSelectionService": _StubChunkSelectionService,
        "BM25Retriever": _StubBM25Retriever,
        "OrchestratorHelper": OrchestratorHelper,
        "FusionSummary": FusionSummary,
        "DebugHelper": _StubDebugHelper,
        "FlowVisionalizer": FlowVisionalizer,
        "CYAN": "",
    }
    exec(compile(_extract_method("_merge_and_select"), _RAG_IMPL_SRC, "exec"), ns)
    return ns["_merge_and_select"]


_merge_func = _load_merge_func()


class _StubCfg:
    def __init__(self, include_web_chunks: bool) -> None:
        self._data = {
            "_CHUNK_DEDUP.enabled": True,
            "_CHUNK_DEDUP.threshold": 0.85,
            "_CHUNK_DEDUP.include_web_chunks": include_web_chunks,
        }

    def get_bool(self, key: str, default: bool = False) -> bool:
        return bool(self._data.get(key, default))

    def get_float(self, key: str, default: float = 0.0) -> float:
        value = self._data.get(key, default)
        return float(value) if value is not None else default


class _StubSession:
    def __init__(self) -> None:
        self.vector_weight: float | None = None
        self.hyde_weight: float | None = None
        self.bm25_weight: float | None = None
        self.graph_weight: float | None = None
        self.regex_weight: float | None = None
        self.retriever_k: int = 10
        self.rerank: int = 0
        self.debug_level: int = 0
        self.debug_mode: str = "ge"
        self.original_language_retrieval_leg_enabled = False
        self.original_language_retrieval_leg_language: str | None = None
        self.original_language_retrieval_leg_vector_added = 0
        self.original_language_retrieval_leg_bm25_added = 0
        self.original_language_retrieval_leg_graph_added = 0
        self.original_language_retrieval_leg_regex_added = 0


class _StubPretty:
    def write(self, *a: Any, **k: Any) -> None:
        _ = (a, k)


class _Shell:
    _merge_and_select = _merge_func

    def __init__(self, include_web_chunks: bool) -> None:
        self.cfg = _StubCfg(include_web_chunks)
        self.pretty = _StubPretty()
        self.bm25_retriever = types.SimpleNamespace(rrf_k=60)

    def _remove_similar_chunks(self, docs: list[Any], threshold: float) -> list[Any]:
        _ = threshold
        seen_texts: set[str] = set()
        out: list[Any] = []
        for doc in docs:
            text = str(getattr(doc, "page_content", "") or "")
            if text in seen_texts:
                continue
            seen_texts.add(text)
            out.append(doc)
        return out

    def _rerank(self, mySession: Any, docs: list[Any]) -> list[Any]:
        _ = mySession
        return list(docs)

    def _print_merged_debug(self, docs: list[Any]) -> None:
        _ = docs

    def _merge_local_docs_by_language(self, *args: Any, **kwargs: Any) -> None:
        _ = (args, kwargs)
        return None

    def build_context(self, session: Any, docs: list[Any]) -> tuple[str, int]:
        _ = session
        return "context", len(docs)


def _mk_doc(text: str, *, source: str) -> Any:
    doc = types.SimpleNamespace()
    doc.page_content = text
    if source == "web":
        doc.metadata = {"Source": "Web", "retriever_sources": "Web"}
    else:
        doc.metadata = {"Source": "Local", "retriever_sources": "Vector"}
    return doc


class TestMergeDedupConfig:
    @pytest.mark.parametrize("hyde_mode", ["off", "empty", "hits"])
    def test_pre_rerank_counts_distinguish_hyde_retrieval_from_original_leg(
        self, hyde_mode
    ):
        from Orchestrator.Orchestrator import Orchestrator

        shell = _Shell(include_web_chunks=True)
        shell.pretty.write = Mock()
        orchestrator = object.__new__(Orchestrator)
        orchestrator._rag_chat_impl = shell
        session = _StubSession()
        session.rerank = 1
        session.original_language_retrieval_leg_enabled = True
        session.original_language_retrieval_leg_language = "en"
        session.original_language_retrieval_leg_vector_added = 1
        session.original_language_retrieval_leg_bm25_added = 2
        session.original_language_retrieval_leg_graph_added = 3
        session.original_language_retrieval_leg_regex_added = 4
        hyde_docs = None if hyde_mode == "off" else []
        vector_docs = [_mk_doc("vector result", source="local")]
        if hyde_mode == "hits":
            vector_docs = []
            hyde_docs = [_mk_doc("same text", source="local") for _ in range(3)]
            for doc, chunk_id in zip(hyde_docs, ("a", "b", "a")):
                doc.metadata["chunk_id"] = chunk_id

        _, selected_count = orchestrator._merge_and_build_context(
            session,
            LocalDocs(
                vector_docs,
                [],
                [],
                [],
                hyde_docs=hyde_docs or [],
                hyde_enabled=hyde_mode != "off",
            ),
            [],
        )
        message = next(
            call.args[2]
            for call in shell.pretty.write.call_args_list
            if call.args[1] == "Rerank"
        )
        assert selected_count == 1
        assert "local=1 web=0 total=1 original_leg=on lang=en" in message
        if hyde_mode == "off":
            assert "added[V/B/G/R]=1/2/3/4" in message
            assert "HyDE" not in message
        else:
            expected_hyde = 2 if hyde_mode == "hits" else 0
            assert f"counts[V/H/B/G/R]=1/{expected_hyde}/2/3/4" in message
            assert "H=unique HyDE retrieved; V/B/G/R=original-leg additions" in message

    def test_hyde_candidates_fuse_with_configured_weight_and_reach_reranker(
        self, monkeypatch
    ):
        from Retrievers.BM25Retriever import BM25Retriever

        monkeypatch.setattr(
            _StubBM25Retriever,
            "reciprocal_rank_fusion",
            BM25Retriever.reciprocal_rank_fusion,
        )
        shell = _Shell(include_web_chunks=True)
        seen = []
        shell._rerank = lambda session, docs: seen.extend(docs) or docs
        session = _StubSession()
        session.hyde_weight = 2.0
        session.rerank = 1
        vector = _mk_doc("vector result", source="local")
        hyde = _mk_doc("hyde corpus result", source="local")

        chosen = shell._merge_and_select(
            session, [vector], [], [], [], [], hyde_docs=[hyde]
        )

        assert chosen == [hyde, vector]
        assert session.fusion_summary.candidates == 2
        assert session.fusion_summary.after_cap == 2
        assert session.fusion_summary.best_rrf == 2.0 / 61
        assert seen == chosen
        assert hyde.metadata["rrf_score"] == 2.0 / 61
        assert hyde.metadata["retriever_sources"] == "HyDE"

    def test_fusion_counts_before_cap_and_web_append(self, monkeypatch):
        from Retrievers.BM25Retriever import BM25Retriever

        monkeypatch.setattr(
            _StubBM25Retriever,
            "reciprocal_rank_fusion",
            BM25Retriever.reciprocal_rank_fusion,
        )
        shell = _Shell(include_web_chunks=True)
        session = _StubSession()
        session.retriever_k = 1
        vector = _mk_doc("shared", source="local")
        bm25 = _mk_doc("other", source="local")
        web = _mk_doc("web result", source="web")

        chosen = shell._merge_and_select(session, [vector], [bm25], [], [], [web])

        assert len(chosen) == 2
        assert session.fusion_summary.mode == "RRF"
        assert session.fusion_summary.candidates == 2
        assert session.fusion_summary.after_cap == 1
        assert session.fusion_summary.best_rrf == 1.0 / 61
        assert session.reranker_requested is False

    def test_include_web_chunks_true_dedups_local_and_web(self):
        shell = _Shell(include_web_chunks=True)
        session = _StubSession()
        local = _mk_doc("same content", source="local")
        web = _mk_doc("same content", source="web")

        result = shell._merge_and_select(
            session,
            [local],
            [],
            [],
            [],
            [web],
        )

        assert len(result) == 1
        assert result[0].metadata.get("Source") == "Local"
        assert session.fusion_summary.mode == "single source"
        assert session.fusion_summary.best_rrf is None
        assert session.reranker_requested is False

    def test_include_web_chunks_false_only_dedups_local(self):
        shell = _Shell(include_web_chunks=False)
        session = _StubSession()
        local = _mk_doc("same content", source="local")
        web = _mk_doc("same content", source="web")

        result = shell._merge_and_select(
            session,
            [local],
            [],
            [],
            [],
            [web],
        )

        assert len(result) == 2
        assert any(d.metadata.get("Source") == "Web" for d in result)
