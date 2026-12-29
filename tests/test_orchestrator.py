# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeArgument=false
# pyright: reportAttributeAccessIssue=false, reportUnusedImport=false
"""Tests for Orchestrator.Orchestrator.

These tests verify orchestration sequencing, early-exit branches, and debug
trace emission at level 28.
"""

import os
import sys
from dataclasses import replace
from types import SimpleNamespace
from typing import Any
from unittest.mock import MagicMock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Orchestrator.Orchestrator import Orchestrator
from Orchestrator.OrchestratorTypes import (
    GuardrailInputs,
    IndexedStageIteration,
    RetrievalPlan,
    VectorStageResult,
)
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Chat.RAGChatImpl import RAGChatImpl
from Chat.Query.QueryNormalizer import QueryNormalizer
from Commons.Exceptions import ConfigurationError, QueryTranslationError
from Configuration import Config_Orchestrator
from Config.Config import Config
from Globals.Session import Session
from Gui.Colors import BROWN, BRIGHT_GREEN, CYAN, PASTEL_GREEN_WHITE, YELLOW


class StubPretty:
    terminal_line_size = 200

    def __init__(self) -> None:
        self.calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
        self.always_on = False

    def write(self, *a: Any, **k: Any) -> None:
        self.calls.append((a, k))

    write_plain = write


class StubPerfLogger:
    def __init__(self) -> None:
        self.calls: list[tuple[tuple[Any, ...], dict[str, Any]]] = []

    def log(self, *a: Any, **k: Any) -> None:
        self.calls.append((a, k))


def test_flow_visualizer_reports_store_failure_without_completed(monkeypatch):
    host = HostStub(set_vector_ok=False)
    session = StubSession()
    session.flow_visualizer = True
    session.mark_text = True
    orchestrator = Orchestrator(host)
    post_gate = MagicMock()
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", post_gate)

    assert orchestrator.run(session) == ("", 0)
    messages = [
        args[2] for args, _ in host.pretty.calls if len(args) >= 3 and args[1] == "Flow"
    ]
    store = [line for line in messages if "[F14]" in line]
    assert any("started" in line for line in store)
    assert any("failed: vector store setup" in line for line in store)
    assert not any("completed" in line for line in store)
    assert not any(
        "not reached: vector store setup failed" in line for line in messages
    )
    assert session._flow_visualizer is None
    post_gate.assert_not_called()


@pytest.mark.parametrize(
    ("flow", "expected", "level", "mode"),
    [
        *(
            (name, name, 2800, "le")
            for name in Config_Orchestrator._ORCHESTRATION_FLOWS
        ),
        ("THOROUGH_QUERY_REWRITE", "ENGLISH_ALL_MULTILEG", 2800, "le"),
        ("NATIVE_ALL", "NATIVE_ALL", 0, "is"),
        ("NATIVE_ALL", "NATIVE_ALL", 2799, "le"),
        ("NATIVE_ALL", "NATIVE_ALL", 3000, "ge"),
    ],
)
def test_run_displays_selected_flow_baseline_before_aborting(
    monkeypatch: pytest.MonkeyPatch,
    flow: str,
    expected: str,
    level: int,
    mode: str,
) -> None:
    host = HostStub()
    cfg_values = {
        "_ORCHESTRATION_FLOWS": Config_Orchestrator._ORCHESTRATION_FLOWS,
        "_ORCHESTRATION_FLOW_ALIASES": Config_Orchestrator._ORCHESTRATION_FLOW_ALIASES,
        "_ALLOWED_ORCHESTRATION_FLOWS": [],
        "_DEFAULT_ORCHESTRATION_FLOW": "NATIVE_ALL",
    }
    host.cfg = SimpleNamespace(
        get_dict=cfg_values.get,
        get_list=cfg_values.get,
        get_str=cfg_values.get,
    )
    session = StubSession()
    session.orchestrator_flow = flow
    session.debug_level = level
    session.debug_mode = mode
    session.retrieval_language_override = "ENGLISH"
    orchestrator = Orchestrator(host)
    monkeypatch.setattr(
        orchestrator,
        "_run_pre_gate_pipeline",
        MagicMock(return_value=SimpleNamespace(should_abort=True)),
    )

    assert orchestrator.run(session) == ("", 0)
    baseline_calls = [
        call
        for call in host.pretty.calls
        if len(call[0]) >= 3 and call[0][1] == "Orchestration Flow"
    ]
    assert len(baseline_calls) == 1
    severity, _, message = baseline_calls[0][0][:3]
    assert severity == "I"
    assert (
        message.splitlines()[0]
        == "----------------------------------------------------"
    )
    assert f"{expected} baseline:" in message
    assert Config_Orchestrator._ORCHESTRATION_FLOWS[expected]["explanation"] in message
    assert "Session overrides and runtime gates" in message
    assert (
        message.splitlines()[-1]
        == "----------------------------------------------------"
    )
    assert baseline_calls[0][1]["color"] == PASTEL_GREEN_WHITE


def test_real_pretty_writer_prints_flow_with_debug_off_and_respects_suppression(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from Config.Config import Config
    from Gui.PrettyWriter import PrettyWriter
    from Helpers.DebugHelper import DebugHelper

    host = HostStub()
    host.cfg = Config()
    host.pretty = PrettyWriter(cfg=host.cfg)
    session = StubSession()
    session.orchestrator_flow = "NATIVE_ALL"
    session.debug_level = 0
    session.debug_mode = "is"
    orchestrator = Orchestrator(host)
    monkeypatch.setattr(DebugHelper, "level", staticmethod(MagicMock(return_value=0)))
    monkeypatch.setattr(
        orchestrator,
        "_run_pre_gate_pipeline",
        MagicMock(return_value=SimpleNamespace(should_abort=True)),
    )
    capsys.readouterr()

    assert orchestrator.run(session) == ("", 0)
    output = capsys.readouterr().out
    assert "NATIVE_ALL baseline:" in output
    assert PASTEL_GREEN_WHITE in output
    assert host.pretty.always_on is False

    with PrettyWriter.suppress_info():
        assert orchestrator.run(session) == ("", 0)
    assert "NATIVE_ALL baseline:" not in capsys.readouterr().out


@pytest.mark.parametrize("blocked_by_filter", [True, False])
def test_blocked_final_query_stops_before_retrieval(
    monkeypatch: pytest.MonkeyPatch, blocked_by_filter: bool
) -> None:
    host = HostStub()
    session = StubSession()
    session.is_service = False
    session.flow_visualizer = False
    session.final_prompt_check_md = ""
    host.aiHelpers = SimpleNamespace(
        accumulator=SimpleNamespace(format_results_as_md=MagicMock(return_value="")),
        check_user_prompt_with_filter_chain=MagicMock(
            return_value=(blocked_by_filter, [])
        ),
        check_prompt_with_llm_guard=MagicMock(return_value=(True, "blocked")),
    )
    host.cfg = SimpleNamespace(get_bool=MagicMock(return_value=False))
    host._log_final_query_check = MagicMock()
    host._check_gates = lambda current, final: QueryNormalizer._check_gates(
        host, current, final
    )
    orchestrator = Orchestrator(host)
    plan = RetrievalPlan(
        "raw action",
        "resolved subject",
        [],
        "ALL",
        "resolved subject",
        "resolved subject",
    )
    monkeypatch.setattr(
        orchestrator.orchestratorOverrides,
        "resolve_orchestration_flow_profile",
        MagicMock(
            return_value=SimpleNamespace(
                name="test", explanation="", enable_rerank=True
            )
        ),
    )
    monkeypatch.setattr(
        orchestrator, "_prepare_session_flow_profile", MagicMock(return_value=None)
    )
    monkeypatch.setattr(
        orchestrator, "_normalize_user_query", MagicMock(return_value=plan)
    )
    post_gate_pipeline = MagicMock()
    monkeypatch.setattr(orchestrator, "_run_post_gate_pipeline", post_gate_pipeline)

    result = orchestrator.run(session)

    assert result == ("", 0)
    host.aiHelpers.check_user_prompt_with_filter_chain.assert_called_once_with(
        "resolved subject", "PROMPT_CHECK"
    )
    if blocked_by_filter:
        host.aiHelpers.check_prompt_with_llm_guard.assert_not_called()
    else:
        host.aiHelpers.check_prompt_with_llm_guard.assert_called_once_with(
            "resolved subject"
        )
    assert session.final_query_compliance_blocked
    assert "_set_vector_store" not in host.calls
    post_gate_pipeline.assert_not_called()


def test_vector_execution_feedback_excludes_failed_queries_but_keeps_zero_hits():
    from Chat.Chatter import Chatter
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    doc = SimpleNamespace(
        page_content="evidence",
        metadata={"id": "result", "chroma_sim": 0.37, "Language": "German"},
    )
    queries: list[str] = []
    pretty = MagicMock()

    def search(query: str, **_kwargs: Any):
        prefix = (
            "Query"
            if query == "primary"
            else (
                "Guardrail query"
                if query == "failed seed"
                else f"Alternate query {len(queries) - 1}"
            )
        )
        pretty.write.assert_called_with(
            "I", "Chroma", f"{prefix}: {query!r}", color=YELLOW
        )
        queries.append(query)
        if query in {"failed seed", "failed alternate"}:
            raise RuntimeError("retriever unavailable")
        return [doc] if query == "successful alternate" else []

    def annotate_chunks(hits: list[Any]) -> list[Any]:
        return hits

    host = SimpleNamespace(
        vector_store=SimpleNamespace(similarity_search_with_score=search),
        persist_directory="test",
        pretty=pretty,
        perf_logger=MagicMock(),
        _query_language_label=MagicMock(return_value="english"),
        _vector_kwargs=MagicMock(return_value={}),
        chatContext=SimpleNamespace(annotate_chunks=annotate_chunks),
        _print_chroma_debug=MagicMock(),
    )
    session = LocalSessionStub()
    session.vector_hyde_search_queries = set()

    result = LocalRetrieverExecutor.run_vector_retriever_with_guardrail(
        host,
        mySession=session,
        main_retrieval_query="primary",
        secondary_guardrail_query="failed seed",
        use_guardrail=True,
        alternate_queries=[
            "empty alternate",
            "failed alternate",
            "successful alternate",
        ],
    )

    assert queries == [
        "primary",
        "failed seed",
        "empty alternate",
        "failed alternate",
        "successful alternate",
    ]
    assert result.alternate_queries == ["empty alternate", "successful alternate"]
    assert session.retriever_best_scores["Vector"].best == pytest.approx(0.37)
    assert set(session.retriever_language_scores["Vector"]) == {"de"}
    assert session.retriever_language_scores["Vector"]["de"].hits == 1
    assert session.retrieval_queries_used == [
        "primary",
        "empty alternate",
        "successful alternate",
    ]
    assert session.vector_hyde_search_queries == {
        "primary",
        "empty alternate",
        "successful alternate",
    }
    notice = Chatter._build_query_notice(SimpleNamespace(), session, "primary")
    assert "queries (executed)" in notice
    assert "empty alternate" in notice and "successful alternate" in notice
    assert "failed alternate" not in notice and "failed seed" not in notice
    assert sum(call.args[0] == "W" for call in host.pretty.write.call_args_list) == 2


def test_vector_primary_query_is_shown_before_failure():
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    pretty = MagicMock()

    def search(query: str, **_kwargs: Any) -> list[Any]:
        pretty.write.assert_called_with(
            "I", "Chroma", f"Query: {query!r}", color=YELLOW
        )
        raise RuntimeError("vector search failed")

    host = SimpleNamespace(
        vector_store=SimpleNamespace(similarity_search_with_score=search),
        persist_directory="test",
        pretty=pretty,
        perf_logger=MagicMock(),
        _query_language_label=MagicMock(return_value="de"),
        _vector_kwargs=MagicMock(return_value={}),
    )
    with pytest.raises(RuntimeError, match="vector search failed"):
        LocalRetrieverExecutor.run_vector_retriever_with_guardrail(
            host,
            mySession=LocalSessionStub(),
            main_retrieval_query="primary",
            secondary_guardrail_query="",
            use_guardrail=False,
            alternate_queries=[],
        )
    assert not any(call.args[0] == "O" for call in pretty.write.call_args_list)


@pytest.mark.parametrize("failed_query", [None, "primary", "guardrail"])
def test_indexed_execution_feedback_is_recorded_only_after_completion(failed_query):
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    def search(query: str, **_kwargs: Any):
        if query == failed_query:
            raise RuntimeError("index unavailable")
        return []

    session = LocalSessionStub()
    host = SimpleNamespace(
        collection=object(),
        collection_name="test",
        pretty=MagicMock(),
        perf_logger=MagicMock(),
        _query_language_label=MagicMock(return_value="english"),
    )
    arguments = dict(
        mySession=session,
        retriever=MagicMock(query=MagicMock(side_effect=search)),
        directory_for_collection=MagicMock(return_value="index"),
        label="BM25",
        file_filter=None,
        main_retrieval_query="primary",
        secondary_guardrail_query="guardrail",
        use_guardrail=True,
    )

    if failed_query:
        with pytest.raises(RuntimeError, match="index unavailable"):
            LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(
                host, **arguments
            )
    else:
        assert LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(
            host, **arguments
        ) == ([], 0, 0)

    expected = (
        []
        if failed_query == "primary"
        else ["primary"] if failed_query == "guardrail" else ["primary", "guardrail"]
    )
    assert session.retrieval_queries_used == expected


def test_indexed_best_score_is_recorded_before_guardrail_fusion():
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    main = SimpleNamespace(id="same", page_content="same", metadata={"bm25_score": 2.0})
    guardrail = SimpleNamespace(
        id="same", page_content="same", metadata={"bm25_score": 9.0}
    )
    retriever = MagicMock()
    retriever.query.side_effect = [[main], [guardrail]]
    host = SimpleNamespace(
        collection=object(),
        collection_name="test",
        pretty=MagicMock(),
        perf_logger=MagicMock(),
        bm25_retriever=SimpleNamespace(rrf_k=60),
        _query_language_label=MagicMock(return_value="english"),
    )
    session = LocalSessionStub()

    docs, _, _ = LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(
        host,
        mySession=session,
        retriever=retriever,
        directory_for_collection=MagicMock(return_value="index"),
        label="BM25",
        file_filter=None,
        main_retrieval_query="main",
        secondary_guardrail_query="guardrail",
        use_guardrail=True,
    )

    assert docs == [main]
    assert docs[0].metadata["bm25_score"] == 2.0
    assert session.retriever_best_scores["BM25"].best == 9.0


@pytest.mark.parametrize(
    ("label", "method_name"),
    [("BM25", "get_bm25_dir"), ("Graph", "get_graph_dir"), ("Regex", "get_regex_dir")],
)
def test_indexed_retrieval_uses_retriever_directory_method(
    monkeypatch, label, method_name
):
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor
    from Helpers.DebugHelper import DebugHelper
    from Retrievers.BM25Retriever import BM25Retriever
    from Retrievers.GraphRetriever import GraphRetriever
    from Retrievers.RegexRetriever import RegexRetriever

    kind = {"BM25": BM25Retriever, "Graph": GraphRetriever, "Regex": RegexRetriever}[
        label
    ]
    retriever = MagicMock(spec=kind)
    directory = getattr(retriever, method_name)
    directory.return_value = f"{label}-index"
    retriever.query.return_value = []
    host = SimpleNamespace(
        collection=object(),
        collection_name="collection",
        persist_directory="store",
        pretty=MagicMock(),
        perf_logger=MagicMock(),
        _query_language_label=MagicMock(return_value="english"),
    )
    host._run_indexed_retriever_with_guardrail = lambda **kwargs: (
        LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(host, **kwargs)
    )
    monkeypatch.setattr(DebugHelper, "check_session", lambda *_args: False)

    result = LocalRetrieverExecutor.run_indexed_local_retrievers(
        host,
        LocalSessionStub(),
        indexed_specs=[(label, True, 1.0, retriever, 1000, MagicMock())],
        main_retrieval_query="primary",
        secondary_guardrail_query="",
        use_guardrail=False,
        file_filter=None,
    )

    directory.assert_called_once_with("collection")
    retriever.load_or_rebuild.assert_called_once_with(
        f"{label}-index", "collection", host.collection
    )
    assert result == ({"BM25": [], "Graph": [], "Regex": []}, 0, 0)


def test_indexed_retrieval_propagates_directory_errors():
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    retriever = MagicMock()
    directory = MagicMock(side_effect=RuntimeError("index directory unavailable"))
    host = SimpleNamespace(
        collection=object(),
        collection_name="collection",
        pretty=MagicMock(),
        perf_logger=MagicMock(),
        _query_language_label=MagicMock(return_value="english"),
    )
    with pytest.raises(RuntimeError, match="index directory unavailable"):
        LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(
            host,
            mySession=LocalSessionStub(),
            retriever=retriever,
            directory_for_collection=directory,
            label="Graph",
            main_retrieval_query="primary",
            secondary_guardrail_query="",
            use_guardrail=False,
            file_filter=None,
        )
    retriever.load_or_rebuild.assert_not_called()
    retriever.query.assert_not_called()


def test_indexed_retrieval_rejects_unknown_label():
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    with pytest.raises(ValueError, match="Unknown indexed retriever: 'Other'"):
        LocalRetrieverExecutor.run_indexed_local_retrievers(
            SimpleNamespace(),
            LocalSessionStub(),
            indexed_specs=[("Other", True, 1.0, MagicMock(), 1000, MagicMock())],
            main_retrieval_query="primary",
            secondary_guardrail_query="",
            use_guardrail=False,
            file_filter=None,
        )


@pytest.mark.parametrize("label", ["BM25", "Graph", "Regex"])
@pytest.mark.parametrize(
    ("use_guardrail", "failed_query"),
    [(False, None), (True, None), (True, "primary"), (True, "guardrail")],
)
def test_indexed_query_is_printed_before_each_search(
    label: str,
    use_guardrail: bool,
    failed_query: str | None,
) -> None:
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    events: list[tuple[Any, ...]] = []
    pretty = MagicMock()

    def record_write(*args: Any, **kwargs: Any) -> None:
        events.append(("write", *args, kwargs.get("color")))

    pretty.write.side_effect = record_write

    def search(query: str, **_kwargs: Any) -> list[Any]:
        events.append(("search", query))
        if query == failed_query:
            raise RuntimeError("index unavailable")
        return []

    host = SimpleNamespace(
        collection=object(),
        collection_name="test",
        pretty=pretty,
        perf_logger=MagicMock(),
        _query_language_label=MagicMock(return_value="de"),
    )
    arguments = dict(
        mySession=LocalSessionStub(),
        retriever=MagicMock(query=MagicMock(side_effect=search)),
        directory_for_collection=MagicMock(return_value="index"),
        label=label,
        file_filter={"Language": "de"},
        main_retrieval_query="primary",
        secondary_guardrail_query="guardrail",
        use_guardrail=use_guardrail,
    )
    should_fail = failed_query == "primary" or (
        use_guardrail and failed_query == "guardrail"
    )
    if should_fail:
        with pytest.raises(RuntimeError, match="index unavailable"):
            LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(
                host, **arguments
            )
    else:
        assert LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(
            host, **arguments
        ) == ([], 0, 0)

    searches = [event[1] for event in events if event[0] == "search"]
    expected = (
        ["primary", "guardrail"]
        if use_guardrail and failed_query != "primary"
        else ["primary"]
    )
    assert searches == expected
    for query in searches:
        search_index = events.index(("search", query))
        title = "Query" if query == "primary" else "Guardrail query"
        assert events[search_index - 1] == (
            "write",
            "I",
            label,
            f"{title}: {query!r}",
            YELLOW,
        )
    assert (
        any(event[0] == "write" and event[1] == "O" for event in events)
        is not should_fail
    )


class StubSession:
    def __init__(self) -> None:
        self.debug = MagicMock()
        self.retrieve_mode: str = "ALL"
        self.web_search: bool = False
        self.query: str = "Q2"
        self.history_rewrite_input_query: str | None = "Q1"
        self.history_rewrite_output_query: str | None = None
        self.history_rewrite_query_pairs: list[tuple[str | None, str | None]] = []
        self.enable_keyword_action_splitter: bool | None = False
        self.debug_level: int = 3000
        self.debug_mode: str = "le"
        self.user_language: str | None = "english"
        self.rewrite_was_underspecified = False
        self.force_skip_rewrite = False
        self.use_chat_context = None
        self.enable_query_rewrite = None
        self.enable_pronoun_substitution = None


class LocalSessionStub:
    def __init__(self) -> None:
        self.cfg = Config()
        self.debug = MagicMock()
        self.retrieval_queries_used: list[str] = []
        self.retriever_best_scores = {}
        self.retriever_language_scores = {}
        self.vector_weight: float | None = None
        self.bm25_weight: float | None = None
        self.graph_weight: float | None = None
        self.regex_weight: float | None = None
        self.base_kwargs: dict[str, Any] | None = None
        self.retriever_k: int | None = 5
        self.current_query_lang: str | None = "english"
        self.user_language: str | None = "english"
        self.retrieval_language: str | None = "english"
        self.user_query_original: str | None = None
        self.debug_level: int = 3000
        self.debug_mode: str = "le"

        self.guardrail_retrieval_hit_count: int | None = None
        self.main_retrieval_hit_count: int | None = None
        self.original_language_retrieval_leg_enabled: bool = False
        self.original_language_retrieval_leg_query: str | None = None
        self.original_language_retrieval_leg_language: str | None = None
        self.original_language_retrieval_leg_reason: str | None = None
        self.original_language_retrieval_leg_vector_hits: int | None = None
        self.original_language_retrieval_leg_vector_added: int | None = None
        self.original_language_retrieval_leg_vector_overlap: int | None = None
        self.original_language_retrieval_leg_bm25_hits: int | None = None
        self.original_language_retrieval_leg_bm25_added: int | None = None
        self.original_language_retrieval_leg_bm25_overlap: int | None = None
        self.original_language_retrieval_leg_graph_hits: int | None = None
        self.original_language_retrieval_leg_graph_added: int | None = None
        self.original_language_retrieval_leg_graph_overlap: int | None = None
        self.original_language_retrieval_leg_regex_hits: int | None = None
        self.original_language_retrieval_leg_regex_added: int | None = None
        self.original_language_retrieval_leg_regex_overlap: int | None = None


class WebSessionStub:
    def __init__(self, *, web_search: bool, query: str = "QWEB") -> None:
        self.cfg = Config()
        self.web_search = web_search
        self.retriever_best_scores = {}
        self.retriever_language_scores = {}
        self.query = query
        self.fetch_page_content = False
        self.collection_name = "Test"
        self.debug_level = 0
        self.debug_mode = "ge"


class WebDocStub:
    def __init__(self, url: str) -> None:
        self.page_content = f"snippet for {url}"
        self.metadata: dict[str, Any] = {
            "FilePath": url,
            "chroma_score": 0.5,
        }


class RetrievalDocStub:
    def __init__(self, doc_id: str) -> None:
        self.page_content = doc_id
        self.metadata: dict[str, Any] = {
            "id": doc_id,
            "retriever_sources": "Vector",
        }


class WebCfgStub:
    def __init__(
        self,
        *,
        max_results: int = 5,
        bm25_pre_filter: float = 0.0,
        cosine_pre_filter: float = 0.0,
    ) -> None:
        self.max_results = max_results
        self.bm25_pre_filter = bm25_pre_filter
        self.cosine_pre_filter = cosine_pre_filter

    def get_int(self, key: str) -> int | None:
        if key == "_WEB_SEARCH.max_results":
            return self.max_results
        return None

    def get_float(self, key: str) -> float | None:
        if key == "_WEB_SEARCH.bm25_pre_filter":
            return self.bm25_pre_filter
        if key == "_WEB_SEARCH.cosine_pre_filter":
            return self.cosine_pre_filter
        return None


class WebRetrieverStub:
    def __init__(self, docs: list[WebDocStub]) -> None:
        self.docs = docs
        self.calls: list[tuple[str, int, bool, str, str]] = []

    def query(
        self,
        query: str,
        *,
        k: int,
        fetch_page_content: bool,
        original_query: str,
        collection: str,
    ) -> list[WebDocStub]:
        self.calls.append((query, k, fetch_page_content, original_query, collection))
        return list(self.docs)


class WebPreFilterStub:
    def __init__(
        self,
        *,
        bm25_out: list[WebDocStub] | None = None,
        cosine_out: list[WebDocStub] | None = None,
    ) -> None:
        self.bm25_out = bm25_out
        self.cosine_out = cosine_out
        self.bm25_calls: list[tuple[list[WebDocStub], str]] = []
        self.cosine_calls: list[tuple[list[WebDocStub], str, list[float]]] = []

    def bm25_prefilter(self, docs: list[WebDocStub], query: str) -> list[WebDocStub]:
        self.bm25_calls.append((list(docs), query))
        if self.bm25_out is not None:
            return list(self.bm25_out)
        return list(docs)

    def cosine_prefilter(
        self,
        docs: list[WebDocStub],
        query: str,
        *,
        query_vec: list[float],
    ) -> list[WebDocStub]:
        self.cosine_calls.append((list(docs), query, list(query_vec)))
        if self.cosine_out is not None:
            return list(self.cosine_out)
        return list(docs)


class EmbedderStub:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def embed_query(self, query: str) -> list[float]:
        self.calls.append(query)
        return [0.1, 0.2]


class HostStub:
    def __init__(
        self, *, set_vector_ok: bool = True, gate_result: bool = False
    ) -> None:
        self.set_vector_ok = set_vector_ok
        self.gate_result = gate_result

        self.pretty = StubPretty()
        self.collection = None
        self.perf_logger = StubPerfLogger()
        self.promptRewrite = MagicMock()
        self.chatContext = SimpleNamespace(conversation_id=None)

        self.calls: list[str] = []
        self.merge_args: tuple[Any, ...] | None = None

    def normalize_language_bucket(self, language: Any) -> str | None:
        return str(language or "").strip().lower() or None

    @staticmethod
    def mode_flags_for_local_retrievers(
        retrieve_mode: str,
    ) -> tuple[bool, bool, bool, bool]:
        mode = str(retrieve_mode or "").strip().upper()
        if mode == "VECTOR":
            return (True, False, False, False)
        if mode == "BM25":
            return (False, True, False, False)
        if mode == "GRAPH":
            return (False, False, True, False)
        if mode == "REGEX":
            return (False, False, False, True)
        if mode == "VECTOR_BM25":
            return (True, True, False, False)
        if mode == "VECTOR_GRAPH":
            return (True, False, True, False)
        if mode == "BM25_GRAPH":
            return (False, True, True, False)
        if mode == "VECTOR_REGEX":
            return (True, False, False, True)
        if mode == "BM25_REGEX":
            return (False, True, False, True)
        if mode == "GRAPH_REGEX":
            return (False, False, True, True)
        if mode == "WEB":
            return (False, False, False, False)
        return (True, True, True, True)

    def set_vector_store_for_retrieval(self, session: StubSession) -> bool:
        return self._set_vector_store(session)

    def _set_vector_store(self, session: StubSession) -> bool:
        _ = session
        self.calls.append("_set_vector_store")
        return self.set_vector_ok

    def prepare_session(self, session: StubSession) -> str:
        return self._prepare_session(session)

    def _prepare_session(self, session: StubSession) -> str:
        _ = session
        self.calls.append("_prepare_session")
        return "USER_ORIG"

    def _detect_raw_query_language(self, session: StubSession, query: str) -> str:
        return session.user_language or "english"

    def _resolve_referents(self, session: StubSession, query: str) -> str:
        return query

    def normalize_query(
        self, session: StubSession, user_query_original: str
    ) -> tuple[str, list[str]]:
        return self._normalize_query(session, user_query_original)

    def _normalize_query(
        self, session: StubSession, user_query_original: str
    ) -> tuple[str, list[str]]:
        _ = user_query_original
        self.calls.append("_normalize_query")
        session.query = "Q2"
        return "Q2", ["ALT1", "ALT2"]

    def check_gates(self, session: StubSession, final_query: str) -> bool:
        return self._check_gates(session, final_query)

    def _check_gates(self, session: StubSession, final_query: str) -> bool:
        _ = session
        _ = final_query
        self.calls.append("_check_gates")
        return self.gate_result

    def _resolve_guardrail_queries(
        self,
        *,
        main_retrieval_query: str,
        flow_translation_source_query: str,
    ) -> tuple[str, str, bool]:
        self.calls.append("_resolve_guardrail_queries")
        main_retrieval_query = main_retrieval_query or ""
        secondary_guardrail_query = (flow_translation_source_query or "").strip()
        use_guardrail = bool(
            secondary_guardrail_query
            and secondary_guardrail_query.lower()
            != main_retrieval_query.strip().lower()
        )
        return main_retrieval_query, secondary_guardrail_query, use_guardrail

    def _merge_and_select(
        self,
        session: StubSession,
        vector_docs: list[Any],
        bm25_docs: list[Any],
        graph_docs: list[Any],
        regex_docs: list[Any],
        web_docs: list[Any],
    ) -> list[Any]:
        _ = session
        self.calls.append("_merge_and_select")
        self.merge_args = (
            list(vector_docs),
            list(bm25_docs),
            list(graph_docs),
            list(regex_docs),
            list(web_docs),
        )
        return ["chosen1", "chosen2"]

    def build_context(self, session: StubSession, chosen: list[Any]) -> tuple[str, int]:
        return self._build_context(session, chosen)

    def _build_context(
        self, session: StubSession, chosen: list[Any]
    ) -> tuple[str, int]:
        _ = session
        self.calls.append("_build_context")
        return (f"CTX::{','.join(chosen)}", len(chosen))


class _LocalCollectionStub:
    def __init__(self, metadatas: list[dict[str, Any]] | None = None) -> None:
        self.metadatas = metadatas or [{"Language": "en"}]

    def get(self, **kwargs: Any) -> dict[str, Any]:
        _ = kwargs
        return {"metadatas": list(self.metadatas)}


class _LocalCfgStub:
    def __init__(
        self,
        pairs: list[list[str]] | None = None,
        active_languages: list[str] | None = None,
        indexed_settings: dict[str, Any] | None = None,
    ) -> None:
        self.pairs = pairs or [["en", "de"]]
        self.active_languages = active_languages or ["en", "de"]
        self.indexed_settings = indexed_settings or {}

    def get_dict(self, key: str, default: Any, silent: bool = False) -> Any:
        return dict(self.indexed_settings) if key == "_INDEXED_QUERY" else default

    def get_list(self, key: str, default: Any, silent: bool = False) -> Any:
        _ = (default, silent)
        if key == "_ARGOS_DEFINITIONS.ACTIVE_LANGUAGES":
            return list(self.active_languages)
        if key == "_ARGOS_DEFINITIONS.ARGOS_LANGUAGES":
            return list(self.pairs)
        return []

    indirect_list = get_list
    indirect_dict = get_dict


class _LocalSharedStub:
    def __init__(self) -> None:
        self.lang_name_to_code: dict[str, str] = {
            "english": "en",
            "german": "de",
        }


class _LocalTranslatingSharedStub(_LocalSharedStub):
    def __init__(self) -> None:
        super().__init__()
        self.calls: list[tuple[str, str, str]] = []

    def translate_text(
        self,
        text: str,
        target_lang: str,
        source_lang: str = "auto",
    ) -> str:
        self.calls.append((text, target_lang, source_lang))
        return f"{text}|{target_lang}"


class LocalHostStub:
    def __init__(
        self,
        *,
        use_guardrail: bool,
        mode_flags: tuple[bool, bool, bool, bool] = (False, True, False, False),
    ) -> None:
        self.use_guardrail = use_guardrail
        self.mode_flags = mode_flags
        self.calls: list[str] = []
        self.last_store_args: tuple[int, int] | None = None
        self.last_run_indexed_args: tuple[str, bool, dict[str, Any] | None] | None = (
            None
        )
        self.indexed_stage_labels: list[list[str]] = []
        self.run_indexed_file_filters: list[dict[str, Any] | None] = []
        self.run_indexed_primary_queries: list[str] = []
        self.run_indexed_guardrail_queries: list[str] = []
        self.collection = _LocalCollectionStub()
        self.cfg = _LocalCfgStub()
        self._shared = _LocalSharedStub()
        self.pretty = StubPretty()
        self.collection_name = "TestCollection"

    def mode_flags_for_local_retrievers(
        self, retrieve_mode: str
    ) -> tuple[bool, bool, bool, bool]:
        self.calls.append("mode_flags_for_local_retrievers")
        _ = retrieve_mode
        return self.mode_flags

    def _resolve_guardrail_queries(
        self,
        *,
        main_retrieval_query: str,
        flow_translation_source_query: str,
    ) -> tuple[str, str, bool]:
        self.calls.append("_resolve_guardrail_queries")
        return (
            main_retrieval_query,
            flow_translation_source_query.strip(),
            self.use_guardrail,
        )

    def normalize_language_bucket(self, language: Any) -> str | None:
        text = str(language or "").strip().lower()
        if not text:
            return None

        mapping_obj = getattr(self._shared, "lang_name_to_code", None)
        if isinstance(mapping_obj, dict):
            mapped = mapping_obj.get(text)
            if mapped is not None:
                mapped_text = str(mapped).strip().lower()
                if mapped_text:
                    return mapped_text

        return text

    def shape_indexed_stage_queries(
        self,
        mySession: LocalSessionStub,
        *,
        language_bucket: str | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        enable_translation: bool = True,
        enable_synonym_expansion: bool = False,
    ) -> tuple[str, str]:
        _ = mySession
        target_language = self.normalize_language_bucket(language_bucket)
        if not target_language or not enable_translation:
            return main_retrieval_query, secondary_guardrail_query

        if not target_language:
            return main_retrieval_query, secondary_guardrail_query
        if target_language == "en" or target_language.startswith("en-"):
            return main_retrieval_query, secondary_guardrail_query

        backend = str(getattr(self, "_translation_backend", "off") or "off")
        if backend.strip().lower() != "argos":
            return main_retrieval_query, secondary_guardrail_query

        translate_text = getattr(self._shared, "translate_text", None)
        if not callable(translate_text):
            return main_retrieval_query, secondary_guardrail_query

        def _translate_query(query: str) -> str:
            if not query:
                return query
            try:
                translated_obj = translate_text(query, target_language, "en")
            except Exception:
                return query
            translated = str(translated_obj or "").strip()
            return translated or query

        return _translate_query(main_retrieval_query), _translate_query(
            secondary_guardrail_query
        )

    def resolve_file_filter(self, session: LocalSessionStub) -> dict[str, Any] | None:
        self.calls.append("resolve_file_filter")
        _ = session
        return {"FileName": "A.txt"}

    def run_vector_retriever_with_guardrail(
        self,
        *,
        mySession: LocalSessionStub,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        alternate_queries: list[str],
    ) -> VectorStageResult:
        self.calls.append("run_vector_retriever_with_guardrail")
        for query in [
            main_retrieval_query,
            secondary_guardrail_query if use_guardrail else "",
            *alternate_queries,
        ]:
            OrchestratorMessages.record_retrieval_query(mySession, query)
        return VectorStageResult(["v1"], 1, 2, list(alternate_queries))

    @staticmethod
    def accumulate_retrieval_hit_counts(
        current_guardrail_hits: int,
        current_main_hits: int,
        additional_guardrail_hits: int,
        additional_main_hits: int,
    ) -> tuple[int, int]:
        return (
            current_guardrail_hits + additional_guardrail_hits,
            current_main_hits + additional_main_hits,
        )

    def indexed_retriever_specs(
        self,
        mySession: LocalSessionStub,
        *,
        bm25_enabled: bool,
        graph_enabled: bool,
        regex_enabled: bool,
    ) -> list[tuple[str, bool, float, Any, int, Any]]:
        self.calls.append("indexed_retriever_specs")
        _ = mySession

        def _noop_debug_printer(docs: list[Any]) -> None:
            _ = docs

        return [
            ("BM25", bm25_enabled, 1.0, object(), 1000, _noop_debug_printer),
            ("Graph", graph_enabled, 1.0, object(), 3000, _noop_debug_printer),
            ("Regex", regex_enabled, 1.0, object(), 3000, _noop_debug_printer),
        ]

    def run_indexed_local_retrievers(
        self,
        mySession: LocalSessionStub,
        *,
        indexed_specs: list[tuple[str, bool, float, Any, int, Any]],
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        file_filter: dict[str, Any] | None,
    ) -> tuple[dict[str, list[Any]], int, int]:
        self.calls.append("_run_indexed_local_retrievers")
        _ = mySession
        active_labels = [
            label
            for label, enabled, weight, *_ in indexed_specs
            if enabled and weight != 0.0
        ]
        self.indexed_stage_labels.append(active_labels)
        self.run_indexed_file_filters.append(file_filter)
        self.run_indexed_primary_queries.append(main_retrieval_query)
        self.run_indexed_guardrail_queries.append(secondary_guardrail_query)
        self.last_run_indexed_args = (main_retrieval_query, use_guardrail, file_filter)

        docs: dict[str, list[Any]] = {
            "BM25": [],
            "Graph": [],
            "Regex": [],
        }
        guardrail_hits = 0
        main_hits = 0

        if "BM25" in active_labels:
            if secondary_guardrail_query and use_guardrail:
                docs["BM25"] = ["b1", "b2"]
                guardrail_hits += 2
                main_hits += 3
            else:
                docs["BM25"] = ["b1"]
                main_hits += 1

        if "Graph" in active_labels:
            docs["Graph"] = ["g1"]

        if "Regex" in active_labels:
            docs["Regex"] = ["r1"]

        if active_labels:
            OrchestratorMessages.record_retrieval_query(mySession, main_retrieval_query)
            if use_guardrail:
                OrchestratorMessages.record_retrieval_query(
                    mySession, secondary_guardrail_query
                )
        return docs, guardrail_hits, main_hits

    def store_guardrail_retrieval_hit_counts(
        self,
        mySession: LocalSessionStub,
        *,
        guardrail_retrieval_hit_count: int,
        main_retrieval_hit_count: int,
    ) -> None:
        self.calls.append("store_guardrail_retrieval_hit_counts")
        self.last_store_args = (guardrail_retrieval_hit_count, main_retrieval_hit_count)
        mySession.guardrail_retrieval_hit_count = guardrail_retrieval_hit_count
        mySession.main_retrieval_hit_count = main_retrieval_hit_count


class WebHostStub:
    def __init__(
        self,
        docs: list[WebDocStub],
        *,
        cfg: WebCfgStub,
        bm25_out: list[WebDocStub] | None = None,
        cosine_out: list[WebDocStub] | None = None,
    ) -> None:
        self.pretty = StubPretty()
        self.perf_logger = StubPerfLogger()
        self.cfg = cfg
        self.web_retriever = WebRetrieverStub(docs)
        self.web_pre_filter = WebPreFilterStub(
            bm25_out=bm25_out,
            cosine_out=cosine_out,
        )
        self.embedder = EmbedderStub()

        self.web_debug_calls: list[list[Any]] = []
        self.web_prefilter_debug_calls: list[tuple[str, float, int, int]] = []

    def _print_web_debug(self, docs: list[Any]) -> None:
        self.web_debug_calls.append(list(docs))

    def print_web_debug(self, docs: list[Any]) -> None:
        self._print_web_debug(docs)

    def _print_web_prefilter_debug(
        self,
        kept: list[Any],
        dropped: list[Any],
        filter_name: str,
        threshold: float,
    ) -> None:
        self.web_prefilter_debug_calls.append(
            (filter_name, threshold, len(kept), len(dropped))
        )


class TestOrchestrator:
    def test_flow_can_select_rewrite_input_as_main_and_final_as_guardrail(self) -> None:
        orchestrator = Orchestrator(HostStub())
        session = StubSession()
        plan = RetrievalPlan(
            user_query_original="original",
            final_query="rewritten",
            alternate_queries=[],
            retrieve_mode="ALL",
            main_retrieval_query="rewritten",
            flow_translation_source_query="before rewrite",
        )
        profile = replace(
            orchestrator.orchestratorOverrides.resolve_orchestration_flow_profile(
                session
            ),
            main_retrieval_query_source="TRANSLATED_QUERY",
            secondary_guardrail_query_source="REWRITTEN_QUERY",
            enable_guardrail_leg=True,
        )

        inputs = orchestrator._resolve_guardrail_inputs_for_flow(
            session, plan=plan, flow_profile=profile
        )

        assert inputs.main_retrieval_query == "before rewrite"
        assert inputs.secondary_guardrail_query == "rewritten"
        assert inputs.use_guardrail is True

    def test_retrieval_vector_setup_does_not_reacquire_lock(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        class NonReentrantLock:
            held = False

            def __enter__(self) -> None:
                if self.held:
                    raise RuntimeError("lock acquired twice")
                self.held = True

            def __exit__(self, *args: Any) -> None:
                self.held = False

        host = HostStub()
        host._lock = NonReentrantLock()
        orchestrator = Orchestrator(host)
        host._retrieve = orchestrator.run
        host.set_vector_store_for_retrieval = (
            lambda session: RAGChatImpl.set_vector_store_for_retrieval(host, session)
        )
        monkeypatch.setattr(
            orchestrator, "_run_post_gate_pipeline", MagicMock(return_value=("OK", 1))
        )

        assert RAGChatImpl.retrieve(host, StubSession()) == ("OK", 1)
        assert "_set_vector_store" in host.calls
        assert host._lock.held is False

    def test_run_happy_path_sequences_stages(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        session.web_search = True

        orchestrator = Orchestrator(host)
        captured_local_args: tuple[str, str, list[str], str] | None = None
        captured_web_args: tuple[str, str] | None = None
        captured_guardrail_use: bool | None = None

        def _fake_run_local_docs_stage(
            my_session: StubSession,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            nonlocal captured_local_args, captured_guardrail_use
            _ = my_session
            captured_local_args = (
                retrieve_mode,
                main_retrieval_query,
                list(alternate_queries),
                flow_translation_source_query,
            )
            if resolved_guardrail is not None:
                captured_guardrail_use = bool(
                    getattr(resolved_guardrail, "use_guardrail", False)
                )
            return type(
                "_Docs",
                (),
                {
                    "vector_docs": ["v1"],
                    "bm25_docs": ["b1", "b2"],
                    "graph_docs": ["g1"],
                    "regex_docs": ["r1"],
                    "hyde_docs": [],
                    "hyde_enabled": False,
                },
            )()

        def _fake_run_web_retriever(
            my_session: StubSession,
            retrieve_mode: str,
            user_query_original: str,
        ) -> list[Any]:
            nonlocal captured_web_args
            _ = my_session
            captured_web_args = (retrieve_mode, user_query_original)
            return ["w1"]

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "run_local_docs_stage",
            _fake_run_local_docs_stage,
        )
        monkeypatch.setattr(
            orchestrator,
            "run_web_retriever",
            _fake_run_web_retriever,
        )

        context, count = orchestrator.run(session)

        assert (context, count) == ("CTX::chosen1,chosen2", 2)
        assert host.calls == [
            "_prepare_session",
            "_normalize_query",
            "_check_gates",
            "_set_vector_store",
            "_merge_and_select",
            "_build_context",
        ]
        assert captured_local_args == ("ALL", "Q2", ["ALT1", "ALT2"], "Q1")
        assert captured_guardrail_use is True
        assert captured_web_args == ("ALL", "USER_ORIG")
        assert host.merge_args == (["v1"], ["b1", "b2"], ["g1"], ["r1"], ["w1"])
        assert len(host.perf_logger.calls) == 1

    def test_run_applies_flow_rewrite_and_pronoun_switches_before_normalize(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        class _CfgStub:
            def get_dict(self, key: str, default: Any = None) -> dict[str, Any]:
                if key == "_ORCHESTRATION_FLOWS":
                    return {
                        "FLOW_OFF": {
                            "use_query_rewrite": False,
                            "use_pronoun_substitution": False,
                            "run_low_score_fallback": False,
                            "run_low_recall_rescue": False,
                        }
                    }
                return default if isinstance(default, dict) else {}

            def get_list(self, key: str, default: Any = None) -> list[Any]:
                if key == "_ALLOWED_ORCHESTRATION_FLOWS":
                    return ["FLOW_OFF"]
                return default if isinstance(default, list) else []

            def get_str(self, key: str, default: str = "") -> str:
                if key == "_ACTIVE_ORCHESTRATION_FLOW":
                    return "FLOW_OFF"
                return default

        class _FlowControlHost(HostStub):
            def __init__(self) -> None:
                super().__init__(set_vector_ok=True, gate_result=False)
                self.cfg = _CfgStub()
                self.observed_rewrite_flag: bool | None = None
                self.observed_pronoun_flag: bool | None = None
                self.observed_low_score_fallback_flag: bool | None = None
                self.observed_low_recall_rescue_flag: bool | None = None

            def _normalize_query(
                self,
                session: StubSession,
                user_query_original: str,
            ) -> tuple[str, list[str]]:
                _ = user_query_original
                self.calls.append("_normalize_query")
                self.observed_rewrite_flag = bool(
                    getattr(session, "enable_query_rewrite", None)
                )
                self.observed_pronoun_flag = bool(
                    getattr(session, "enable_pronoun_substitution", None)
                )
                self.observed_low_score_fallback_flag = bool(
                    getattr(session, "enable_low_score_fallback", None)
                )
                self.observed_low_recall_rescue_flag = bool(
                    getattr(session, "enable_low_recall_rescue", None)
                )
                return "Q2", ["ALT1", "ALT2"]

        host = _FlowControlHost()
        session = StubSession()
        orchestrator = Orchestrator(host)

        def _fake_run_post_gate_pipeline(
            mySession: StubSession,
            *,
            pipeline_inputs: Any,
        ) -> tuple[str, int]:
            _ = (mySession, pipeline_inputs)
            return "CTX::FLOW", 1

        monkeypatch.setattr(
            orchestrator,
            "_run_post_gate_pipeline",
            _fake_run_post_gate_pipeline,
        )

        context, count = orchestrator.run(session)

        assert (context, count) == ("CTX::FLOW", 1)
        assert host.observed_rewrite_flag is False
        assert host.observed_pronoun_flag is False
        assert host.observed_low_score_fallback_flag is False
        assert host.observed_low_recall_rescue_flag is False
        assert bool(getattr(session, "enable_query_rewrite", True)) is False
        assert bool(getattr(session, "enable_pronoun_substitution", True)) is False
        assert bool(getattr(session, "enable_low_score_fallback", True)) is False
        assert bool(getattr(session, "enable_low_recall_rescue", True)) is False

    def test_pre_gate_disabled_stages_provide_explicit_empty_inputs(self) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        session.user_query_original = "Wie leben Igel?"
        session.user_language = "german"
        orchestrator = Orchestrator(host)
        profile = orchestrator.orchestratorOverrides.resolve_orchestration_flow_profile(
            session
        )
        profile = replace(
            profile,
            enable_keyword_action_splitter=False,
            enable_query_rewrite=False,
            enable_pronoun_substitution=False,
            enable_guardrail_leg=False,
            enable_original_language_vector_leg=False,
            enable_vector_alternate_queries=False,
            enable_indexed_query_shaping=False,
            enable_indexed_query_translation=False,
            enable_indexed_query_wordnet_expansion=False,
        )

        result = orchestrator._run_pre_gate_pipeline(session, flow_profile=profile)

        assert result.should_abort is False
        assert result.post_gate_inputs is not None
        assert result.post_gate_inputs.resolved_guardrail == GuardrailInputs(
            main_retrieval_query="Q2",
            secondary_guardrail_query="",
            use_guardrail=False,
        )
        assert result.post_gate_inputs.alternate_queries == []
        assert result.post_gate_inputs.enable_original_language_vector_leg is False
        assert result.post_gate_inputs.enable_indexed_query_shaping is False
        assert result.post_gate_inputs.enable_indexed_query_translation is False
        assert result.post_gate_inputs.enable_indexed_query_wordnet_expansion is False
        assert session.enable_query_rewrite is False
        assert session.enable_pronoun_substitution is False

    def test_run_emits_yellow_flow_stage_knob_status_lines(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        class _CfgStub:
            def get_dict(self, key: str, default: Any = None) -> dict[str, Any]:
                if key == "_ORCHESTRATION_FLOWS":
                    return {
                        "FLOW_MIXED": {
                            "use_query_rewrite": True,
                            "use_pronoun_substitution": False,
                            "use_secondary_query": False,
                            "use_original_language_vector": True,
                            "shape_indexed_queries": True,
                            "use_vector_alternates": False,
                            "run_vector": True,
                            "run_bm25": False,
                            "run_graph": True,
                            "run_regex": False,
                            "run_low_score_fallback": False,
                            "run_low_recall_rescue": False,
                        }
                    }
                return default if isinstance(default, dict) else {}

            def get_list(self, key: str, default: Any = None) -> list[Any]:
                if key == "_ALLOWED_ORCHESTRATION_FLOWS":
                    return ["FLOW_MIXED"]
                return default if isinstance(default, list) else []

            def get_str(self, key: str, default: str = "") -> str:
                if key == "_ACTIVE_ORCHESTRATION_FLOW":
                    return "FLOW_MIXED"
                return default

        class _FlowMessageHost(HostStub):
            def __init__(self) -> None:
                super().__init__(set_vector_ok=True, gate_result=False)
                self.cfg = _CfgStub()

        host = _FlowMessageHost()
        session = StubSession()
        orchestrator = Orchestrator(host)

        def _fake_run_post_gate_pipeline(
            mySession: StubSession,
            *,
            pipeline_inputs: Any,
        ) -> tuple[str, int]:
            _ = (mySession, pipeline_inputs)
            return "CTX::FLOW", 1

        monkeypatch.setattr(
            orchestrator,
            "_run_post_gate_pipeline",
            _fake_run_post_gate_pipeline,
        )

        context, count = orchestrator.run(session)
        assert (context, count) == ("CTX::FLOW", 1)

        knob_messages = [
            (str(call[0][2]), call[1].get("color"))
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]

        assert any(
            "Query rewrite stage" in message
            and "Activated" in message
            and "knob=use_query_rewrite" in message
            and color == CYAN
            for message, color in knob_messages
        )
        assert any(
            "Pronoun substitution stage" in message
            and "Not activated" in message
            and "knob=use_pronoun_substitution" in message
            and color == CYAN
            for message, color in knob_messages
        )
        assert any(
            "BM25 retriever stage" in message
            and "Not activated" in message
            and "knob=run_bm25" in message
            and color == CYAN
            for message, color in knob_messages
        )
        assert any(
            "Low-score fallback action" in message
            and "Not activated" in message
            and "knob=run_low_score_fallback" in message
            and color == CYAN
            for message, color in knob_messages
        )
        assert any(
            "Low-recall rescue action" in message
            and "Not activated" in message
            and "knob=run_low_recall_rescue" in message
            and color == CYAN
            for message, color in knob_messages
        )

    def test_resolve_flow_profile_reads_indexed_translation_and_wordnet_flags(
        self,
    ) -> None:
        class _CfgStub:
            def get_dict(self, key: str, default: Any = None) -> dict[str, Any]:
                if key == "_ORCHESTRATION_FLOWS":
                    return {
                        "FLOW_FLAGS": {
                            "translate_indexed_queries": False,
                            "expand_indexed_queries_with_synonyms": False,
                            "confidence_evaluation": "llm",
                        }
                    }
                return default if isinstance(default, dict) else {}

            def get_list(self, key: str, default: Any = None) -> list[Any]:
                if key == "_ALLOWED_ORCHESTRATION_FLOWS":
                    return ["FLOW_FLAGS"]
                return default if isinstance(default, list) else []

            def get_str(self, key: str, default: str = "") -> str:
                if key == "_ACTIVE_ORCHESTRATION_FLOW":
                    return "FLOW_FLAGS"
                return default

        class _FlowHost(HostStub):
            def __init__(self) -> None:
                super().__init__(set_vector_ok=True, gate_result=False)
                self.cfg = _CfgStub()

        host = _FlowHost()
        session = StubSession()
        orchestrator = Orchestrator(host)

        profile = orchestrator.orchestratorOverrides.resolve_orchestration_flow_profile(
            session
        )

        assert profile.name == "FLOW_FLAGS"
        assert profile.enable_indexed_query_translation is False
        assert profile.enable_indexed_query_wordnet_expansion is False
        assert profile.confidence_evaluation == "llm"
        session.confidence_evaluation = "off"
        effective = orchestrator.orchestratorOverrides.resolve_effective_flow_profile_for_session(
            session, profile
        )
        assert effective.confidence_evaluation == "off"
        assert profile.confidence_evaluation == "llm"

    @pytest.mark.parametrize(
        ("flow_rerank", "override", "expected"),
        [
            (True, False, False),
            (False, True, True),
            (True, None, True),
            (False, None, False),
        ],
    )
    def test_run_resolves_rerank_without_erasing_fallback_preferences(
        self,
        monkeypatch: pytest.MonkeyPatch,
        flow_rerank: bool,
        override: bool | None,
        expected: bool,
    ) -> None:
        class _CfgStub:
            def get_dict(self, key: str, default: Any = None) -> dict[str, Any]:
                if key == "_ORCHESTRATION_FLOWS":
                    return {
                        "FLOW_ON": {
                            "run_rerank": flow_rerank,
                            "run_low_score_fallback": True,
                            "run_low_recall_rescue": True,
                        }
                    }
                return default if isinstance(default, dict) else {}

            def get_list(self, key: str, default: Any = None) -> list[Any]:
                if key == "_ALLOWED_ORCHESTRATION_FLOWS":
                    return ["FLOW_ON"]
                return default if isinstance(default, list) else []

            def get_str(self, key: str, default: str = "") -> str:
                if key == "_ACTIVE_ORCHESTRATION_FLOW":
                    return "FLOW_ON"
                return default

        class _FlowToggleHost(HostStub):
            def __init__(self) -> None:
                super().__init__(set_vector_ok=True, gate_result=False)
                self.cfg = _CfgStub()
                self.observed_rerank_flag: bool | None = None
                self.observed_low_score_fallback_flag: bool | None = None
                self.observed_rescue_flag: bool | None = None

            def _normalize_query(
                self,
                session: StubSession,
                user_query_original: str,
            ) -> tuple[str, list[str]]:
                _ = user_query_original
                self.calls.append("_normalize_query")
                self.observed_rerank_flag = bool(session.rerank)
                self.observed_low_score_fallback_flag = bool(
                    getattr(session, "enable_low_score_fallback", None)
                )
                self.observed_rescue_flag = bool(
                    getattr(session, "enable_low_recall_rescue", None)
                )
                return "Q2", ["ALT1", "ALT2"]

        host = _FlowToggleHost()
        session = StubSession()
        session.rerank = override
        orchestrator = Orchestrator(host)

        def _fake_run_post_gate_pipeline(
            mySession: StubSession,
            *,
            pipeline_inputs: Any,
        ) -> tuple[str, int]:
            _ = (mySession, pipeline_inputs)
            return "CTX::FLOW", 1

        monkeypatch.setattr(
            orchestrator,
            "_run_post_gate_pipeline",
            _fake_run_post_gate_pipeline,
        )

        context, count = orchestrator.run(session)

        assert (context, count) == ("CTX::FLOW", 1)
        assert host.observed_rerank_flag is expected
        assert host.observed_low_score_fallback_flag is True
        assert host.observed_rescue_flag is True
        assert session.rerank is expected
        assert session.orchestration_step_confidence["Rerank stage"] == (
            "PENDING" if expected else "N/A"
        )
        assert bool(getattr(session, "enable_low_score_fallback", False)) is True
        assert bool(getattr(session, "enable_low_recall_rescue", False)) is True

    def test_run_local_only_skips_web_retrieval_stage(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        session.web_search = False

        orchestrator = Orchestrator(host)

        web_stage_called = False

        def _fake_run_local_docs_stage(
            my_session: StubSession,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            _ = (
                my_session,
                retrieve_mode,
                main_retrieval_query,
                alternate_queries,
                flow_translation_source_query,
                resolved_guardrail,
            )
            return type(
                "_Docs",
                (),
                {
                    "vector_docs": ["v1"],
                    "bm25_docs": ["b1"],
                    "graph_docs": [],
                    "regex_docs": [],
                    "hyde_docs": [],
                    "hyde_enabled": False,
                },
            )()

        def _fake_run_web_retriever(
            my_session: StubSession,
            retrieve_mode: str,
            user_query_original: str,
        ) -> list[Any]:
            nonlocal web_stage_called
            _ = (my_session, retrieve_mode, user_query_original)
            web_stage_called = True
            return ["w1"]

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "run_local_docs_stage",
            _fake_run_local_docs_stage,
        )
        monkeypatch.setattr(
            orchestrator,
            "run_web_retriever",
            _fake_run_web_retriever,
        )

        context, count = orchestrator.run(session)

        assert web_stage_called is False
        assert (context, count) == ("CTX::chosen1,chosen2", 2)

        trace_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]
        assert any(
            "effective stage gates:" in message and "web_mode=local_only" in message
            for message in trace_messages
        )
        assert not any(
            "retrieve web candidates" in message for message in trace_messages
        )
        assert any(
            "web stage skipped " in message and "web_mode=local_only" in message
            for message in trace_messages
        )

    def test_run_routes_through_post_gate_pipeline_seam(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        orchestrator = Orchestrator(host)

        captured: tuple[Any, Any] | None = None

        def _fake_run_post_gate_pipeline(
            mySession: StubSession,
            *,
            pipeline_inputs: Any,
        ) -> tuple[str, int]:
            nonlocal captured
            captured = (mySession, pipeline_inputs)
            return "CTX::PIPE", 9

        monkeypatch.setattr(
            orchestrator,
            "_run_post_gate_pipeline",
            _fake_run_post_gate_pipeline,
        )

        context, count = orchestrator.run(session)

        assert (context, count) == ("CTX::PIPE", 9)
        assert host.calls == [
            "_prepare_session",
            "_normalize_query",
            "_check_gates",
            "_set_vector_store",
        ]
        assert captured is not None
        assert captured[0] is session
        pipeline_inputs = captured[1]
        assert pipeline_inputs.retrieve_mode == "ALL"
        assert pipeline_inputs.main_retrieval_query == "Q2"
        assert pipeline_inputs.alternate_queries == ["ALT1", "ALT2"]
        assert pipeline_inputs.flow_translation_source_query == "Q1"
        assert pipeline_inputs.user_query_original == "USER_ORIG"
        assert bool(getattr(pipeline_inputs.resolved_guardrail, "use_guardrail", False))

    def test_run_routes_through_pre_gate_pipeline_seam(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        orchestrator = Orchestrator(host)

        captured_pre_gate_session: StubSession | None = None
        captured_post_gate_inputs: Any = None

        class _Guardrail:
            def __init__(self) -> None:
                self.main_retrieval_query = "Q2"
                self.secondary_guardrail_query = "Q1"
                self.use_guardrail = True

        class _PipelineInputs:
            def __init__(self) -> None:
                self.retrieve_mode = "ALL"
                self.main_retrieval_query = "Q2"
                self.alternate_queries = ["ALT1"]
                self.flow_translation_source_query = "Q1"
                self.user_query_original = "USER_ORIG"
                self.resolved_guardrail = _Guardrail()

        class _PreGateResult:
            def __init__(self) -> None:
                self.should_abort = False
                self.post_gate_inputs = _PipelineInputs()

        def _fake_run_pre_gate_pipeline(
            mySession: StubSession,
            *,
            flow_profile: Any | None = None,
        ) -> Any:
            nonlocal captured_pre_gate_session
            _ = flow_profile
            captured_pre_gate_session = mySession
            return _PreGateResult()

        def _fake_run_post_gate_pipeline(
            mySession: StubSession,
            *,
            pipeline_inputs: Any,
        ) -> tuple[str, int]:
            nonlocal captured_post_gate_inputs
            _ = mySession
            captured_post_gate_inputs = pipeline_inputs
            return "CTX::POST", 4

        monkeypatch.setattr(
            orchestrator,
            "_run_pre_gate_pipeline",
            _fake_run_pre_gate_pipeline,
        )
        monkeypatch.setattr(
            orchestrator,
            "_run_post_gate_pipeline",
            _fake_run_post_gate_pipeline,
        )

        context, count = orchestrator.run(session)

        assert (context, count) == ("CTX::POST", 4)
        assert captured_pre_gate_session is session
        assert captured_post_gate_inputs is not None
        assert captured_post_gate_inputs.retrieve_mode == "ALL"
        assert captured_post_gate_inputs.main_retrieval_query == "Q2"
        assert host.calls == ["_set_vector_store"]

    def test_run_aborts_when_pre_gate_pipeline_requests_abort(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        orchestrator = Orchestrator(host)

        post_gate_called = False

        class _PreGateAbort:
            def __init__(self) -> None:
                self.should_abort = True
                self.post_gate_inputs = None

        def _fake_run_pre_gate_pipeline(
            mySession: StubSession,
            *,
            flow_profile: Any | None = None,
        ) -> Any:
            _ = mySession
            _ = flow_profile
            return _PreGateAbort()

        def _fake_run_post_gate_pipeline(
            mySession: StubSession,
            *,
            pipeline_inputs: Any,
        ) -> tuple[str, int]:
            nonlocal post_gate_called
            _ = (mySession, pipeline_inputs)
            post_gate_called = True
            return "CTX::UNEXPECTED", 99

        monkeypatch.setattr(
            orchestrator,
            "_run_pre_gate_pipeline",
            _fake_run_pre_gate_pipeline,
        )
        monkeypatch.setattr(
            orchestrator,
            "_run_post_gate_pipeline",
            _fake_run_post_gate_pipeline,
        )

        context, count = orchestrator.run(session)

        assert (context, count) == ("", 0)
        assert post_gate_called is False
        assert host.calls == []

    def test_run_early_exit_when_vector_store_setup_fails(self) -> None:
        host = HostStub(set_vector_ok=False, gate_result=False)
        session = StubSession()

        orchestrator = Orchestrator(host)
        context, count = orchestrator.run(session)

        assert (context, count) == ("", 0)
        assert host.calls == [
            "_prepare_session",
            "_normalize_query",
            "_check_gates",
            "_set_vector_store",
        ]
        assert len(host.perf_logger.calls) == 1

    def test_run_early_exit_when_gate_blocks(self) -> None:
        host = HostStub(set_vector_ok=True, gate_result=True)
        session = StubSession()

        orchestrator = Orchestrator(host)
        context, count = orchestrator.run(session)

        assert (context, count) == ("", 0)
        assert host.calls == [
            "_prepare_session",
            "_normalize_query",
            "_check_gates",
        ]

    def test_run_web_only_skips_local_retrieval_stage(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        session.retrieve_mode = "WEB"

        orchestrator = Orchestrator(host)

        local_stage_called = False

        def _fail_if_local_stage_called(
            my_session: StubSession,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            nonlocal local_stage_called
            _ = (
                my_session,
                retrieve_mode,
                main_retrieval_query,
                alternate_queries,
                flow_translation_source_query,
                resolved_guardrail,
            )
            local_stage_called = True
            raise AssertionError("_run_local_docs_stage should not run in WEB mode")

        def _fake_run_web_retriever(
            my_session: StubSession,
            retrieve_mode: str,
            user_query_original: str,
        ) -> list[Any]:
            _ = (my_session, user_query_original)
            assert retrieve_mode == "WEB"
            return ["w1"]

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "run_local_docs_stage",
            _fail_if_local_stage_called,
        )
        monkeypatch.setattr(
            orchestrator,
            "run_web_retriever",
            _fake_run_web_retriever,
        )

        context, count = orchestrator.run(session)

        assert local_stage_called is False
        assert (context, count) == ("CTX::chosen1,chosen2", 2)

        trace_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]
        gate_trace_calls = [
            call
            for call in host.pretty.calls
            if len(call[0]) >= 3
            and call[0][1] == "Retrieval Orchestration"
            and "effective stage gates:" in str(call[0][2])
        ]
        assert gate_trace_calls
        assert gate_trace_calls[0][1].get("color") == BRIGHT_GREEN
        assert "web_mode=web_only" in str(gate_trace_calls[0][0][2])
        assert not any(
            "retrieve local candidates" in message for message in trace_messages
        )
        assert not any("local docs fetched" in message for message in trace_messages)
        assert not any("idx_stage l=" in message for message in trace_messages)
        assert any("retrieve web candidates" in message for message in trace_messages)

    @pytest.mark.parametrize(
        ("level", "mode", "visible"),
        [
            (0, "le", False),
            (2799, "le", False),
            (2800, "le", True),
            (2800, "is", True),
            (2900, "is", False),
            (2800, "ge", True),
            (2801, "ge", False),
        ],
    )
    def test_trace_respects_orchestration_debug_level(
        self,
        monkeypatch: pytest.MonkeyPatch,
        level: int,
        mode: str,
        visible: bool,
    ) -> None:
        host = HostStub(set_vector_ok=True, gate_result=False)
        session = StubSession()
        session.debug_level = level
        session.debug_mode = mode

        orchestrator = Orchestrator(host)

        def _fake_run_local_docs_stage(
            my_session: StubSession,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            _ = (
                my_session,
                retrieve_mode,
                main_retrieval_query,
                alternate_queries,
                flow_translation_source_query,
                resolved_guardrail,
            )
            return type(
                "_Docs",
                (),
                {
                    "vector_docs": [],
                    "bm25_docs": [],
                    "graph_docs": [],
                    "regex_docs": [],
                    "hyde_docs": [],
                    "hyde_enabled": False,
                },
            )()

        def _fake_run_web_retriever(
            my_session: StubSession,
            retrieve_mode: str,
            user_query_original: str,
        ) -> list[Any]:
            _ = (my_session, retrieve_mode, user_query_original)
            return []

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "run_local_docs_stage",
            _fake_run_local_docs_stage,
        )
        monkeypatch.setattr(
            orchestrator,
            "run_web_retriever",
            _fake_run_web_retriever,
        )

        orchestrator.run(session)

        trace_msgs = [
            call[0][2]
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]
        assert (
            any(
                len(call[0]) >= 2
                and call[0][0] == "I"
                and call[0][1] == "Retrieval Orchestration"
                for call in host.pretty.calls
            )
            is visible
        )
        if not visible:
            assert trace_msgs == []
            return
        assert any("start retrieval turn" in msg for msg in trace_msgs)
        assert any("prepare session context" in msg for msg in trace_msgs)
        assert any("normalize user query" in msg for msg in trace_msgs)
        assert any("retrieve local candidates" in msg for msg in trace_msgs)
        assert any("retrieval completed" in msg for msg in trace_msgs)
        local_candidate_messages = [
            msg for msg in trace_msgs if "retrieve local candidates" in msg
        ]
        assert local_candidate_messages
        assert all("mode=ALL" in msg for msg in local_candidate_messages)
        assert all(
            "main_retrieval_query=" not in msg for msg in local_candidate_messages
        )
        assert all("query:" not in msg for msg in local_candidate_messages)

    def test_run_emits_query_rewrite_status_before_gate_checks(self) -> None:
        host = HostStub(set_vector_ok=True, gate_result=True)
        host._shared = type(
            "_Shared",
            (),
            {"lang_name_to_code": {"english": "en", "german": "de"}},
        )()

        session = StubSession()
        session.user_language = "german"  # type: ignore[attr-defined]
        session.current_query_lang = "german"  # type: ignore[attr-defined]
        session.rewrite_language = "english"  # type: ignore[attr-defined]
        session.retrieval_language = "english"  # type: ignore[attr-defined]
        session.history_rewrite_output_query = "what do hedgehogs eat"  # type: ignore[attr-defined]
        session.final_retrieval_query = "what do hedgehogs eat"  # type: ignore[attr-defined]
        session.history_rewrite_input_query = "what eat hedgehogs"  # type: ignore[attr-defined]

        orchestrator = Orchestrator(host)

        _ = orchestrator.run(session)

        info_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][0] == "I" and call[0][1] == "QueryRewrite"
        ]
        assert any(
            "query rewrite flow:" in msg
            and "\nflow_translation_source_query='what eat hedgehogs'" in msg
            and "\nhistory_rewrite_output_query='what do hedgehogs eat'" in msg
            and "\nfinal_retrieval_query='what do hedgehogs eat'" in msg
            and "\nalternate_count=2" in msg
            for msg in info_messages
        )
        assert any(
            "query rewrite flow:" in str(args[2])
            and args[1] == "QueryRewrite"
            and kwargs.get("color") == BROWN
            for args, kwargs in host.pretty.calls
            if len(args) >= 3
        )

    @pytest.mark.parametrize(
        "level,mode,visible",
        [
            (0, "is", False),
            (2800, "is", False),
            (2900, "is", True),
            (3000, "le", True),
            (3000, "ge", False),
        ],
    )
    def test_blocked_rewrite_reports_reason_without_fake_query(
        self,
        level: int,
        mode: str,
        visible: bool,
    ) -> None:
        host = HostStub()
        host.cfg = SimpleNamespace(
            get_dict=MagicMock(return_value={"mode": "salient_fallback"})
        )
        host._prepare_session = MagicMock(return_value="are they mammals")
        host._detect_raw_query_language = MagicMock(return_value="english")

        def reject(session: Any, query: str) -> str:
            session.rewrite_was_underspecified = True
            session.rewrite_underspecified_reason = "no grounded referent"
            return query

        host._resolve_referents = MagicMock(side_effect=reject)
        host._normalize_query = MagicMock()
        session = StubSession()
        session.query = "are they mammals"
        session.enable_keyword_action_splitter = True
        session.debug_level = level
        session.debug_mode = mode

        plan = Orchestrator(host)._normalize_user_query(session)

        assert plan.final_query == ""
        host._normalize_query.assert_not_called()
        logs = [
            (args, kwargs)
            for args, kwargs in host.pretty.calls
            if len(args) >= 3 and "query rewrite flow:" in str(args[2])
        ]
        assert bool(logs) is visible
        if visible:
            args, kwargs = logs[0]
            assert args[:2] == ("I", "QueryRewrite")
            assert kwargs["color"] == BROWN
            assert "blocked" in args[2]
            assert "original='are they mammals'" in args[2]
            assert "reason=no grounded referent" in args[2]
            assert "final=(unavailable)" in args[2]
            assert "final_retrieval_query=''" not in args[2]
        assert not any(
            args[1] == "Retrieval Orchestration"
            and "normalized query final=''" in str(args[2])
            for args, _ in host.pretty.calls
            if len(args) >= 3
        )


def test_query_planning_debug_runs_before_an_aborted_retrieval(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    orchestrator = Orchestrator(HostStub())
    session = Session()
    session.pretty = MagicMock()
    session.debug_level = 3320
    session.debug_mode = "is"
    profile = SimpleNamespace(enable_rerank=True)
    monkeypatch.setattr(
        orchestrator, "_prepare_session_flow_profile", MagicMock(return_value=profile)
    )

    def fail_planning(current: Session) -> RetrievalPlan:
        current.user_query_original = "question"
        current.keyword_action_status = "failed"
        return RetrievalPlan("question", "", [], "ALL", "", "")

    monkeypatch.setattr(orchestrator, "_normalize_user_query", fail_planning)
    result = orchestrator._run_pre_gate_pipeline(session, flow_profile=profile)

    assert result.should_abort
    messages = [
        call.args[2]
        for call in session.pretty.write.call_args_list
        if call.args[1] == "Session (query planning)"
    ]
    assert "user_query_original = 'question'" in messages
    assert "keyword_action_status = 'failed'" in messages


class TestLocalRetrievalOrchestration:
    def test_local_retrieval_emits_session_debug_checkpoint(self) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = Session()
        session.pretty = MagicMock()
        session.debug_level = 3320
        session.debug_mode = "is"
        session.retriever_k = 5

        Orchestrator(host).run_local_retrievers(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="question",
            alternate_queries=[],
            flow_translation_source_query="question",
        )

        messages = [
            call.args[2]
            for call in session.pretty.write.call_args_list
            if call.args[1] == "Session (local retrieval)"
        ]
        assert "retrieval_queries_used = ['question']" in messages
        assert any(
            message.startswith("original_language_retrieval_leg_reason = ")
            for message in messages
        )
        assert not any("<not found>" in message for message in messages)

    @pytest.mark.parametrize(
        ("flow_flag", "docs_field"),
        [
            ("flow_enable_vector_retriever", "vector_docs"),
            ("flow_enable_bm25_retriever", "bm25_docs"),
            ("flow_enable_graph_retriever", "graph_docs"),
            ("flow_enable_regex_retriever", "regex_docs"),
        ],
    )
    def test_disabled_flow_retriever_contributes_no_docs(
        self,
        flow_flag: str,
        docs_field: str,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)
        setattr(orchestrator.localRetrievalPipeline, flow_flag, False)

        local_docs = orchestrator.localRetrievalPipeline.run_local_docs_stage(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="question",
            alternate_queries=[],
            flow_translation_source_query="question",
            resolved_guardrail=GuardrailInputs("question", "", False),
        )

        assert getattr(local_docs, docs_field) == []

    def test_all_flow_retrievers_disabled_returns_no_results_without_answer_generation(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        from Chat.Chatter import Chatter

        monkeypatch.setenv("WEB_SEARCH_MODE", "0")
        host = LocalHostStub(use_guardrail=False)
        orchestrator = Orchestrator(host)
        for flow_flag in (
            "flow_enable_vector_retriever",
            "flow_enable_bm25_retriever",
            "flow_enable_graph_retriever",
            "flow_enable_regex_retriever",
        ):
            setattr(orchestrator.localRetrievalPipeline, flow_flag, False)

        class _NoPathsRag:
            @staticmethod
            def parse_chat_command(_query: str) -> tuple[str, str]:
                return "", ""

            def retrieve(self, _session: Any) -> tuple[str, int]:
                local_docs = orchestrator.localRetrievalPipeline.run_local_docs_stage(
                    LocalSessionStub(),
                    retrieve_mode="ALL",
                    main_retrieval_query="question",
                    alternate_queries=[],
                    flow_translation_source_query="question",
                    resolved_guardrail=GuardrailInputs("question", "", False),
                )
                assert local_docs.vector_docs == []
                assert local_docs.bm25_docs == []
                assert local_docs.graph_docs == []
                assert local_docs.regex_docs == []
                return "", 0

        chatter = MagicMock()
        chatter.is_streaming = False
        chatter.rag = _NoPathsRag()
        chatter.prompt = "{context}\n{input}"

        def get_str(key: str, *_args: Any) -> str:
            return "RAGChat" if key == "_FRIENDLY_NAME" else ""

        def get(key: str, default: Any = None) -> Any:
            return 120 if key == "TERMINAL_LINE_SIZE" else default

        chatter.cfg = SimpleNamespace(get_str=get_str, get=get)
        chatter.pretty.write = MagicMock()
        chatter.print_llm_answer = MagicMock()
        chatter.confidence_logger.flush_turn_csv = MagicMock()
        chatter.llmCaller.call_llm = MagicMock()
        chatter._build_query_notice.return_value = ""

        def handle_no_results(*args: Any) -> Any:
            return Chatter._handle_no_results(chatter, *args)

        chatter._handle_no_results.side_effect = handle_no_results
        session = SimpleNamespace(
            query="question",
            retrieve_mode="ALL",
            retriever_k=5,
            max_output_tokens=128,
            temperature=0.1,
            top_k=20,
            top_p=0.9,
            clarification_response=None,
            debug_level=0,
            debug_mode="ge",
        )

        success, response = Chatter.run(chatter, session, is_streaming=False)

        assert success is True
        assert response is not None
        assert "context is empty" in response
        chatter.llmCaller.call_llm.assert_not_called()

    def test_run_local_retrievers_stores_guardrail_counts_when_active(self) -> None:
        host = LocalHostStub(use_guardrail=True)
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="BM25",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1", "b2"]
        assert graph_docs == []
        assert regex_docs == []
        assert host.last_run_indexed_args == (
            "Q2",
            True,
            {"FileName": "A.txt", "Language": "en"},
        )
        assert host.indexed_stage_labels == [["BM25"]]
        assert host.last_store_args == (2, 3)
        assert session.guardrail_retrieval_hit_count == 2
        assert session.main_retrieval_hit_count == 3

    def test_run_local_retrievers_skips_guardrail_store_when_inactive(self) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="BM25",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q2",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1"]
        assert graph_docs == []
        assert regex_docs == []
        assert host.last_run_indexed_args == (
            "Q2",
            False,
            {"FileName": "A.txt", "Language": "en"},
        )
        assert host.indexed_stage_labels == [["BM25"]]
        assert host.last_store_args is None
        assert session.guardrail_retrieval_hit_count is None
        assert session.main_retrieval_hit_count is None

    def test_run_local_retrievers_splits_indexed_stages(self) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q2",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1"]
        assert graph_docs == ["g1"]
        assert regex_docs == ["r1"]
        assert host.indexed_stage_labels == [["BM25"], ["Graph"], ["Regex"]]
        assert host.run_indexed_file_filters == [
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "en"},
        ]

    def test_local_pipeline_exposes_fresh_rerank_queries_per_orchestrator(self) -> None:
        first = Orchestrator(LocalHostStub(use_guardrail=False))
        second = Orchestrator(LocalHostStub(use_guardrail=False))

        for query in ("first query", "second query"):
            first.run_local_retrievers(
                LocalSessionStub(),
                retrieve_mode="ALL",
                main_retrieval_query=query,
                alternate_queries=[],
                flow_translation_source_query=query,
            )
            assert first.rerank_language_queries == [{"language": "en", "query": query}]
            assert second.rerank_language_queries == []

    def test_run_local_retrievers_routes_calls_through_stage_seams(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        bm25_stage_labels_seen: list[list[str]] = []
        graph_regex_stage_labels_seen: list[list[str]] = []
        iteration_groups: list[list[IndexedStageIteration]] = []

        original_indexed_stage_group = (
            orchestrator.indexedStageDispatcher.run_stage_group
        )

        def _wrapped_indexed_stage_group(
            mySession: LocalSessionStub,
            *,
            stage_iterations: list[IndexedStageIteration],
            specs: list[tuple[str, bool, float, Any, int, Any]],
            use_guardrail: bool,
            dispatch_per_spec: bool,
            suppress_dispatch_trace: bool,
        ) -> tuple[dict[str, list[Any]], int, int]:
            _ = (mySession, stage_iterations, use_guardrail)
            iteration_groups.append(stage_iterations)
            labels = [spec[0] for spec in specs]
            if dispatch_per_spec:
                graph_regex_stage_labels_seen.append(labels)
            else:
                bm25_stage_labels_seen.append(labels)
            return original_indexed_stage_group(
                mySession,
                stage_iterations=stage_iterations,
                specs=specs,
                use_guardrail=use_guardrail,
                dispatch_per_spec=dispatch_per_spec,
                suppress_dispatch_trace=suppress_dispatch_trace,
            )

        monkeypatch.setattr(
            orchestrator.indexedStageDispatcher,
            "run_stage_group",
            _wrapped_indexed_stage_group,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q2",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1"]
        assert graph_docs == ["g1"]
        assert regex_docs == ["r1"]
        assert bm25_stage_labels_seen == [["BM25"]]
        assert graph_regex_stage_labels_seen == [["Graph", "Regex"]]
        assert iteration_groups[0] is iteration_groups[1]

    def test_run_local_retrievers_bm25_stage_uses_shared_indexed_plan(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(use_guardrail=True)
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        def _fake_indexed_stage_iterations(
            mySession: LocalSessionStub,
            *,
            file_filter: dict[str, Any] | None,
            main_retrieval_query: str,
            secondary_guardrail_query: str,
        ) -> list[IndexedStageIteration]:
            _ = (
                mySession,
                file_filter,
                main_retrieval_query,
                secondary_guardrail_query,
            )
            return [
                IndexedStageIteration(
                    None,
                    {"FileName": "B.txt"},
                    "Q2|indexed",
                    "Q1|indexed",
                )
            ]

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "indexed_stage_iterations",
            _fake_indexed_stage_iterations,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="BM25",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1", "b2"]
        assert graph_docs == []
        assert regex_docs == []
        assert host.indexed_stage_labels == [["BM25"]]
        assert host.run_indexed_file_filters == [{"FileName": "B.txt"}]
        assert host.run_indexed_primary_queries == ["Q2|indexed"]
        assert host.run_indexed_guardrail_queries == ["Q1|indexed"]

    def test_run_local_retrievers_routes_through_indexed_stage_seam(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=True,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        captured_args: tuple[Any, ...] | None = None

        class _IndexedResult:
            def __init__(self) -> None:
                self.bm25_docs = ["bX"]
                self.graph_docs = ["gX"]
                self.regex_docs = ["rX"]
                self.guardrail_retrieval_hit_count = 4
                self.main_retrieval_hit_count = 7

        def _fake_run_indexed_retrieval_stages(
            mySession: LocalSessionStub,
            *,
            indexed_specs: list[tuple[str, bool, float, Any, int, Any]],
            main_retrieval_query: str,
            secondary_guardrail_query: str,
            use_guardrail: bool,
            file_filter: dict[str, Any] | None,
        ) -> Any:
            nonlocal captured_args
            captured_args = (
                mySession,
                [spec[0] for spec in indexed_specs],
                main_retrieval_query,
                secondary_guardrail_query,
                use_guardrail,
                file_filter,
            )
            return _IndexedResult()

        monkeypatch.setattr(
            orchestrator.indexedRetrievalExecutor,
            "_run_indexed_retrieval_stages",
            _fake_run_indexed_retrieval_stages,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["bX"]
        assert graph_docs == ["gX"]
        assert regex_docs == ["rX"]
        assert captured_args is not None
        assert captured_args[0] is session
        assert captured_args[1] == ["BM25", "Graph", "Regex"]
        assert captured_args[2] == "Q2"
        assert captured_args[3] == "Q1"
        assert captured_args[4] is True
        assert captured_args[5] == {"FileName": "A.txt"}
        assert host.last_store_args == (4, 7)

    def test_run_local_retrievers_routes_through_vector_stage_seam(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=True,
            mode_flags=(True, True, False, False),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        captured_vector_args: tuple[Any, ...] | None = None

        class _VectorResult:
            def __init__(self) -> None:
                self.vector_docs = ["vX"]
                self.guardrail_retrieval_hit_count = 2
                self.main_retrieval_hit_count = 5

        class _IndexedResult:
            def __init__(self) -> None:
                self.bm25_docs = ["bX"]
                self.graph_docs: list[Any] = []
                self.regex_docs: list[Any] = []
                self.guardrail_retrieval_hit_count = 3
                self.main_retrieval_hit_count = 4

        def _fake_run_vector_stage(
            mySession: LocalSessionStub,
            *,
            vector_enabled: bool,
            main_retrieval_query: str,
            secondary_guardrail_query: str,
            use_guardrail: bool,
            alternate_queries: list[str],
        ) -> Any:
            nonlocal captured_vector_args
            captured_vector_args = (
                mySession,
                vector_enabled,
                main_retrieval_query,
                secondary_guardrail_query,
                use_guardrail,
                list(alternate_queries),
            )
            return _VectorResult()

        def _fake_run_indexed_retrieval_stages(
            mySession: LocalSessionStub,
            *,
            indexed_specs: list[tuple[str, bool, float, Any, int, Any]],
            main_retrieval_query: str,
            secondary_guardrail_query: str,
            use_guardrail: bool,
            file_filter: dict[str, Any] | None,
        ) -> Any:
            _ = (
                mySession,
                indexed_specs,
                main_retrieval_query,
                secondary_guardrail_query,
                use_guardrail,
                file_filter,
            )
            return _IndexedResult()

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "_run_vector_stage",
            _fake_run_vector_stage,
        )
        monkeypatch.setattr(
            orchestrator.indexedRetrievalExecutor,
            "_run_indexed_retrieval_stages",
            _fake_run_indexed_retrieval_stages,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=["ALT1"],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == ["vX"]
        assert bm25_docs == ["bX"]
        assert graph_docs == []
        assert regex_docs == []
        assert captured_vector_args is not None
        assert captured_vector_args[0] is session
        assert captured_vector_args[1] is True
        assert captured_vector_args[2] == "Q2"
        assert captured_vector_args[3] == "Q1"
        assert captured_vector_args[4] is True
        assert captured_vector_args[5] == ["ALT1"]
        assert host.last_store_args == (5, 9)

    def test_run_local_retrievers_routes_through_local_stage_seam(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=True,
            mode_flags=(True, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        captured_local_stage_inputs: Any = None

        class _LocalInputs:
            def __init__(self) -> None:
                self.vector_enabled = True
                self.bm25_enabled = True
                self.graph_enabled = True
                self.regex_enabled = True
                self.main_retrieval_query = "Q2"
                self.secondary_guardrail_query = "Q1"
                self.use_guardrail = True
                self.alternate_queries = ["ALT1", "ALT2"]
                self.file_filter = {"FileName": "A.txt"}

        class LocalStageResult:
            def __init__(self) -> None:
                self.local_docs = type(
                    "_Docs",
                    (),
                    {
                        "vector_docs": ["vZ"],
                        "bm25_docs": ["bZ"],
                        "graph_docs": ["gZ"],
                        "regex_docs": ["rZ"],
                    },
                )()
                self.guardrail_retrieval_hit_count = 6
                self.main_retrieval_hit_count = 8

        def _fake_resolve_local_stage_inputs(
            mySession: LocalSessionStub,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            _ = (
                mySession,
                retrieve_mode,
                main_retrieval_query,
                alternate_queries,
                flow_translation_source_query,
                resolved_guardrail,
            )
            return _LocalInputs()

        def _fake_run_local_retrieval_stages(
            mySession: LocalSessionStub,
            *,
            local_inputs: Any,
        ) -> Any:
            nonlocal captured_local_stage_inputs
            _ = mySession
            captured_local_stage_inputs = local_inputs
            return LocalStageResult()

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "_resolve_local_stage_inputs",
            _fake_resolve_local_stage_inputs,
        )
        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "_run_local_retrieval_stages",
            _fake_run_local_retrieval_stages,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=["ALT1", "ALT2"],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == ["vZ"]
        assert bm25_docs == ["bZ"]
        assert graph_docs == ["gZ"]
        assert regex_docs == ["rZ"]
        assert captured_local_stage_inputs is not None
        assert captured_local_stage_inputs.vector_enabled is True
        assert captured_local_stage_inputs.bm25_enabled is True
        assert captured_local_stage_inputs.graph_enabled is True
        assert captured_local_stage_inputs.regex_enabled is True
        assert captured_local_stage_inputs.main_retrieval_query == "Q2"
        assert captured_local_stage_inputs.secondary_guardrail_query == "Q1"
        assert captured_local_stage_inputs.use_guardrail is True
        assert captured_local_stage_inputs.alternate_queries == ["ALT1", "ALT2"]
        assert captured_local_stage_inputs.file_filter == {"FileName": "A.txt"}
        assert host.last_store_args == (6, 8)

    def test_run_local_retrievers_delegates_to_local_docs_stage(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        captured_args: tuple[Any, ...] | None = None

        class _Docs:
            def __init__(self) -> None:
                self.vector_docs = ["vD"]
                self.bm25_docs = ["bD"]
                self.graph_docs = ["gD"]
                self.regex_docs = ["rD"]

        def _fake_run_local_docs_stage(
            mySession: LocalSessionStub,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            nonlocal captured_args
            captured_args = (
                mySession,
                retrieve_mode,
                main_retrieval_query,
                list(alternate_queries),
                flow_translation_source_query,
                resolved_guardrail,
            )
            return _Docs()

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "run_local_docs_stage",
            _fake_run_local_docs_stage,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=["ALT1"],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == ["vD"]
        assert bm25_docs == ["bD"]
        assert graph_docs == ["gD"]
        assert regex_docs == ["rD"]
        assert captured_args is not None
        assert captured_args[0] is session
        assert captured_args[1] == "ALL"
        assert captured_args[2] == "Q2"
        assert captured_args[3] == ["ALT1"]
        assert captured_args[4] == "Q1"
        assert captured_args[5] is None

    def test_run_local_docs_stage_routes_guardrail_persistence_via_helper(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(use_guardrail=True)
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        captured_guardrail_store: tuple[Any, bool, int, int] | None = None

        class _LocalInputs:
            def __init__(self) -> None:
                self.vector_enabled = True
                self.bm25_enabled = True
                self.graph_enabled = True
                self.regex_enabled = True
                self.main_retrieval_query = "Q2"
                self.secondary_guardrail_query = "Q1"
                self.use_guardrail = True
                self.alternate_queries = []
                self.file_filter = {"FileName": "A.txt"}

        class LocalStageResult:
            def __init__(self) -> None:
                self.local_docs = type(
                    "_Docs",
                    (),
                    {
                        "vector_docs": ["vY"],
                        "bm25_docs": ["bY"],
                        "graph_docs": ["gY"],
                        "regex_docs": ["rY"],
                    },
                )()
                self.guardrail_retrieval_hit_count = 11
                self.main_retrieval_hit_count = 13

        def _fake_resolve_local_stage_inputs(
            mySession: LocalSessionStub,
            *,
            retrieve_mode: str,
            main_retrieval_query: str,
            alternate_queries: list[str],
            flow_translation_source_query: str,
            resolved_guardrail: Any | None,
        ) -> Any:
            _ = (
                mySession,
                retrieve_mode,
                main_retrieval_query,
                alternate_queries,
                flow_translation_source_query,
                resolved_guardrail,
            )
            return _LocalInputs()

        def _fake_run_local_retrieval_stages(
            mySession: LocalSessionStub,
            *,
            local_inputs: Any,
        ) -> Any:
            _ = (mySession, local_inputs)
            return LocalStageResult()

        def _fake_store_guardrail_topk_if_enabled(
            mySession: LocalSessionStub,
            *,
            use_guardrail: bool,
            guardrail_retrieval_hit_count: int,
            main_retrieval_hit_count: int,
        ) -> None:
            nonlocal captured_guardrail_store
            captured_guardrail_store = (
                mySession,
                use_guardrail,
                guardrail_retrieval_hit_count,
                main_retrieval_hit_count,
            )

        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "_resolve_local_stage_inputs",
            _fake_resolve_local_stage_inputs,
        )
        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "_run_local_retrieval_stages",
            _fake_run_local_retrieval_stages,
        )
        monkeypatch.setattr(
            orchestrator.localRetrievalPipeline,
            "_store_guardrail_hit_counts_if_enabled",
            _fake_store_guardrail_topk_if_enabled,
        )

        local_docs = orchestrator.localRetrievalPipeline.run_local_docs_stage(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="Q2",
            alternate_queries=[],
            flow_translation_source_query="Q1",
            resolved_guardrail=None,
        )

        assert local_docs.vector_docs == ["vY"]
        assert local_docs.bm25_docs == ["bY"]
        assert local_docs.graph_docs == ["gY"]
        assert local_docs.regex_docs == ["rY"]
        assert captured_guardrail_store is not None
        assert captured_guardrail_store[0] is session
        assert captured_guardrail_store[1] is True
        assert captured_guardrail_store[2] == 11
        assert captured_guardrail_store[3] == 13

    def test_run_local_retrievers_graph_regex_stage_iterates_filters(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        def _fake_indexed_stage_filters(
            mySession: LocalSessionStub,
            file_filter: dict[str, Any] | None,
        ) -> list[dict[str, Any] | None]:
            _ = (mySession, file_filter)
            return [
                {"FileName": "A.txt"},
                {"FileName": "B.txt"},
            ]

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_indexed_stage_filters",
            _fake_indexed_stage_filters,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q2",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1", "b1"]
        assert graph_docs == ["g1", "g1"]
        assert regex_docs == ["r1", "r1"]
        assert host.indexed_stage_labels == [
            ["BM25"],
            ["BM25"],
            ["Graph"],
            ["Regex"],
            ["Graph"],
            ["Regex"],
        ]
        assert host.run_indexed_file_filters == [
            {"FileName": "A.txt"},
            {"FileName": "B.txt"},
            {"FileName": "A.txt"},
            {"FileName": "A.txt"},
            {"FileName": "B.txt"},
            {"FileName": "B.txt"},
        ]

    def test_run_local_retrievers_graph_regex_stage_uses_language_bucket_planner(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        def _fake_plan_indexed_language_buckets(
            mySession: LocalSessionStub,
            file_filter: dict[str, Any] | None,
        ) -> list[str | None]:
            _ = (mySession, file_filter)
            return ["en", "de"]

        def _fake_build_indexed_stage_filter(
            base_file_filter: dict[str, Any] | None,
            language_bucket: str | None,
        ) -> dict[str, Any] | None:
            staged_filter = dict(base_file_filter or {})
            if language_bucket is not None:
                staged_filter["Language"] = language_bucket
            return staged_filter or None

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_plan_indexed_language_buckets",
            _fake_plan_indexed_language_buckets,
        )
        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "build_indexed_stage_filter",
            _fake_build_indexed_stage_filter,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q2",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1", "b1"]
        assert graph_docs == ["g1", "g1"]
        assert regex_docs == ["r1", "r1"]
        assert host.indexed_stage_labels == [
            ["BM25"],
            ["BM25"],
            ["Graph"],
            ["Regex"],
            ["Graph"],
            ["Regex"],
        ]
        assert host.run_indexed_file_filters == [
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "de"},
        ]

    def test_indexed_stage_iterations_plans_filters_and_shaped_queries(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)
        orchestrator.indexedStageState.alternate_queries = ["ALT1", "ALT2"]

        stage_filters = [
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "en"},
        ]

        def _fake_indexed_stage_filters(
            mySession: LocalSessionStub,
            file_filter: dict[str, Any] | None,
        ) -> list[dict[str, Any] | None]:
            _ = (mySession, file_filter)
            return list(stage_filters)

        def _fake_shape_indexed_stage_queries(
            mySession: LocalSessionStub,
            *,
            language_bucket: str | None,
            main_retrieval_query: str,
            secondary_guardrail_query: str,
        ) -> tuple[str, str]:
            _ = mySession
            suffix = language_bucket or "none"
            return (
                f"{main_retrieval_query}|{suffix}",
                f"{secondary_guardrail_query}|{suffix}",
            )

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_indexed_stage_filters",
            _fake_indexed_stage_filters,
        )
        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_shape_indexed_stage_queries",
            _fake_shape_indexed_stage_queries,
        )

        iterations = orchestrator.indexedRetrievalPlanner.indexed_stage_iterations(
            session,
            file_filter={"FileName": "A.txt"},
            main_retrieval_query="Q2",
            secondary_guardrail_query="Q1",
        )

        assert [it.language_bucket for it in iterations] == [
            "de",
            "de",
            "de",
            "en",
            "en",
            "en",
        ]
        assert [it.file_filter for it in iterations] == [
            stage_filters[0],
            stage_filters[0],
            stage_filters[0],
            stage_filters[1],
            stage_filters[1],
            stage_filters[1],
        ]
        assert [it.main_retrieval_query for it in iterations] == [
            "Q2|de",
            "ALT1|de",
            "ALT2|de",
            "Q2|en",
            "ALT1|en",
            "ALT2|en",
        ]
        assert [it.secondary_guardrail_query for it in iterations] == [
            "Q1|de",
            "",
            "",
            "Q1|en",
            "",
            "",
        ]
        status_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3
            and call[0][1] == "Retrieval Orchestration"
            and "idx_stage flow=" in str(call[0][2])
        ]
        assert len(status_messages) == 2
        assert "flow=N/A language=de" in status_messages[0]
        assert (
            "main_retrieval_query source=REWRITTEN_QUERY lang=en->de"
            in status_messages[0]
        )
        assert (
            "secondary_guardrail_query source=TRANSLATED_QUERY lang=en->de"
            in status_messages[0]
        )
        assert "original='Q1'" in status_messages[0]
        assert "staged='Q1|de'" in status_messages[0]
        assert "alternative_query='ALT1'" in status_messages[0]
        assert "stage_alternative_query='ALT1|de'" in status_messages[0]
        assert "alternative_query='ALT2'" in status_messages[0]
        assert "stage_alternative_query='ALT2|de'" in status_messages[0]
        assert "alternative_query='ALT1'" in status_messages[1]
        assert "stage_alternative_query='ALT1|en'" in status_messages[1]

    def test_indexed_stage_status_identifies_flow_disabled_guardrail(self) -> None:
        host = LocalHostStub(use_guardrail=False)
        orchestrator = Orchestrator(host)

        orchestrator.orchestratorMessages.write_indexed_stage_query_status(
            mySession=LocalSessionStub(),
            flow_name="NATIVE_ALL",
            target_language="de",
            main_retrieval_query_source="REWRITTEN_QUERY",
            primary_source_language="en",
            was_translated=True,
            main_retrieval_query="describe the device",
            stage_primary_query="Gerät beschreiben",
            secondary_guardrail_query_source="TRANSLATED_QUERY",
            guardrail_source_language="en",
            secondary_guardrail_query="",
            stage_guardrail_query="",
            guardrail_disabled_reason="disabled_by_flow",
            indexed_shaping_enabled=True,
        )

        message = next(
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3
            and call[0][1] == "Retrieval Orchestration"
            and "idx_stage flow=" in str(call[0][2])
        )
        assert "flow=NATIVE_ALL language=de" in message
        assert (
            "secondary_guardrail_query source=TRANSLATED_QUERY lang=en->de" in message
        )
        assert (
            "value=N/A (disabled by flow NATIVE_ALL: guardrail leg is off)" in message
        )

    def test_run_local_retrievers_graph_regex_stage_shapes_queries_per_language(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=True,
            mode_flags=(False, True, True, True),
        )
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        def _fake_plan_indexed_language_buckets(
            mySession: LocalSessionStub,
            file_filter: dict[str, Any] | None,
        ) -> list[str | None]:
            _ = (mySession, file_filter)
            return ["en", "de"]

        def _fake_shape_indexed_stage_queries(
            mySession: LocalSessionStub,
            *,
            language_bucket: str | None,
            main_retrieval_query: str,
            secondary_guardrail_query: str,
        ) -> tuple[str, str]:
            _ = mySession
            suffix = language_bucket or "none"
            return (
                f"{main_retrieval_query}|{suffix}",
                f"{secondary_guardrail_query}|{suffix}",
            )

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_plan_indexed_language_buckets",
            _fake_plan_indexed_language_buckets,
        )
        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_shape_indexed_stage_queries",
            _fake_shape_indexed_stage_queries,
        )

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1", "b2", "b1", "b2"]
        assert graph_docs == ["g1", "g1"]
        assert regex_docs == ["r1", "r1"]
        assert host.indexed_stage_labels == [
            ["BM25"],
            ["BM25"],
            ["Graph"],
            ["Regex"],
            ["Graph"],
            ["Regex"],
        ]
        assert host.run_indexed_file_filters == [
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "de"},
        ]
        assert host.run_indexed_primary_queries == [
            "Q2|en",
            "Q2|de",
            "Q2|en",
            "Q2|en",
            "Q2|de",
            "Q2|de",
        ]
        assert host.run_indexed_guardrail_queries == [
            "Q1|en",
            "Q1|de",
            "Q1|en",
            "Q1|en",
            "Q1|de",
            "Q1|de",
        ]
        assert session.retrieval_queries_used == [
            "Q2|en",
            "Q1|en",
            "Q2|de",
            "Q1|de",
        ]

    def test_query_dispatch_trace_includes_language_bucket(self) -> None:
        host = LocalHostStub(
            use_guardrail=True,
            mode_flags=(False, True, True, True),
        )
        host.collection = _LocalCollectionStub(  # type: ignore[attr-defined]
            [{"Language": "en"}, {"Language": "de"}]
        )
        session = LocalSessionStub()
        session.debug_level = 2800
        session.current_query_lang = "german"
        session.user_language = "german"
        session.retrieval_language = "english"

        orchestrator = Orchestrator(host)
        _ = orchestrator.run_local_retrievers(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="Q2",
            alternate_queries=[],
            flow_translation_source_query="Q1",
        )

        trace_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]

        assert any(
            "retrievers='BM25/Graph/Regex'" in message
            and "language: de" in message
            and "query: 'Q2'" in message
            and "secondary_guardrail_query='Q1'" in message
            for message in trace_messages
        )
        assert any(
            "retrievers='BM25/Graph/Regex'" in message
            and "language: en" in message
            and "query: 'Q2'" in message
            and "secondary_guardrail_query='Q1'" in message
            for message in trace_messages
        )

    def test_vector_dispatch_trace_omits_language_field(self) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(True, False, False, False),
        )
        session = LocalSessionStub()
        session.debug_level = 2800
        session.current_query_lang = "german"
        session.user_language = "german"
        session.retrieval_language = "english"

        orchestrator = Orchestrator(host)
        _ = orchestrator.run_local_retrievers(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="Q2",
            alternate_queries=["ALT1", "ALT2"],
            flow_translation_source_query="Q1",
        )

        trace_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]
        multiquery_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "MultiQuery"
        ]

        assert any(
            "retriever: Vector" in message
            and "dispatch query" in message
            and "query: 'Q2'" in message
            and "language:" not in message
            for message in trace_messages
        )
        assert any(
            "query language flow: user=de current=de rewrite=unknown retrieval=en"
            in message
            for message in trace_messages
        )
        assert any(
            "2 Alternate queries for vector retrieval (executed):" in message
            and "\n1: 'ALT1'" in message
            and "\n2: 'ALT2'" in message
            for message in multiquery_messages
        )
        assert session.retrieval_queries_used == ["Q2", "ALT1", "ALT2"]

    def test_shape_indexed_stage_queries_translates_non_english_with_argos(
        self,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        host._translation_backend = "argos"  # type: ignore[attr-defined]
        shared = _LocalTranslatingSharedStub()
        host._shared = shared  # type: ignore[attr-defined]
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        stage_primary_query, stage_guardrail_query = (
            orchestrator.indexedRetrievalPlanner._shape_indexed_stage_queries(
                session,
                language_bucket="de",
                main_retrieval_query="Q2",
                secondary_guardrail_query="Q1",
            )
        )

        assert stage_primary_query == "Q2|de"
        assert stage_guardrail_query == "Q1|de"
        assert shared.calls == [
            ("Q2", "de", "en"),
            ("Q1", "de", "en"),
        ]

    def test_shape_indexed_stage_queries_does_not_log_incomplete_query_set(
        self,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        host._translation_backend = "argos"  # type: ignore[attr-defined]
        shared = _LocalTranslatingSharedStub()
        host._shared = shared  # type: ignore[attr-defined]
        session = LocalSessionStub()
        session.debug_level = 0
        orchestrator = Orchestrator(host)

        stage_primary_query, stage_guardrail_query = (
            orchestrator.indexedRetrievalPlanner._shape_indexed_stage_queries(
                session,
                language_bucket="de",
                main_retrieval_query="Q2",
                secondary_guardrail_query="Q1",
            )
        )

        assert stage_primary_query == "Q2|de"
        assert stage_guardrail_query == "Q1|de"
        orchestration_messages = [
            str(call[0][2])
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Retrieval Orchestration"
        ]
        assert not any(
            "idx_stage flow=" in message for message in orchestration_messages
        )

    def test_shape_indexed_stage_queries_passes_translation_and_synonym_toggles(
        self,
    ) -> None:
        class _ToggleHost(LocalHostStub):
            def __init__(self) -> None:
                super().__init__(use_guardrail=False)
                self.received_flags: list[tuple[bool, bool]] = []

            def shape_indexed_stage_queries(
                self,
                mySession: LocalSessionStub,
                *,
                language_bucket: str | None,
                main_retrieval_query: str,
                secondary_guardrail_query: str,
                enable_translation: bool = True,
                enable_synonym_expansion: bool = True,
            ) -> tuple[str, str]:
                _ = (mySession, language_bucket)
                self.received_flags.append(
                    (enable_translation, enable_synonym_expansion)
                )
                return main_retrieval_query, secondary_guardrail_query

        host = _ToggleHost()
        session = LocalSessionStub()
        orchestrator = Orchestrator(host)
        orchestrator.indexedStageState.enable_translation = False
        orchestrator.indexedStageState.enable_wordnet_expansion = False

        stage_primary_query, stage_guardrail_query = (
            orchestrator.indexedRetrievalPlanner._shape_indexed_stage_queries(
                session,
                language_bucket="de",
                main_retrieval_query="Q2",
                secondary_guardrail_query="Q1",
            )
        )

        assert stage_primary_query == "Q2"
        assert stage_guardrail_query == "Q1"
        assert host.received_flags == [(False, False)]

    def test_run_local_retrievers_graph_regex_stage_translates_queries_with_argos(
        self,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=True,
            mode_flags=(False, True, True, True),
        )
        host._translation_backend = "argos"  # type: ignore[attr-defined]
        shared = _LocalTranslatingSharedStub()
        host._shared = shared  # type: ignore[attr-defined]
        host.collection = _LocalCollectionStub(  # type: ignore[attr-defined]
            [{"Language": "en"}, {"Language": "de"}]
        )

        session = LocalSessionStub()
        session.current_query_lang = "german"
        session.user_language = "german"
        session.retrieval_language = "english"
        orchestrator = Orchestrator(host)

        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q1",
            )
        )

        assert vector_docs == []
        assert bm25_docs == ["b1", "b2", "b1", "b2"]
        assert graph_docs == ["g1", "g1"]
        assert regex_docs == ["r1", "r1"]
        assert host.indexed_stage_labels == [
            ["BM25"],
            ["BM25"],
            ["Graph"],
            ["Regex"],
            ["Graph"],
            ["Regex"],
        ]
        assert host.run_indexed_file_filters == [
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "de"},
            {"FileName": "A.txt", "Language": "en"},
            {"FileName": "A.txt", "Language": "en"},
        ]
        assert host.run_indexed_primary_queries == [
            "Q2|de",
            "Q2",
            "Q2|de",
            "Q2|de",
            "Q2",
            "Q2",
        ]
        assert host.run_indexed_guardrail_queries == [
            "Q1|de",
            "Q1",
            "Q1|de",
            "Q1|de",
            "Q1",
            "Q1",
        ]
        assert shared.calls == [
            ("Q2", "de", "en"),
            ("Q1", "de", "en"),
        ]

    def test_run_local_retrievers_original_language_leg_runs_vector_and_indexed(
        self,
    ) -> None:
        host = LocalHostStub(
            use_guardrail=False,
            mode_flags=(True, True, True, True),
        )
        host.collection = _LocalCollectionStub(  # type: ignore[attr-defined]
            [{"Language": "en"}, {"Language": "de"}]
        )
        host._translation_backend = "argos"  # type: ignore[attr-defined]
        host._shared = _LocalTranslatingSharedStub()  # type: ignore[attr-defined]

        session = LocalSessionStub()
        session.current_query_lang = "german"
        session.user_language = "german"
        session.retrieval_language = "english"
        session.user_query_original = "Schenkung mit Auflage"

        def _fake_run_vector_retriever_with_guardrail(
            *,
            mySession: LocalSessionStub,
            main_retrieval_query: str,
            secondary_guardrail_query: str,
            use_guardrail: bool,
            alternate_queries: list[str],
        ) -> VectorStageResult:
            _ = (mySession, secondary_guardrail_query, use_guardrail, alternate_queries)
            if main_retrieval_query == "Schenkung mit Auflage":
                return VectorStageResult([RetrievalDocStub("v-de")], 0, 1, [])
            return VectorStageResult([RetrievalDocStub("v-en")], 0, 1, [])

        def _fake_run_indexed_local_retrievers(
            mySession: LocalSessionStub,
            *,
            indexed_specs: list[tuple[str, bool, float, Any, int, Any]],
            main_retrieval_query: str,
            secondary_guardrail_query: str,
            use_guardrail: bool,
            file_filter: dict[str, Any] | None,
        ) -> tuple[dict[str, list[Any]], int, int]:
            _ = mySession
            active_labels = [
                label
                for label, enabled, weight, *_ in indexed_specs
                if enabled and weight != 0.0
            ]
            host.indexed_stage_labels.append(active_labels)
            host.run_indexed_file_filters.append(file_filter)
            host.run_indexed_primary_queries.append(main_retrieval_query)
            host.run_indexed_guardrail_queries.append(secondary_guardrail_query)

            is_native_leg = main_retrieval_query == "Schenkung mit Auflage"
            docs: dict[str, list[Any]] = {
                "BM25": [
                    (
                        RetrievalDocStub("b-de")
                        if is_native_leg
                        else RetrievalDocStub("b-en")
                    )
                ],
                "Graph": [
                    (
                        RetrievalDocStub("g-de")
                        if is_native_leg
                        else RetrievalDocStub("g-en")
                    )
                ],
                "Regex": [
                    (
                        RetrievalDocStub("r-de")
                        if is_native_leg
                        else RetrievalDocStub("r-en")
                    )
                ],
            }
            return docs, 0, len(active_labels)

        host.run_vector_retriever_with_guardrail = _fake_run_vector_retriever_with_guardrail  # type: ignore[attr-defined]
        host.run_indexed_local_retrievers = _fake_run_indexed_local_retrievers  # type: ignore[method-assign]

        orchestrator = Orchestrator(host)
        vector_docs, bm25_docs, graph_docs, regex_docs = (
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="ALL",
                main_retrieval_query="Q2",
                alternate_queries=[],
                flow_translation_source_query="Q2",
            )
        )

        vector_ids = [doc.metadata.get("id") for doc in vector_docs]
        bm25_ids = [doc.metadata.get("id") for doc in bm25_docs]
        graph_ids = [doc.metadata.get("id") for doc in graph_docs]
        regex_ids = [doc.metadata.get("id") for doc in regex_docs]

        assert "v-en" in vector_ids
        assert "v-de" in vector_ids
        assert "b-en" in bm25_ids
        assert "b-de" in bm25_ids
        assert "g-en" in graph_ids
        assert "g-de" in graph_ids
        assert "r-en" in regex_ids
        assert "r-de" in regex_ids
        assert session.original_language_retrieval_leg_enabled is True
        assert session.original_language_retrieval_leg_language == "de"
        assert session.original_language_retrieval_leg_vector_added == 1
        assert session.original_language_retrieval_leg_bm25_added == 1
        assert session.original_language_retrieval_leg_graph_added == 1
        assert session.original_language_retrieval_leg_regex_added == 1

        native_stage_calls = [
            (filt, query)
            for filt, query in zip(
                host.run_indexed_file_filters,
                host.run_indexed_primary_queries,
            )
            if query == "Schenkung mit Auflage"
        ]
        assert native_stage_calls
        assert all(
            isinstance(filt, dict) and filt.get("Language") == "de"
            for filt, _query in native_stage_calls
        )

    def test_normalize_language_bucket_prefers_host_seam(self) -> None:
        host = LocalHostStub(use_guardrail=False)
        orchestrator = Orchestrator(host)

        calls: list[Any] = []

        def _fake_normalize_language_bucket(language: Any) -> str | None:
            calls.append(language)
            return "zz"

        host.normalize_language_bucket = _fake_normalize_language_bucket  # type: ignore[attr-defined]

        normalized = orchestrator.indexedRetrievalPlanner.normalize_language_bucket(
            "german"
        )

        assert normalized == "zz"
        assert calls == ["german"]

    def test_normalize_language_bucket_propagates_host_error(self, monkeypatch) -> None:
        host = LocalHostStub(use_guardrail=False)
        orchestrator = Orchestrator(host)

        def fail(language: Any) -> str | None:
            raise ValueError("language normalization failed")

        monkeypatch.setattr(host, "normalize_language_bucket", fail)

        with pytest.raises(ValueError, match="language normalization failed"):
            orchestrator.indexedRetrievalPlanner.normalize_language_bucket("german")

    def test_query_shaping_type_error_is_logged_without_retry(
        self, monkeypatch
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        orchestrator = Orchestrator(host)
        calls: list[dict[str, Any]] = []

        def fail(session: Any, **kwargs: Any) -> tuple[str, str]:
            calls.append(kwargs)
            raise TypeError("query shaping failed")

        monkeypatch.setattr(host, "shape_indexed_stage_queries", fail)

        with pytest.raises(TypeError, match="query shaping failed"):
            orchestrator.indexedRetrievalPlanner._shape_indexed_stage_queries(
                LocalSessionStub(),
                language_bucket="de",
                main_retrieval_query="animal habitats",
                secondary_guardrail_query="",
            )

        assert len(calls) == 1
        assert any(
            args[0] == "E" and "query shaping failed" in str(args[2])
            for args, _ in host.pretty.calls
        )

    @pytest.mark.parametrize(
        ("result", "message"),
        [
            (["query", ""], "invalid query pair"),
            (("query",), "invalid query pair"),
            ((123, ""), "invalid query text"),
            ((" ", ""), "invalid query text"),
        ],
    )
    def test_query_shaping_rejects_malformed_results(
        self,
        monkeypatch: pytest.MonkeyPatch,
        result: Any,
        message: str,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        monkeypatch.setattr(
            host, "shape_indexed_stage_queries", MagicMock(return_value=result)
        )

        with pytest.raises(QueryTranslationError, match=message):
            Orchestrator(host).indexedRetrievalPlanner._shape_indexed_stage_queries(
                LocalSessionStub(),
                language_bucket="en",
                main_retrieval_query="query",
                secondary_guardrail_query="",
            )

    def test_discover_indexed_languages_normalizes_from_collection(self) -> None:
        class _CollectionStub:
            def __init__(self) -> None:
                self.calls: list[dict[str, Any]] = []

            def get(self, **kwargs: Any) -> dict[str, Any]:
                self.calls.append(dict(kwargs))
                return {
                    "metadatas": [
                        {"Language": "english"},
                        {"Language": "de"},
                        {"Language": "DE"},
                        {"Language": ""},
                        {},
                        None,
                    ]
                }

        class _SharedStub:
            def __init__(self) -> None:
                self.lang_name_to_code: dict[str, str] = {
                    "english": "en",
                    "german": "de",
                }

        host = LocalHostStub(use_guardrail=False)
        host.collection = _CollectionStub()  # type: ignore[attr-defined]
        host._shared = _SharedStub()  # type: ignore[attr-defined]
        orchestrator = Orchestrator(host)

        languages = orchestrator.indexedRetrievalPlanner._discover_indexed_languages(
            {"FileName": "A.txt", "Language": "en"}
        )

        assert languages == ["de", "en"]
        assert host.collection.calls == [  # type: ignore[attr-defined]
            {
                "include": ["metadatas"],
                "where": {"FileName": "A.txt"},
            }
        ]

    def test_plan_indexed_language_buckets_honors_explicit_language_filter(
        self,
    ) -> None:
        class _SharedStub:
            def __init__(self) -> None:
                self.lang_name_to_code: dict[str, str] = {
                    "english": "en",
                    "german": "de",
                }

        host = LocalHostStub(use_guardrail=False)
        host._shared = _SharedStub()  # type: ignore[attr-defined]
        host.collection = _LocalCollectionStub(  # type: ignore[attr-defined]
            [{"Language": "en"}, {"Language": "de"}]
        )
        session = LocalSessionStub()
        session.current_query_lang = "german"
        orchestrator = Orchestrator(host)

        buckets_plain = (
            orchestrator.indexedRetrievalPlanner._plan_indexed_language_buckets(
                session,
                {"Language": "german", "FileName": "A.txt"},
            )
        )
        buckets_eq = (
            orchestrator.indexedRetrievalPlanner._plan_indexed_language_buckets(
                session,
                {"Language": {"$eq": "english"}},
            )
        )

        assert buckets_plain == ["de"]
        assert buckets_eq == ["en"]

    @pytest.mark.parametrize(
        ("file_filter", "expected_where", "expected_buckets"),
        [
            (None, [None], ["en", "de"]),
            ({}, [None], ["en", "de"]),
            ({"Language": "de"}, [None], ["de"]),
            ({"Language": {"$eq": "de"}}, [None], ["de"]),
            ({"FileName": "A.txt"}, [None, {"FileName": "A.txt"}], ["de"]),
            (
                {"Language": "de", "FileName": "A.txt"},
                [None, {"FileName": "A.txt"}],
                ["de"],
            ),
        ],
    )
    def test_language_planning_reuses_identical_discovery(
        self,
        monkeypatch: pytest.MonkeyPatch,
        file_filter: dict[str, Any] | None,
        expected_where: list[dict[str, Any] | None],
        expected_buckets: list[str],
    ) -> None:
        class _CollectionStub:
            def __init__(self) -> None:
                self.where_calls: list[dict[str, Any] | None] = []

            def get(self, **kwargs: Any) -> dict[str, Any]:
                where = kwargs.get("where")
                self.where_calls.append(where)
                languages = ["de"] if where else ["en", "de"]
                return {"metadatas": [{"Language": language} for language in languages]}

        host = LocalHostStub(use_guardrail=False)
        host.collection = _CollectionStub()  # type: ignore[assignment]
        orchestrator = Orchestrator(host)
        active_calls: list[None] = []
        resolve_active = (
            orchestrator.indexedRetrievalPlanner._active_configured_language_codes
        )

        def count_active() -> set[str]:
            active_calls.append(None)
            return resolve_active()

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_active_configured_language_codes",
            count_active,
        )

        buckets = orchestrator.indexedRetrievalPlanner._plan_indexed_language_buckets(
            LocalSessionStub(), file_filter
        )

        assert buckets == expected_buckets
        assert host.collection.where_calls == expected_where
        assert len(active_calls) == 1

    def test_plan_indexed_language_buckets_intersects_active_and_present(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = LocalSessionStub()
        session.current_query_lang = "german"
        orchestrator = Orchestrator(host)

        def _fake_discover_indexed_languages(
            file_filter: dict[str, Any] | None,
        ) -> list[str]:
            _ = file_filter
            return ["de", "en", "fr"]

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_discover_indexed_languages",
            _fake_discover_indexed_languages,
        )

        buckets = orchestrator.indexedRetrievalPlanner._plan_indexed_language_buckets(
            session,
            {"FileName": "A.txt"},
        )

        assert buckets == ["de", "en"]

    def test_plan_indexed_language_buckets_keeps_non_query_languages(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = LocalSessionStub()
        session.current_query_lang = "english"
        session.user_language = "english"
        session.retrieval_language = "english"
        orchestrator = Orchestrator(host)

        def _fake_discover_indexed_languages(
            file_filter: dict[str, Any] | None,
        ) -> list[str]:
            _ = file_filter
            return ["de", "en", "fr"]

        monkeypatch.setattr(
            orchestrator.indexedRetrievalPlanner,
            "_discover_indexed_languages",
            _fake_discover_indexed_languages,
        )

        buckets = orchestrator.indexedRetrievalPlanner._plan_indexed_language_buckets(
            session,
            {"FileName": "A.txt"},
        )

        assert buckets == ["en", "de"]

    def test_plan_indexed_language_buckets_skips_explicit_not_allowed(self) -> None:
        host = LocalHostStub(use_guardrail=False)
        session = LocalSessionStub()
        session.current_query_lang = "french"
        orchestrator = Orchestrator(host)

        buckets = orchestrator.indexedRetrievalPlanner._plan_indexed_language_buckets(
            session,
            {"Language": "fr", "FileName": "A.txt"},
        )

        assert buckets == []

    def test_emit_vector_store_language_status_emits_orchestrator_message_when_all_active(
        self,
    ) -> None:
        class _CollectionStub:
            def get(self, **kwargs: Any) -> dict[str, Any]:
                _ = kwargs
                return {
                    "metadatas": [
                        {"Language": "english"},
                        {"Language": "de"},
                    ]
                }

        class _SharedStub:
            def __init__(self) -> None:
                self.lang_name_to_code: dict[str, str] = {
                    "english": "en",
                    "german": "de",
                }

        host = LocalHostStub(use_guardrail=False)
        host.collection = _CollectionStub()  # type: ignore[attr-defined]
        host.cfg = _LocalCfgStub()
        host.pretty = StubPretty()  # type: ignore[attr-defined]
        host._shared = _SharedStub()  # type: ignore[attr-defined]
        host.collection_name = "TestCollection"  # type: ignore[attr-defined]

        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        orchestrator.orchestratorMessages.emit_vector_store_language_status(
            session,
            vector_store_languages=orchestrator.indexedRetrievalPlanner._discover_indexed_languages(
                None
            ),
            active_codes=sorted(
                orchestrator.indexedRetrievalPlanner._active_configured_language_codes()
            ),
        )

        assert any(
            len(call[0]) >= 3
            and call[0][0] == "I"
            and call[0][1] == "Retrieval Orchestration"
            and "discovered corpus language buckets" in str(call[0][2])
            and "[de, en]" in str(call[0][2])
            for call in host.pretty.calls  # type: ignore[attr-defined]
        )
        assert not any(
            len(call[0]) >= 2 and call[0][1] == "LanguageConfig"
            for call in host.pretty.calls  # type: ignore[attr-defined]
        )

    def test_emit_vector_store_language_status_warns_on_undefined_languages(
        self,
    ) -> None:
        class _CollectionStub:
            def get(self, **kwargs: Any) -> dict[str, Any]:
                _ = kwargs
                return {
                    "metadatas": [
                        {"Language": "en"},
                        {"Language": "fr"},
                    ]
                }

        host = LocalHostStub(use_guardrail=False)
        host.collection = _CollectionStub()  # type: ignore[attr-defined]
        host.cfg = _LocalCfgStub()
        host.pretty = StubPretty()  # type: ignore[attr-defined]
        host.collection_name = "TestCollection"  # type: ignore[attr-defined]

        session = LocalSessionStub()
        orchestrator = Orchestrator(host)

        orchestrator.orchestratorMessages.emit_vector_store_language_status(
            session,
            vector_store_languages=orchestrator.indexedRetrievalPlanner._discover_indexed_languages(
                None
            ),
            active_codes=sorted(
                orchestrator.indexedRetrievalPlanner._active_configured_language_codes()
            ),
        )

        assert any(
            len(call[0]) >= 3
            and call[0][0] == "W"
            and call[0][1] == "LanguageConfig"
            and "not active in _ARGOS_DEFINITIONS.ACTIVE_LANGUAGES" in str(call[0][2])
            and "fr" in str(call[0][2])
            for call in host.pretty.calls  # type: ignore[attr-defined]
        )


class TestMultilingualQueryPlan:
    @pytest.mark.parametrize("debug", [0, 3000])
    def test_translation_warnings_deduplicate_per_turn_language_and_category(
        self,
        monkeypatch,
        debug,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        host.collection = _LocalCollectionStub([{"Language": "en"}, {"Language": "de"}])

        def shape(
            session, *, main_retrieval_query, secondary_guardrail_query, **kwargs
        ):
            if main_retrieval_query.startswith("bad"):
                raise QueryTranslationError("translation failed")
            return main_retrieval_query, secondary_guardrail_query

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        orchestrator = Orchestrator(host)
        session = LocalSessionStub()
        session.debug_level = debug
        for turn in range(2):
            orchestrator.run_local_retrievers(
                session,
                retrieve_mode="BM25",
                main_retrieval_query="original",
                alternate_queries=["bad1", "bad2", "bad3"],
            )
            warnings = [
                args
                for args, _ in host.pretty.calls
                if args[0] == "W" and "Skipping alternative" in str(args[2])
            ]
            assert len(warnings) == (turn + 1) * 2
            assert len(session.indexed_query_notices) == 2
        details = [
            args[2]
            for args, _ in host.pretty.calls
            if args[1] == "QueryPlan" and "translation failure;" in str(args[2])
        ]
        assert len(details) == (12 if debug == 3000 else 0)
        assert {
            ("alternative", "en"),
            ("alternative", "de"),
        } == session.indexed_query_warning_keys

    @pytest.mark.parametrize("limit, expected", [(0, ["en", "fr"]), (5000, ["en"])])
    def test_discovers_languages_beyond_old_cutoff(self, limit, expected) -> None:
        class _Collection:
            def get(self, **kwargs):
                assert kwargs["where"] == {"FileName": "A.txt"}
                metas = [{"Language": "en"}] * 5000 + [{"Language": "fr"}]
                return {"metadatas": metas[: kwargs.get("limit", len(metas))]}

        host = LocalHostStub(use_guardrail=False)
        host.cfg = _LocalCfgStub(indexed_settings={"language_detection_limit": limit})
        host.collection = _Collection()
        assert (
            Orchestrator(host).indexedRetrievalPlanner._discover_indexed_languages(
                {"FileName": "A.txt", "Language": "en"}
            )
            == expected
        )

    @pytest.mark.parametrize(
        "settings",
        [
            {"language_detection_limit": -1},
            {"language_detection_limit": True},
            {"translation_failure_policy": "fallback"},
            {"use_alternates": "false"},
        ],
    )
    def test_rejects_invalid_settings(self, settings) -> None:
        host = LocalHostStub(use_guardrail=False)
        host.cfg = _LocalCfgStub(indexed_settings=settings)
        with pytest.raises(ConfigurationError):
            Orchestrator(host).indexedRetrievalPlanner._indexed_query_settings()

    def test_shares_four_by_four_matrix_across_three_retrievers(
        self, monkeypatch
    ) -> None:
        host = LocalHostStub(use_guardrail=False, mode_flags=(False, True, True, True))
        host.cfg = _LocalCfgStub(active_languages=["de", "en", "fr", "it"])
        host.collection = _LocalCollectionStub(
            [{"Language": language} for language in ["de", "en", "fr", "it"]]
        )
        translations = []

        def shape(
            session,
            *,
            language_bucket,
            main_retrieval_query,
            secondary_guardrail_query,
            **kwargs,
        ):
            if language_bucket != "de":
                translations.append((main_retrieval_query, language_bucket))
                return f"{main_retrieval_query}|{language_bucket}", ""
            return main_retrieval_query, ""

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        session = LocalSessionStub()
        session.current_query_lang = session.retrieval_language = "de"
        orchestrator = Orchestrator(host)
        orchestrator.run_local_retrievers(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="original",
            alternate_queries=["alt1", "alt2", "alt3"],
        )
        assert len(translations) == 12
        assert len(set(translations)) == 12
        assert len(host.run_indexed_primary_queries) == 48
        for language in ["de", "en", "fr", "it"]:
            suffix = "" if language == "de" else f"|{language}"
            expected = {
                f"{query}{suffix}" for query in ["original", "alt1", "alt2", "alt3"]
            }
            for label in ["BM25", "Graph", "Regex"]:
                actual = set()
                for query, file_filter, labels in zip(
                    host.run_indexed_primary_queries,
                    host.run_indexed_file_filters,
                    host.indexed_stage_labels,
                ):
                    assert file_filter is not None
                    if file_filter["Language"] == language and label in labels:
                        actual.add(query)
                assert actual == expected

    @pytest.mark.parametrize("policy", ["stop", "skip_language"])
    def test_primary_failure_applies_policy_before_vector_search(
        self, monkeypatch, policy
    ) -> None:
        host = LocalHostStub(use_guardrail=False, mode_flags=(True, True, True, True))
        host.cfg = _LocalCfgStub(
            indexed_settings={"translation_failure_policy": policy}
        )
        host.collection = _LocalCollectionStub([{"Language": "en"}, {"Language": "de"}])

        def shape(
            session,
            *,
            language_bucket,
            main_retrieval_query,
            secondary_guardrail_query,
            **kwargs,
        ):
            if language_bucket == "de":
                raise QueryTranslationError("missing en->de")
            return main_retrieval_query, secondary_guardrail_query

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        orchestrator = Orchestrator(host)
        arguments = dict(
            retrieve_mode="ALL",
            main_retrieval_query="original",
            alternate_queries=[],
        )
        if policy == "stop":
            with pytest.raises(QueryTranslationError, match="document language 'de'"):
                orchestrator.run_local_retrievers(LocalSessionStub(), **arguments)
            assert "run_vector_retriever_with_guardrail" not in host.calls
            assert host.run_indexed_primary_queries == []
        else:
            orchestrator.run_local_retrievers(LocalSessionStub(), **arguments)
            assert "run_vector_retriever_with_guardrail" in host.calls
            assert all(
                f is not None and f["Language"] == "en"
                for f in host.run_indexed_file_filters
            )
            assert any("coverage is incomplete" in str(a) for a, _ in host.pretty.calls)
        assert orchestrator.indexedStageState.prepared_iterations is None

    def test_failed_alternative_does_not_abort_strict_policy(self, monkeypatch) -> None:
        host = LocalHostStub(use_guardrail=False)
        host.cfg = _LocalCfgStub(
            indexed_settings={"translation_failure_policy": "stop"}
        )

        def shape(
            session,
            *,
            language_bucket,
            main_retrieval_query,
            secondary_guardrail_query,
            **kwargs,
        ):
            if main_retrieval_query == "bad":
                raise QueryTranslationError("alternative unavailable")
            return main_retrieval_query, secondary_guardrail_query

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        Orchestrator(host).run_local_retrievers(
            LocalSessionStub(),
            retrieve_mode="BM25",
            main_retrieval_query="original",
            alternate_queries=["good", "bad"],
        )
        assert host.run_indexed_primary_queries == ["original", "good"]
        assert any("Skipping alternative" in str(a) for a, _ in host.pretty.calls)

    def test_equivalent_shaped_alternatives_are_reported_but_dispatched_once(
        self,
        monkeypatch,
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        shaped_queries: list[str] = []

        def shape(
            session, *, main_retrieval_query, secondary_guardrail_query, **kwargs
        ):
            shaped_queries.append(main_retrieval_query)
            return (
                (
                    "normalized"
                    if main_retrieval_query == "original"
                    else "same alternative"
                ),
                secondary_guardrail_query,
            )

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        Orchestrator(host).run_local_retrievers(
            LocalSessionStub(),
            retrieve_mode="BM25",
            main_retrieval_query="original",
            alternate_queries=["ORIGINAL", "first", "second"],
        )

        assert shaped_queries == ["original", "first", "second"]
        assert host.run_indexed_primary_queries == ["normalized", "same alternative"]
        reports = [
            str(args[2])
            for args, _ in host.pretty.calls
            if len(args) > 2 and "idx_stage flow=" in str(args[2])
        ]
        assert len(reports) == 1
        assert "alternative_query='first'" in reports[0]
        assert "alternative_query='second'" in reports[0]

    def test_all_failed_languages_without_vector_or_web_reports_error(
        self, monkeypatch
    ) -> None:
        host = LocalHostStub(use_guardrail=False)

        def shape(*args, **kwargs):
            raise QueryTranslationError("no translator")

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        with pytest.raises(QueryTranslationError, match="No usable"):
            Orchestrator(host).run_local_retrievers(
                LocalSessionStub(),
                retrieve_mode="BM25",
                main_retrieval_query="original",
                alternate_queries=[],
            )
        assert host.run_indexed_primary_queries == []
        assert any("No usable" in str(a) for a, _ in host.pretty.calls)

    def test_failed_guardrail_is_omitted_even_under_stop_policy(
        self, monkeypatch
    ) -> None:
        host = LocalHostStub(use_guardrail=True)
        host.cfg = _LocalCfgStub(
            indexed_settings={"translation_failure_policy": "stop"}
        )

        def shape(
            session, *, main_retrieval_query, secondary_guardrail_query, **kwargs
        ):
            if main_retrieval_query == "seed":
                raise QueryTranslationError("seed translation failed")
            return main_retrieval_query, secondary_guardrail_query

        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        Orchestrator(host).run_local_retrievers(
            LocalSessionStub(),
            retrieve_mode="BM25",
            main_retrieval_query="original",
            alternate_queries=[],
            flow_translation_source_query="seed",
        )
        assert host.last_run_indexed_args == (
            "original",
            False,
            {"FileName": "A.txt", "Language": "en"},
        )
        assert any("Skipping guardrail" in str(a) for a, _ in host.pretty.calls)

    def test_zero_weight_indexed_retrievers_do_not_require_translation(
        self, monkeypatch
    ) -> None:
        host = LocalHostStub(use_guardrail=False, mode_flags=(True, True, True, True))
        host.cfg = _LocalCfgStub(
            indexed_settings={"translation_failure_policy": "stop"}
        )
        original_specs = host.indexed_retriever_specs

        def specs(*args, **kwargs):
            return [
                (label, enabled, 0.0, retriever, level, printer)
                for label, enabled, _weight, retriever, level, printer in original_specs(
                    *args, **kwargs
                )
            ]

        def shape(*args, **kwargs):
            pytest.fail("Disabled indexed retrievers must not translate queries")

        monkeypatch.setattr(host, "indexed_retriever_specs", specs)
        monkeypatch.setattr(host, "shape_indexed_stage_queries", shape)
        session = LocalSessionStub()
        session.bm25_weight = session.graph_weight = session.regex_weight = 0.0
        Orchestrator(host).run_local_retrievers(
            session,
            retrieve_mode="ALL",
            main_retrieval_query="original",
            alternate_queries=[],
        )
        assert "run_vector_retriever_with_guardrail" in host.calls
        assert host.run_indexed_primary_queries == []

    @pytest.mark.parametrize(
        "debug, enabled", [(0, True), (2800, True), (2800, False), (3000, True)]
    )
    def test_orchestration_steps_and_alternates_switch(self, debug, enabled) -> None:
        host = LocalHostStub(use_guardrail=False)
        host.cfg = _LocalCfgStub(indexed_settings={"use_alternates": enabled})
        session = LocalSessionStub()
        session.debug_level = debug
        Orchestrator(host).run_local_retrievers(
            session,
            retrieve_mode="BM25",
            main_retrieval_query="original",
            alternate_queries=["alternative"],
        )
        assert host.run_indexed_primary_queries == (
            ["original", "alternative"] if enabled else ["original"]
        )
        messages = [
            str(a[2])
            for a, _ in host.pretty.calls
            if len(a) > 2 and a[1] == "QueryPlan"
        ]
        if debug:
            assert any(
                "Step 4" in message and "whole collection" in message
                for message in messages
            )
            assert not any("Step 5" in message for message in messages)
            assert any("Step 6" in message for message in messages)
        else:
            assert messages == []
        indexed_messages = [
            str(a[2])
            for a, _ in host.pretty.calls
            if len(a) > 2
            and a[1] == "Retrieval Orchestration"
            and "idx_stage flow=" in str(a[2])
        ]
        assert len(indexed_messages) == (1 if debug else 0)
        if debug:
            assert "original='original'" in indexed_messages[0]
            assert ("alternative_query='alternative'" in indexed_messages[0]) is enabled

    @pytest.mark.parametrize(
        ("configured", "override", "expected"),
        [
            (True, None, True),
            (False, None, False),
            (False, True, True),
            (True, False, False),
        ],
    )
    def test_indexed_alternative_session_override(
        self, configured, override, expected
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        host.cfg = _LocalCfgStub(indexed_settings={"use_alternates": configured})
        session = LocalSessionStub()
        session.indexed_queries_alternatives = override
        Orchestrator(host).run_local_retrievers(
            session,
            retrieve_mode="BM25",
            main_retrieval_query="original",
            alternate_queries=["alternative"],
        )
        assert host.run_indexed_primary_queries == (
            ["original", "alternative"] if expected else ["original"]
        )

    def test_repeated_alternative_hits_do_not_outvote_original(
        self, monkeypatch
    ) -> None:
        host = LocalHostStub(use_guardrail=False)
        orchestrator = Orchestrator(host)
        original = RetrievalDocStub("anchor")

        def search(session, *, main_retrieval_query, **kwargs):
            docs = (
                [original]
                if main_retrieval_query == "original"
                else [RetrievalDocStub("alternate")]
            )
            return {"BM25": docs, "Graph": [], "Regex": []}, 0, len(docs)

        monkeypatch.setattr(orchestrator.indexedStageDispatcher, "run_specs", search)
        docs, _, _ = orchestrator.indexedStageDispatcher.run_stage_group(
            LocalSessionStub(),
            stage_iterations=[
                IndexedStageIteration("en", {"Language": "en"}, query, "", index > 0)
                for index, query in enumerate(["original", "alt1", "alt2", "alt3"])
            ],
            specs=[("BM25", True, 1.0, None, 1000, None)],
            use_guardrail=False,
            dispatch_per_spec=False,
            suppress_dispatch_trace=False,
        )
        assert [doc.metadata["id"] for doc in docs["BM25"]] == ["anchor", "alternate"]


class TestWebRetrievalOrchestration:
    def test_run_web_retriever_returns_empty_when_not_triggered(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("WEB_SEARCH_MODE", "1")
        host = WebHostStub([WebDocStub("https://a")], cfg=WebCfgStub())
        session = WebSessionStub(web_search=False)
        orchestrator = Orchestrator(host)

        docs = orchestrator.run_web_retriever(
            session,
            retrieve_mode="BM25",
            user_query_original="original",
        )

        assert docs == []
        assert host.web_retriever.calls == []

    def test_run_web_retriever_blocks_when_mode_zero(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("WEB_SEARCH_MODE", "0")
        host = WebHostStub([WebDocStub("https://a")], cfg=WebCfgStub())
        session = WebSessionStub(web_search=True)
        orchestrator = Orchestrator(host)

        docs = orchestrator.run_web_retriever(
            session,
            retrieve_mode="WEB",
            user_query_original="original",
        )

        assert docs == []
        assert host.web_retriever.calls == []
        assert any(
            'WEB_SEARCH_MODE="0"' in call[0][2]
            for call in host.pretty.calls
            if len(call[0]) >= 3 and call[0][1] == "Web"
        )

    def test_run_web_retriever_applies_prefilters_in_order(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("WEB_SEARCH_MODE", "1")
        d1 = WebDocStub("https://a")
        d1.metadata["chroma_score"] = 0.9
        d2 = WebDocStub("https://b")
        d3 = WebDocStub("https://c")
        host = WebHostStub(
            [d1, d2, d3],
            cfg=WebCfgStub(max_results=7, bm25_pre_filter=0.2, cosine_pre_filter=0.3),
            bm25_out=[d1, d2],
            cosine_out=[d2],
        )
        session = WebSessionStub(web_search=True, query="hedgehog query")
        orchestrator = Orchestrator(host)
        original_bm25 = host.web_pre_filter.bm25_prefilter

        def mutate_scores(docs, query):
            for doc in docs:
                doc.metadata["chroma_score"] = 0.1
            return original_bm25(docs, query)

        host.web_pre_filter.bm25_prefilter = mutate_scores

        docs = orchestrator.run_web_retriever(
            session,
            retrieve_mode="ALL",
            user_query_original="original",
        )

        assert docs == [d2]
        assert session.retriever_best_scores["Web"].best == pytest.approx(0.9)
        assert host.web_retriever.calls == [
            ("hedgehog query", 7, False, "original", "Test")
        ]
        assert len(host.web_pre_filter.bm25_calls) == 1
        assert len(host.web_pre_filter.cosine_calls) == 1
        assert host.embedder.calls == ["hedgehog query"]
        assert len(host.perf_logger.calls) == 2
