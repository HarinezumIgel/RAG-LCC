"""Coordinate indexed stage planning, dispatch, and turn-scoped state."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from Globals.Session import Session
from Orchestrator.IndexedStageDispatcher import IndexedStageDispatcher
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorTypes import (INDEXED_RETRIEVER_LABELS,
                                            IndexedSpec, IndexedStageIteration,
                                            IndexedStageResult,
                                            IndexedStageState)

if TYPE_CHECKING:
    from Chat.RagRetrievalContext import RagRetrievalContext


class IndexedRetrievalExecutor:
    """Coordinate indexed retrieval using a shared per-orchestrator stage state.

    The planner callbacks supply language-specific iterations; the dispatcher
    executes them. No configuration or mutable stage state is global.
    """

    def __init__(
        self,
        retriever: RagRetrievalContext,
        state: IndexedStageState,
        dispatcher: IndexedStageDispatcher,
        helper: OrchestratorHelper,
        messages: OrchestratorMessages,
        plan_iterations: Callable[
            [Session, dict[str, Any] | None, str, str],
            list[IndexedStageIteration],
        ],
    ) -> None:
        """Bind the stage state, dispatcher, planning callback, and dependencies."""
        self._retriever = retriever
        self._state = state
        self._dispatcher = dispatcher
        self._helper = helper
        self._messages = messages
        self._plan_iterations = plan_iterations

    @staticmethod
    def _partition_indexed_specs(
        indexed_specs: list[IndexedSpec],
    ) -> tuple[list[IndexedSpec], list[IndexedSpec]]:
        """Split active specs into BM25 and Graph/Regex execution stages.

        Disabled or zero-weight retrievers do not participate in dispatch.
        """
        active_specs = [spec for spec in indexed_specs if spec[1] and spec[2] != 0.0]
        bm25_specs = [spec for spec in active_specs if spec[0] == "BM25"]
        graph_regex_specs = [
            spec for spec in active_specs if spec[0] in ("Graph", "Regex")
        ]
        return bm25_specs, graph_regex_specs

    def _run_indexed_retrieval_stages(
        self,
        mySession: Session,
        *,
        indexed_specs: list[IndexedSpec],
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        file_filter: dict[str, Any] | None,
    ) -> IndexedStageResult:
        """Run indexed stages against the shared language plan and merge results.

        Reuse precomputed iterations when query shaping is enabled. Temporary
        iteration and trace state is restored even if dispatch raises an error.
        """
        bm25_specs, graph_regex_specs = self._partition_indexed_specs(indexed_specs)

        indexed_docs: dict[str, list[Any]] = {
            label: [] for label in INDEXED_RETRIEVER_LABELS
        }
        guardrail_retrieval_hit_count = 0
        main_retrieval_hit_count = 0
        if not bm25_specs and not graph_regex_specs:
            return IndexedStageResult(
                bm25_docs=[],
                graph_docs=[],
                regex_docs=[],
                guardrail_retrieval_hit_count=0,
                main_retrieval_hit_count=0,
            )

        if self._state.shape_queries and self._state.prepared_iterations is not None:
            shared_stage_iterations = self._state.prepared_iterations
        else:
            shared_stage_iterations = self._plan_iterations(
                mySession, file_filter, main_retrieval_query, secondary_guardrail_query
            )
        suppress_dispatch_trace = self._announce_indexed_stage_dispatch(
            mySession,
            stage_iterations=shared_stage_iterations,
            bm25_specs=bm25_specs,
            graph_regex_specs=graph_regex_specs,
            use_guardrail=use_guardrail,
        )

        previous_suppress_dispatch_trace = self._state.suppress_dispatch_trace
        self._state.suppress_dispatch_trace = suppress_dispatch_trace
        try:
            stage_groups = self._indexed_stage_groups(
                stage_iterations=shared_stage_iterations,
                bm25_specs=bm25_specs,
                graph_regex_specs=graph_regex_specs,
            )
            for group_iterations, specs, dispatch_per_spec in stage_groups:
                (
                    stage_docs,
                    stage_guardrail_retrieval_hit_count,
                    stage_main_retrieval_hit_count,
                ) = self._dispatcher.run_stage_group(
                    mySession,
                    stage_iterations=group_iterations,
                    specs=specs,
                    use_guardrail=use_guardrail,
                    dispatch_per_spec=dispatch_per_spec,
                    suppress_dispatch_trace=self._state.suppress_dispatch_trace,
                )
                indexed_docs = self._helper.merge_indexed_stage_docs(
                    indexed_docs, stage_docs
                )
                (
                    guardrail_retrieval_hit_count,
                    main_retrieval_hit_count,
                ) = self._retriever.accumulate_retrieval_hit_counts(
                    guardrail_retrieval_hit_count,
                    main_retrieval_hit_count,
                    stage_guardrail_retrieval_hit_count,
                    stage_main_retrieval_hit_count,
                )
        finally:
            self._state.suppress_dispatch_trace = previous_suppress_dispatch_trace

        return IndexedStageResult(
            bm25_docs=indexed_docs["BM25"],
            graph_docs=indexed_docs["Graph"],
            regex_docs=indexed_docs["Regex"],
            guardrail_retrieval_hit_count=guardrail_retrieval_hit_count,
            main_retrieval_hit_count=main_retrieval_hit_count,
        )

    def _announce_indexed_stage_dispatch(
        self,
        mySession: Session,
        *,
        stage_iterations: list[IndexedStageIteration],
        bm25_specs: list[IndexedSpec],
        graph_regex_specs: list[IndexedSpec],
        use_guardrail: bool,
    ) -> bool:
        """Flush buffered per-language query status and trace one combined dispatch.

        Returns ``True`` when the combined trace was written, so the per-retriever
        dispatch traces should be suppressed.
        """
        retriever_labels = self._messages.indexed_stage_retriever_labels(
            bm25_specs,
            graph_regex_specs,
        )
        combined_trace = bool(stage_iterations and retriever_labels)
        self._messages.flush_indexed_stage_query_status(mySession)
        if combined_trace:
            self._messages.trace_indexed_stage_dispatch(
                mySession,
                stage_iterations=list(stage_iterations),
                retriever_labels=retriever_labels,
                use_guardrail=use_guardrail,
            )
        return combined_trace

    @staticmethod
    def _indexed_stage_groups(
        *,
        stage_iterations: list[IndexedStageIteration],
        bm25_specs: list[IndexedSpec],
        graph_regex_specs: list[IndexedSpec],
    ) -> list[tuple[list[IndexedStageIteration], list[IndexedSpec], bool]]:
        """Pair both retriever groups with the same language/query iterations.

        BM25 runs all its specs together per invocation; Graph/Regex run one spec
        at a time over the shared per-language iterations.
        """
        return [
            (stage_iterations, bm25_specs, False),
            (stage_iterations, graph_regex_specs, True),
        ]

    def run_with_shape_mode(
        self,
        mySession: Session,
        *,
        indexed_specs: list[IndexedSpec],
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        file_filter: dict[str, Any] | None,
        shape_queries: bool,
    ) -> IndexedStageResult:
        """Run indexed retrieval with the requested query-shaping mode.

        Original-language searches disable shaping; restore the previous mode
        after the run, including when planning or retrieval fails.
        """
        previous_shape_queries = self._state.shape_queries
        self._state.shape_queries = bool(shape_queries)
        try:
            return self._run_indexed_retrieval_stages(
                mySession,
                indexed_specs=indexed_specs,
                main_retrieval_query=main_retrieval_query,
                secondary_guardrail_query=secondary_guardrail_query,
                use_guardrail=use_guardrail,
                file_filter=file_filter,
            )
        finally:
            self._state.shape_queries = previous_shape_queries
