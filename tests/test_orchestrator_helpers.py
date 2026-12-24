"""Regression tests for orchestration helper ownership and state restoration."""

import os
import sys
from dataclasses import replace
from types import SimpleNamespace
from typing import Any

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Globals.Session import Session
from Gui.Colors import BRIGHT_MAGENTA, CYAN
from Orchestrator.Orchestrator import Orchestrator
from Orchestrator.IndexedRetrievalPlanner import IndexedRetrievalPlanner
from Orchestrator.LocalRetrievalPipeline import LocalRetrievalPipeline
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorOverrides import OrchestratorOverrides
from Orchestrator.OrchestratorTypes import (
    GuardrailInputs,
    IndexedStageIteration,
    IndexedStageResult,
    LocalDocs,
    OriginalQueryLeg,
    PostGatePipelineInputs,
    RetrievalPlan,
)


class _OrchestratorProbe(Orchestrator):
    resolve_stage_execution_gates = Orchestrator._resolve_stage_execution_gates
    run_post_gate_pipeline = Orchestrator._run_post_gate_pipeline
    is_web_search_allowed = Orchestrator._is_web_search_allowed
    apply_web_prefilters = Orchestrator._apply_web_prefilters


class _PlannerProbe(IndexedRetrievalPlanner):
    expand_stage_iterations = staticmethod(
        IndexedRetrievalPlanner._expand_stage_iterations
    )
    indexed_guardrail_disabled_reason = (
        IndexedRetrievalPlanner._indexed_guardrail_disabled_reason
    )
    shape_stage_iteration_queries = (
        IndexedRetrievalPlanner._shape_stage_iteration_queries
    )


class _LocalPipelineProbe(LocalRetrievalPipeline):
    run_original_query_indexed_leg = (
        LocalRetrievalPipeline._run_original_query_indexed_leg
    )


class _PrettyStub:
    def __init__(self) -> None:
        self.always_on = False
        self.fail = False
        self.calls: list[tuple[str, str, str, bool]] = []
        self.options: list[dict[str, Any]] = []

    def write(self, severity: str, stage: str, message: str, **kwargs: Any) -> None:
        self.calls.append((severity, stage, message, self.always_on))
        self.options.append(kwargs)
        if self.fail:
            raise RuntimeError("writer failed")


def _normalize_language(value: Any) -> str | None:
    return str(value).strip().lower() if value else None


def _helpers() -> tuple[OrchestratorOverrides, OrchestratorMessages, Any]:
    host = SimpleNamespace(cfg=None, pretty=_PrettyStub(), collection_name="test")
    overrides = OrchestratorOverrides(host)
    messages = OrchestratorMessages(
        host,
        overrides=overrides,
        normalize_language_bucket=_normalize_language,
    )
    return overrides, messages, host


def _debug_session() -> Any:
    return SimpleNamespace(debug_level=2800, debug_mode="is")


def _query_status(messages: OrchestratorMessages, query: str) -> None:
    messages.write_indexed_stage_query_status(
        mySession=_debug_session(),
        flow_name="test",
        target_language="de",
        main_retrieval_query_source="REWRITTEN_QUERY",
        primary_source_language="en",
        was_translated=False,
        main_retrieval_query=query,
        stage_primary_query=query,
        secondary_guardrail_query_source="TRANSLATED_QUERY",
        guardrail_source_language="en",
        secondary_guardrail_query="",
        stage_guardrail_query="",
        guardrail_disabled_reason="disabled_by_flow",
        indexed_shaping_enabled=False,
    )


def test_orchestration_messages_forward_no_wrap() -> None:
    _, messages, host = _helpers()
    messages.write("I", "Stage", "content", color=CYAN, wrap=False)
    assert host.pretty.options[-1] == {"color": CYAN, "wrap": False}


def test_retriever_scores_preserve_native_direction_and_missing_values() -> None:
    session = Session()
    make = lambda **metadata: SimpleNamespace(metadata=metadata)
    record = OrchestratorHelper.record_retriever_scores
    record(session, "Vector", [make(chroma_sim=0.8), make(chroma_sim=0.2)])
    record(session, "Vector", [make(chroma_sim=0.5)])
    record(
        session,
        "Graph",
        [make(graph_score=2), make(graph_score=7), make(graph_score=float("nan"))],
    )
    record(session, "Regex", [])
    record(session, "BM25", [make()])

    assert session.retriever_best_scores["Vector"].best == pytest.approx(0.2)
    assert session.retriever_best_scores["Graph"].best == 7
    assert session.retriever_best_scores["Graph"].missing_scores == 1
    assert session.retriever_best_scores["Regex"].hits == 0
    assert session.retriever_best_scores["BM25"].missing_scores == 1
    session.reset_turn_state()
    assert session.retriever_best_scores == {}
    assert session.retriever_language_scores == {}
    assert session.fusion_summary is None
    assert session.reranker_summary is None
    assert session.reranker_requested is None


def test_retriever_scores_group_document_languages_across_searches() -> None:
    session = Session()
    session.retrieval_language = "en"
    make = lambda **metadata: SimpleNamespace(metadata=metadata)
    record = OrchestratorHelper.record_retriever_scores
    record(session, "Vector", [])
    assert session.retriever_language_scores["Vector"][""].hits == 0
    record(
        session,
        "Vector",
        [
            make(Language="German", chroma_sim=0.8),
            make(Language="ENGLISH", chroma_sim=0.4),
            make(Language=None, chroma_sim=0.5),
            make(Language=123, chroma_sim=float("inf")),
        ],
    )
    record(
        session,
        "Vector",
        [
            make(Language="de", chroma_sim=0.2),
            make(Language="en", chroma_sim=True),
        ],
    )
    record(session, "Vector", [])
    record(
        session,
        "BM25",
        [
            make(Language="de", bm25_score=4),
            make(Language="de", bm25_score=9),
            make(Language="en", bm25_score=3),
        ],
    )

    vector = session.retriever_language_scores["Vector"]
    assert set(vector) == {"de", "en", "unknown"}
    assert (vector["de"].hits, vector["de"].best) == (2, 0.2)
    assert (vector["en"].hits, vector["en"].best, vector["en"].missing_scores) == (
        2,
        0.4,
        1,
    )
    assert (
        vector["unknown"].hits,
        vector["unknown"].best,
        vector["unknown"].missing_scores,
    ) == (2, 0.5, 1)
    assert session.retriever_language_scores["BM25"]["de"].best == 9
    assert session.retriever_language_scores["BM25"]["en"].best == 3


@pytest.mark.parametrize(
    ("level", "mode", "visible"),
    [
        (0, "le", False),
        (2799, "le", False),
        (2800, "le", True),
        (3000, "le", True),
        (2800, "is", True),
        (2900, "is", False),
        (2800, "ge", True),
        (2801, "ge", False),
    ],
)
def test_orchestration_progress_and_details_follow_session_debug(
    level: int,
    mode: str,
    visible: bool,
) -> None:
    _, messages, host = _helpers()
    session: Any = SimpleNamespace(debug_level=level, debug_mode=mode)

    messages.trace(session, "stage started")
    messages.debug_query_step(session, "indexed stage details")

    assert [call[1] for call in host.pretty.calls] == (
        ["Retrieval Orchestration", "QueryPlan"] if visible else []
    )
    assert all(call[3] for call in host.pretty.calls)
    assert host.pretty.always_on is False


def test_orchestration_warnings_and_confidence_survive_disabled_debug() -> None:
    _, messages, host = _helpers()
    events: list[dict[str, Any]] = []

    def log_step(_session: Any, **kwargs: Any) -> None:
        events.append(kwargs)

    host.confidence_logger = SimpleNamespace(log_step=log_step)
    session: Any = SimpleNamespace(debug_level=0, debug_mode="le")

    messages.emit_flow_knob_stage_status(
        mySession=session,
        stage_name="Vector",
        knob_name="run_vector",
        enabled=True,
    )
    messages.warn_indexed_translation_once(
        session,
        language="de",
        category="primary",
        message="Translation failed",
        query="example",
    )

    assert session.orchestration_step_confidence == {"Vector": "PENDING"}
    assert events[0]["step_name"] == "Vector"
    assert [(call[0], call[2]) for call in host.pretty.calls] == [
        ("W", "Translation failed")
    ]


def test_orchestrator_composes_named_helpers() -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)

    assert isinstance(orchestrator.orchestratorMessages, OrchestratorMessages)
    assert isinstance(orchestrator.orchestratorOverrides, OrchestratorOverrides)
    assert isinstance(orchestrator.orchestratorHelper, OrchestratorHelper)
    assert not hasattr(orchestrator, "_emit_flow_knob_stage_statuses")
    assert not hasattr(orchestrator, "_apply_query_rewrite_flow_controls")


def test_session_overrides_preserve_baseline_and_fallback_preferences() -> None:
    overrides, _, _ = _helpers()
    session: Any = SimpleNamespace(
        rerank=False,
        main_retrieval_query_source="ORIGINAL_QUERY",
    )
    baseline = overrides.resolve_orchestration_flow_profile(session)
    effective = overrides.resolve_effective_flow_profile_for_session(session, baseline)
    overrides.apply_query_rewrite_flow_controls(session, flow_profile=effective)

    assert baseline.enable_rerank is True
    assert effective.enable_rerank is False
    assert effective.main_retrieval_query_source == "ORIGINAL_QUERY"
    assert session.rerank is False
    assert session.enable_low_score_fallback is True
    assert session.enable_low_recall_rescue is True
    assert session.retrieval_language_mode == "ENGLISH"


def test_rerank_query_source_final_clears_previous_override() -> None:
    overrides, _, _ = _helpers()
    session: Any = SimpleNamespace(user_query_original="native question")
    baseline = overrides.resolve_orchestration_flow_profile(session)
    plan = RetrievalPlan(
        user_query_original="original question",
        final_query="rewritten question",
        alternate_queries=[],
        retrieve_mode="ALL",
        main_retrieval_query="retrieval question",
        flow_translation_source_query="translated question",
    )

    overrides.apply_rerank_query_source(
        session,
        plan=plan,
        flow_profile=replace(baseline, reranking_query_source="ORIGINAL_QUERY"),
    )
    assert session.reranking_query == "native question"

    overrides.apply_rerank_query_source(session, plan=plan, flow_profile=baseline)
    assert session.reranking_query is None


@pytest.mark.parametrize(
    "writer", ["write_retrieval_orchestration", "write_multiquery_status"]
)
@pytest.mark.parametrize("fail", [False, True])
def test_always_on_is_restored_even_when_writing_fails(writer: str, fail: bool) -> None:
    _, messages, host = _helpers()
    host.pretty.fail = fail
    write = getattr(messages, writer)
    kwargs = (
        {"mySession": _debug_session()}
        if writer == "write_retrieval_orchestration"
        else {}
    )

    if fail:
        with pytest.raises(RuntimeError, match="writer failed"):
            write(severity="I", message="status", **kwargs)
    else:
        write(severity="I", message="status", **kwargs)

    assert host.pretty.calls[0][3] is True
    assert host.pretty.always_on is False


@pytest.mark.parametrize(
    ("writer", "stage", "color"),
    [
        ("write_retrieval_orchestration", "Retrieval Orchestration", BRIGHT_MAGENTA),
        ("write_multiquery_status", "MultiQuery", CYAN),
    ],
)
@pytest.mark.parametrize("initial_always_on", [False, True])
def test_always_on_writers_preserve_stage_color_and_previous_state(
    writer: str, stage: str, color: str, initial_always_on: bool
) -> None:
    _, messages, host = _helpers()
    host.pretty.always_on = initial_always_on

    getattr(messages, writer)(severity="W", message="status")

    assert host.pretty.calls == [("W", stage, "status", True)]
    assert host.pretty.options == [{"color": color}]
    assert host.pretty.always_on is initial_always_on


@pytest.mark.parametrize(
    ("flow_rerank", "session_rerank", "disabled_action", "cli_knob"),
    [
        (True, None, None, None),
        (True, 0, "Deactivated in session CLI", "rerank=0"),
        (False, None, "Deactivated because rerank stage is off", None),
        (False, 1, None, "rerank=1"),
    ],
)
@pytest.mark.parametrize("fallback", [False, True])
@pytest.mark.parametrize("rescue", [False, True])
def test_rerank_fallback_statuses_preserve_flow_and_session_details(
    flow_rerank: bool,
    session_rerank: int | None,
    disabled_action: str | None,
    cli_knob: str | None,
    fallback: bool,
    rescue: bool,
) -> None:
    overrides, messages, host = _helpers()
    session: Any = SimpleNamespace(
        rerank=session_rerank, debug_level=2800, debug_mode="is"
    )
    baseline = overrides.resolve_orchestration_flow_profile(session)
    profile = replace(
        baseline,
        enable_rerank=flow_rerank,
        enable_low_score_fallback=fallback,
        enable_low_recall_rescue=rescue,
    )

    messages.emit_primary_flow_stage_statuses(mySession=session, flow_profile=profile)

    for stage_name, configured in (
        ("Low-score fallback action", fallback),
        ("Low-recall rescue action", rescue),
    ):
        line = next(call[2] for call in host.pretty.calls if stage_name in call[2])
        effective = configured and (
            flow_rerank if session_rerank is None else bool(session_rerank)
        )
        action = (
            disabled_action
            if configured and not effective
            else "Activated" if effective else "Not activated"
        )
        assert action in line
        assert f"value={'on' if effective else 'off'}" in line
        assert session.orchestration_step_confidence[stage_name] == (
            "PENDING" if effective else "N/A"
        )
        assert ("cli_knob=" in line) == bool(configured and not effective and cli_knob)
        if configured and not effective and cli_knob:
            assert f"cli_knob={cli_knob}" in line


@pytest.mark.parametrize(
    ("scope", "language", "include_language", "query", "expected"),
    [
        ("orchestrate", None, False, None, "status"),
        ("orchestrate", "en", True, None, f"language: {'en':<7} status"),
        (
            "Vector",
            "de",
            True,
            "question",
            f"retriever: {'Vector':<10} language: {'de':<7} query: 'question' status",
        ),
        ("Vector", None, False, None, f"retriever: {'Vector':<10} status"),
        ("  ", None, True, None, f"retriever: {'':<10} status"),
    ],
)
def test_trace_preserves_scope_language_and_spacing(
    scope: str,
    language: str | None,
    include_language: bool,
    query: str | None,
    expected: str,
) -> None:
    _, messages, host = _helpers()
    session: Any = _debug_session()

    messages.trace(
        session,
        "status",
        retriever_scope=scope,
        language_bucket=language,
        query_text=query,
        include_language=include_language,
    )

    assert host.pretty.calls[0][2] == expected


@pytest.mark.parametrize(
    ("retrieve_mode", "web_search", "web_mode", "local_enabled", "web_enabled"),
    [
        ("VECTOR", False, "local_only", True, False),
        ("VECTOR", True, "local_and_web", True, True),
        ("WEB", False, "web_only", False, True),
        (" web ", True, "web_only", False, True),
    ],
)
def test_stage_gates_preserve_all_web_modes(
    retrieve_mode: str,
    web_search: bool,
    web_mode: str,
    local_enabled: bool,
    web_enabled: bool,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    session: Any = SimpleNamespace(web_search=web_search)

    gates = orchestrator.resolve_stage_execution_gates(
        session, retrieve_mode=retrieve_mode
    )

    assert (gates.web_mode, gates.local_stage_enabled, gates.web_stage_enabled) == (
        web_mode,
        local_enabled,
        web_enabled,
    )


def test_indexed_doc_merge_preserves_order_keys_and_independent_lists() -> None:
    first = {"BM25": ["first"], "Graph": ["graph"], "Other": ["ignored"]}
    second = {"BM25": ["second"], "Regex": ["regex"]}

    merged = OrchestratorHelper.merge_indexed_stage_docs(first, second)

    assert list(merged) == ["BM25", "Graph", "Regex"]
    assert merged == {
        "BM25": ["first", "second"],
        "Graph": ["graph"],
        "Regex": ["regex"],
    }
    assert merged["BM25"] is not first["BM25"]
    assert merged["Graph"] is not first["Graph"]
    assert merged["Regex"] is not second["Regex"]


@pytest.mark.parametrize(
    ("metadata", "document_id", "content", "expected"),
    [
        ({"chunk_id": "chunk", "id": "metadata"}, "document", "text", "id:chunk"),
        ({"id": "metadata"}, "document", "text", "id:document"),
        ({"id": "metadata"}, None, "text", "id:metadata"),
        ({}, None, "text", "text:text"),
    ],
)
def test_candidate_identity_preserves_identifier_priority(
    metadata: dict[str, str],
    document_id: str | None,
    content: str,
    expected: str,
) -> None:
    document = SimpleNamespace(metadata=metadata, id=document_id, page_content=content)

    assert OrchestratorHelper.doc_identity(document) == expected


def test_candidate_identity_uses_object_identity_without_ids_or_text() -> None:
    document = SimpleNamespace(metadata=None, page_content="")

    assert OrchestratorHelper.doc_identity(document) == f"obj:{id(document)}"


def test_native_leg_merge_preserves_objects_order_markers_and_counts() -> None:
    helper = OrchestratorHelper()
    original = SimpleNamespace(
        metadata={"chunk_id": "shared", "retriever_sources": "Vector"}
    )
    overlap = SimpleNamespace(metadata={"chunk_id": "shared"})
    added = SimpleNamespace(
        metadata={"chunk_id": "new", "retriever_sources": "VectorRaw"}
    )
    duplicate = SimpleNamespace(metadata={"chunk_id": "new"})
    base = [original]

    merged, added_count, overlap_count = helper.merge_docs_with_native_leg(
        base_docs=base,
        native_docs=[overlap, added, duplicate],
        source_marker="VectorRaw",
    )

    assert merged == [original, added]
    assert merged[0] is original
    assert merged[1] is added
    assert base == [original]
    assert (added_count, overlap_count) == (1, 2)
    assert original.metadata["retriever_sources"] == "Vector,VectorRaw"
    assert added.metadata["retriever_sources"] == "VectorRaw"


def test_variant_merge_uses_best_rank_instead_of_summing_alternate_hits() -> None:
    helper = OrchestratorHelper()
    first = SimpleNamespace(metadata={"chunk_id": "first"})
    second = SimpleNamespace(metadata={"chunk_id": "second"})
    alternate = SimpleNamespace(metadata={"chunk_id": "alternate"})
    second_variant = SimpleNamespace(metadata={"chunk_id": "second"})

    merged = helper.merge_ranked_variants(
        [
            ([first, second], 1.0),
            ([alternate, second_variant], 0.9),
            ([alternate], 0.9),
            ([alternate], 0.9),
        ],
        rrf_k=60,
    )

    assert merged == [first, second, alternate]
    assert merged[1] is second


def test_variant_merge_keeps_first_object_on_ties_and_replaces_on_improvement() -> None:
    helper = OrchestratorHelper()
    first = SimpleNamespace(metadata={"chunk_id": "shared"})
    tied = SimpleNamespace(metadata={"chunk_id": "shared"})
    other = SimpleNamespace(metadata={"chunk_id": "other"})

    tied_result = helper.merge_ranked_variants(
        [([first], 1.0), ([tied, other], 1.0)], rrf_k=60
    )
    assert tied_result[0] is first

    improved_result = helper.merge_ranked_variants(
        [([first], 1.0), ([tied, other], 2.0)], rrf_k=60
    )
    assert improved_result[0] is tied
    assert improved_result[1] is other


def _post_gate_inputs() -> PostGatePipelineInputs:
    return PostGatePipelineInputs(
        flow_name="test",
        main_retrieval_query_source="REWRITTEN_QUERY",
        secondary_guardrail_query_source="TRANSLATED_QUERY",
        enable_guardrail_leg=False,
        retrieve_mode="ALL",
        main_retrieval_query="question",
        alternate_queries=[],
        flow_translation_source_query="seed",
        user_query_original="question",
        resolved_guardrail=GuardrailInputs("question", "", False),
        enable_indexed_query_shaping=True,
        enable_indexed_query_translation=True,
        enable_indexed_query_wordnet_expansion=True,
        enable_original_language_vector_leg=True,
        enable_vector_retriever=True,
        enable_bm25_retriever=True,
        enable_graph_retriever=True,
        enable_regex_retriever=True,
    )


def test_local_pipeline_stage_restores_legacy_mode_flag_after_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    session: Any = SimpleNamespace(web_search=False)

    def fail_local(session: Any, **kwargs: Any) -> LocalDocs:
        assert orchestrator.localRetrievalPipeline.respect_legacy_retrieve_mode is False
        raise RuntimeError("local retrieval failed")

    host.normalize_language_bucket = _normalize_language
    monkeypatch.setattr(
        orchestrator.localRetrievalPipeline, "run_local_docs_stage", fail_local
    )
    with pytest.raises(RuntimeError, match="local retrieval failed"):
        orchestrator.run_post_gate_pipeline(
            session, pipeline_inputs=_post_gate_inputs()
        )

    assert orchestrator.localRetrievalPipeline.respect_legacy_retrieve_mode is True


def test_indexed_dispatch_failure_restores_stage_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, host = _helpers()
    host.normalize_language_bucket = _normalize_language
    orchestrator = _OrchestratorProbe(host)
    planned = [IndexedStageIteration("de", {"Language": "de"}, "query", "")]
    orchestrator.indexedStageState.prepared_iterations = planned
    orchestrator.indexedStageState.suppress_dispatch_trace = False
    orchestrator.indexedStageState.shape_queries = False

    def announce_dispatch(*args: Any, **kwargs: Any) -> bool:
        return True

    monkeypatch.setattr(
        orchestrator.indexedRetrievalExecutor,
        "_announce_indexed_stage_dispatch",
        announce_dispatch,
    )

    def fail_dispatch(*args: Any, **kwargs: Any) -> Any:
        assert orchestrator.indexedStageState.prepared_iterations is planned
        assert orchestrator.indexedStageState.suppress_dispatch_trace is True
        assert orchestrator.indexedStageState.shape_queries is True
        raise RuntimeError("indexed retrieval failed")

    monkeypatch.setattr(orchestrator.indexedStageDispatcher, "run_specs", fail_dispatch)
    with pytest.raises(RuntimeError, match="indexed retrieval failed"):
        orchestrator.indexedRetrievalExecutor.run_with_shape_mode(
            _debug_session(),
            indexed_specs=[("BM25", True, 1.0, None, 1000, None)],
            main_retrieval_query="query",
            secondary_guardrail_query="",
            use_guardrail=False,
            file_filter=None,
            shape_queries=True,
        )

    assert orchestrator.indexedStageState.prepared_iterations is planned
    assert orchestrator.indexedStageState.suppress_dispatch_trace is False
    assert orchestrator.indexedStageState.shape_queries is False


def test_indexed_stage_state_is_isolated_between_orchestrators() -> None:
    _, _, first_host = _helpers()
    _, _, second_host = _helpers()
    first = Orchestrator(first_host)
    second = Orchestrator(second_host)
    first.indexedStageState.prepared_iterations = [
        IndexedStageIteration("de", None, "first", "")
    ]
    first.indexedStageState.shape_queries = False
    first.indexedStageState.alternate_queries.append("first alternative")
    first.indexedStageState.enable_translation = False

    assert second.indexedStageState.prepared_iterations is None
    assert second.indexedStageState.shape_queries is True
    assert second.indexedStageState.alternate_queries == []
    assert second.indexedStageState.enable_translation is True


def test_post_gate_pipeline_configures_then_runs_local_web_and_merge(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    session: Any = SimpleNamespace(web_search=True)
    inputs = _post_gate_inputs()
    local_docs = LocalDocs([], [], [], [])
    web_docs: list[Any] = [object()]
    calls: list[str] = []

    def run_local(session: Any, **kwargs: Any) -> LocalDocs:
        assert orchestrator.indexedStageState.flow_name == inputs.flow_name
        assert kwargs["stage_gates"].local_stage_enabled is True
        calls.append("local")
        return local_docs

    def run_web(session: Any, **kwargs: Any) -> list[Any]:
        assert kwargs["stage_gates"].web_stage_enabled is True
        calls.append("web")
        return web_docs

    def merge(session: Any, local: LocalDocs, web: list[Any]) -> tuple[str, int]:
        assert local is local_docs
        assert web is web_docs
        calls.append("merge")
        return "context", 1

    monkeypatch.setattr(
        orchestrator.localRetrievalPipeline, "run_local_pipeline_stage", run_local
    )
    monkeypatch.setattr(orchestrator, "_run_web_pipeline_stage", run_web)
    monkeypatch.setattr(orchestrator, "_run_merge_and_context_stage", merge)

    assert orchestrator.run_post_gate_pipeline(session, pipeline_inputs=inputs) == (
        "context",
        1,
    )
    assert calls == ["local", "web", "merge"]


@pytest.mark.parametrize(
    ("leg_enabled", "weight", "should_run"),
    [(False, 1.0, False), (True, 0.0, False), (True, 1.0, True)],
)
def test_original_indexed_leg_preserves_gate_filter_and_unshaped_query(
    monkeypatch: pytest.MonkeyPatch,
    leg_enabled: bool,
    weight: float,
    should_run: bool,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    session: Any = _debug_session()
    calls: list[dict[str, Any]] = []
    expected_result = IndexedStageResult([], [], [], 0, 0)

    def run_indexed(session: Any, **kwargs: Any) -> IndexedStageResult:
        calls.append(kwargs)
        return expected_result

    monkeypatch.setattr(
        orchestrator.indexedRetrievalExecutor, "run_with_shape_mode", run_indexed
    )

    result = _LocalPipelineProbe.run_original_query_indexed_leg(
        orchestrator.localRetrievalPipeline,
        session,
        original_language_retrieval_leg=OriginalQueryLeg(
            leg_enabled, "raw query", "de", "test"
        ),
        indexed_specs=[("BM25", True, weight, None, 1000, None)],
        file_filter={"FileName": "A.txt", "Language": "en"},
    )

    assert len(calls) == int(should_run)
    if should_run:
        assert result is expected_result
        assert calls[0]["main_retrieval_query"] == "raw query"
        assert calls[0]["secondary_guardrail_query"] == ""
        assert calls[0]["use_guardrail"] is False
        assert calls[0]["shape_queries"] is False
        assert calls[0]["file_filter"] == {"FileName": "A.txt", "Language": "de"}
    else:
        assert result is None
        assert bool(host.pretty.calls) is leg_enabled


def test_nested_deferred_reports_restore_outer_buffer_after_failure() -> None:
    _, messages, host = _helpers()

    with messages.deferred_indexed_status():
        _query_status(messages, "outer query")
        assert host.pretty.calls == []
        with pytest.raises(RuntimeError, match="preflight failed"):
            with messages.deferred_indexed_status():
                _query_status(messages, "inner query")
                raise RuntimeError("preflight failed")
        messages.flush_indexed_stage_query_status(_debug_session())

    assert len(host.pretty.calls) == 1
    assert "outer query" in host.pretty.calls[0][2]
    assert "inner query" not in host.pretty.calls[0][2]
    _query_status(messages, "immediate query")
    assert len(host.pretty.calls) == 2
    assert "immediate query" in host.pretty.calls[1][2]


def test_corpus_language_status_cache_is_owned_by_messages() -> None:
    _, messages, host = _helpers()
    session: Any = _debug_session()

    for _ in range(2):
        messages.emit_vector_store_language_status(
            session, vector_store_languages=["de", "en"], active_codes=["de", "en"]
        )
    assert len(host.pretty.calls) == 1

    host.collection_name = "another collection"
    messages.emit_vector_store_language_status(
        session, vector_store_languages=["de", "en"], active_codes=["de", "en"]
    )
    assert len(host.pretty.calls) == 2


def test_confidence_logging_preserves_event_details() -> None:
    _, messages, host = _helpers()
    session: Any = SimpleNamespace()
    events: list[dict[str, Any]] = []

    def log_step(session: Any, **kwargs: Any) -> None:
        events.append(kwargs)

    host.confidence_logger = SimpleNamespace(log_step=log_step)
    messages.log_step(
        session,
        step_name="retrieve local candidates",
        status="executed",
        confidence_level="HIGH",
        confidence_score=1.0,
        detail="vector=2 bm25=1",
        source="orchestrator",
    )

    assert events == [
        {
            "step_name": "retrieve local candidates",
            "status": "executed",
            "confidence_level": "HIGH",
            "confidence_score": 1.0,
            "detail": "vector=2 bm25=1",
            "source": "orchestrator",
        }
    ]


@pytest.mark.parametrize(
    ("web_mode", "retrieve_mode", "allowed", "warning"),
    [
        ("1", "HYBRID", True, None),
        ("0", "WEB", False, 'retrieve_mode=WEB requested but WEB_SEARCH_MODE="0"'),
        ("0", "HYBRID", False, "blocked by administrator"),
        ("2", "HYBRID", False, "WEB_SEARCH_MODE = '2'"),
    ],
)
def test_web_search_gate_preserves_mode_warnings(
    monkeypatch: pytest.MonkeyPatch,
    web_mode: str,
    retrieve_mode: str,
    allowed: bool,
    warning: str | None,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    monkeypatch.setenv("WEB_SEARCH_MODE", web_mode)

    assert orchestrator.is_web_search_allowed(retrieve_mode) is allowed
    if warning is None:
        assert host.pretty.calls == []
    else:
        assert host.pretty.calls[-1][0] == "W"
        assert warning in host.pretty.calls[-1][2]


def test_web_prefilters_run_bm25_then_cosine_and_report_dropped_docs() -> None:
    _, _, host = _helpers()
    thresholds = {
        "_WEB_SEARCH.bm25_pre_filter": 0.2,
        "_WEB_SEARCH.cosine_pre_filter": 0.5,
    }
    host.cfg = SimpleNamespace(get_float=thresholds.get)

    def embed_query(query: str) -> list[float]:
        return [1.0]

    host.embedder = SimpleNamespace(embed_query=embed_query)
    filter_calls: list[tuple[str, list[str]]] = []

    def bm25_prefilter(docs: list[str], query: str) -> list[str]:
        filter_calls.append(("bm25", list(docs)))
        return docs[:2]

    def cosine_prefilter(
        docs: list[str], query: str, query_vec: list[float]
    ) -> list[str]:
        filter_calls.append(("cosine", list(docs)))
        return docs[:1]

    host.web_pre_filter = SimpleNamespace(
        bm25_prefilter=bm25_prefilter,
        cosine_prefilter=cosine_prefilter,
    )
    debug_calls: list[tuple[list[str], list[str], str, float]] = []

    def print_web_prefilter_debug(
        kept: list[str], dropped: list[str], label: str, threshold: float
    ) -> None:
        debug_calls.append((kept, dropped, label, threshold))

    host._print_web_prefilter_debug = print_web_prefilter_debug
    orchestrator = _OrchestratorProbe(host)
    session: Any = SimpleNamespace(query="bees", debug_level=3000, debug_mode="ge")

    result = orchestrator.apply_web_prefilters(session, ["a", "b", "c"])

    assert result == ["a"]
    assert filter_calls == [("bm25", ["a", "b", "c"]), ("cosine", ["a", "b"])]
    assert debug_calls == [
        (["a", "b"], ["c"], "BM25", 0.2),
        (["a"], ["b"], "Cosine", 0.5),
    ]
    messages = [call[2] for call in host.pretty.calls]
    assert "After BM25 pre-filter: 2/3 kept" in messages
    assert "After cosine pre-filter: 1/3 kept" in messages


def _doc(chunk_id: str) -> Any:
    return SimpleNamespace(metadata={"chunk_id": chunk_id}, page_content=chunk_id)


def test_native_indexed_leg_merge_returns_docs_and_stats_per_retriever() -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    base = IndexedStageResult(
        bm25_docs=[_doc("b1")],
        graph_docs=[],
        regex_docs=[_doc("r1")],
        guardrail_retrieval_hit_count=0,
        main_retrieval_hit_count=0,
    )

    merged, stats = orchestrator.originalQueryLegHelper.merge_native_indexed_leg(
        _debug_session(), base, None
    )
    assert merged == {"bm25": base.bm25_docs, "graph": [], "regex": base.regex_docs}
    assert set(stats.values()) == {0} and len(stats) == 9
    assert host.pretty.calls == []

    native = IndexedStageResult(
        bm25_docs=[_doc("b1"), _doc("b2")],
        graph_docs=[_doc("g1")],
        regex_docs=[],
        guardrail_retrieval_hit_count=0,
        main_retrieval_hit_count=0,
    )
    merged, stats = orchestrator.originalQueryLegHelper.merge_native_indexed_leg(
        _debug_session(), base, native
    )
    assert [doc.metadata["chunk_id"] for doc in merged["bm25"]] == ["b1", "b2"]
    assert [doc.metadata["chunk_id"] for doc in merged["graph"]] == ["g1"]
    assert (
        stats["bm25_hits"] == 2
        and stats["bm25_added"] == 1
        and stats["bm25_overlap"] == 1
    )
    assert stats["graph_added"] == 1 and stats["regex_hits"] == 0
    assert (
        "bm25(h=2,a=1,o=1) graph(h=1,a=1,o=0) regex(h=0,a=0,o=0)"
        in host.pretty.calls[-1][2]
    )


def test_original_leg_helpers_use_their_own_orchestrator_dependencies() -> None:
    _, _, first_host = _helpers()
    _, _, second_host = _helpers()
    first = Orchestrator(first_host)
    second = Orchestrator(second_host)
    leg = OriginalQueryLeg(True, "native query", "de", "test")

    merged, stats = first.originalQueryLegHelper.merge_native_vector_leg(
        _debug_session(),
        vector_docs=[_doc("shared")],
        native_vector_docs=[_doc("shared"), _doc("new")],
        original_language_retrieval_leg=leg,
    )

    assert first.originalQueryLegHelper is not second.originalQueryLegHelper
    assert [doc.metadata["chunk_id"] for doc in merged] == ["shared", "new"]
    assert stats == {"vector_hits": 2, "vector_added": 1, "vector_overlap": 1}
    assert len(first_host.pretty.calls) == 1
    assert second_host.pretty.calls == []


def test_original_leg_merge_propagates_helper_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)

    def fail_merge(**kwargs: Any) -> Any:
        raise RuntimeError("native merge failed")

    monkeypatch.setattr(
        orchestrator.orchestratorHelper, "merge_docs_with_native_leg", fail_merge
    )
    with pytest.raises(RuntimeError, match="native merge failed"):
        orchestrator.originalQueryLegHelper.merge_native_vector_leg(
            _debug_session(),
            vector_docs=[],
            native_vector_docs=[_doc("new")],
            original_language_retrieval_leg=OriginalQueryLeg(
                True, "query", "de", "test"
            ),
        )
    assert host.pretty.calls == []


def test_expand_stage_iterations_dedupes_alternates_case_insensitively() -> None:
    iterations = _PlannerProbe.expand_stage_iterations(
        language_bucket="de",
        file_filter={"Language": "de"},
        main_retrieval_query="Bienen",
        secondary_guardrail_query="g",
        stage_alternatives=[("x", "bienen"), ("y", "Wespen"), ("z", "WESPEN")],
    )
    assert [
        (it.main_retrieval_query, it.secondary_guardrail_query, it.is_alternate)
        for it in iterations
    ] == [
        ("Bienen", "g", False),
        ("Wespen", "", True),
    ]


@pytest.mark.parametrize(
    ("enabled", "primary", "guardrail", "reason"),
    [
        (False, "a", "b", "disabled_by_flow"),
        (True, "Bees ", "bees", "same as primary"),
        (True, "bees", "", None),
        (True, "bees", "wasps", None),
    ],
)
def test_indexed_guardrail_disabled_reason(
    enabled: bool, primary: str, guardrail: str, reason: str | None
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    orchestrator.indexedStageState.guardrail_enabled = enabled
    assert (
        _PlannerProbe.indexed_guardrail_disabled_reason(
            orchestrator.indexedRetrievalPlanner,
            main_retrieval_query=primary,
            secondary_guardrail_query=guardrail,
        )
        == reason
    )


@pytest.mark.parametrize(
    ("primary", "guardrail", "expected_guardrail", "optional_calls"),
    [
        ("bees", "", "", 0),
        ("", "", "", 0),
        ("bees", "bees", "DE:bees", 0),
        ("bees", "wasps", "DE:wasps", 1),
    ],
)
def test_shape_stage_iteration_queries_guardrail_branches(
    monkeypatch: pytest.MonkeyPatch,
    primary: str,
    guardrail: str,
    expected_guardrail: str,
    optional_calls: int,
) -> None:
    _, _, host = _helpers()
    orchestrator = _OrchestratorProbe(host)
    calls: list[str] = []

    def shape_primary(session: Session, **kwargs: Any) -> str:
        return f"DE:{kwargs['query']}"

    monkeypatch.setattr(
        orchestrator.indexedRetrievalPlanner,
        "_shape_primary_indexed_query",
        shape_primary,
    )

    def shape_optional(session: Any, **kwargs: Any) -> str:
        calls.append(kwargs["category"])
        return f"DE:{kwargs['query']}"

    monkeypatch.setattr(
        orchestrator.indexedRetrievalPlanner,
        "_shape_optional_indexed_query",
        shape_optional,
    )
    shaped = _PlannerProbe.shape_stage_iteration_queries(
        orchestrator.indexedRetrievalPlanner,
        Session(),
        language_bucket="de",
        main_retrieval_query=primary,
        secondary_guardrail_query=guardrail,
        alternatives=[],
        failure_policy="skip_language",
    )
    assert shaped == (f"DE:{primary}", expected_guardrail, [])
    assert len(calls) == optional_calls
