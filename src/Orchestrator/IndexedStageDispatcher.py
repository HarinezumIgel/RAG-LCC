"""Dispatch indexed query variants and merge their retriever results."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

from Globals.Session import Session
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorTypes import (INDEXED_RETRIEVER_LABELS,
                                            IndexedSpec, IndexedStageIteration)

if TYPE_CHECKING:
    from Chat.RagRetrievalContext import RagRetrievalContext


class IndexedStageDispatcher:
    """Run one group of indexed retrievers using explicitly supplied dependencies.

    The dispatcher does not own flow or turn state. Its caller supplies the
    planned invocations and decides whether individual dispatch traces are
    suppressed after a combined trace has already been written.
    """

    def __init__(
        self,
        retriever: RagRetrievalContext,
        helper: OrchestratorHelper,
        messages: OrchestratorMessages,
        normalize_language: Callable[[Any], str | None],
        language_from_filter: Callable[[dict[str, Any] | None], str | None],
    ) -> None:
        """Set up dispatch of planned indexed queries to local retrievers.

        Uses the retriever to execute stages, the merge helper to combine
        variants, and messages to report progress. The language callbacks
        normalize each invocation's language or derive it from its file filter.
        """
        self._retriever = retriever
        self._helper = helper
        self._messages = messages
        self._normalize_language = normalize_language
        self._language_from_filter = language_from_filter

    def run_specs(
        self,
        mySession: Session,
        *,
        indexed_specs: list[IndexedSpec],
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        file_filter: dict[str, Any] | None,
    ) -> tuple[dict[str, list[Any]], int, int]:
        """Run an indexed spec group and return a complete result map and counts.

        Empty groups skip the retriever entirely. For nonempty groups, missing
        result labels are represented by empty lists; retrieval errors propagate.
        """
        if not indexed_specs:
            empty_docs: dict[str, list[Any]] = {
                label: [] for label in INDEXED_RETRIEVER_LABELS
            }
            return empty_docs, 0, 0

        stage_docs, guardrail_retrieval_hit_count, main_retrieval_hit_count = (
            self._retriever.run_indexed_local_retrievers(
                mySession,
                indexed_specs=indexed_specs,
                main_retrieval_query=main_retrieval_query,
                secondary_guardrail_query=secondary_guardrail_query,
                use_guardrail=use_guardrail,
                file_filter=file_filter,
            )
        )
        normalized_docs: dict[str, list[Any]] = {
            label: list(stage_docs.get(label, [])) for label in INDEXED_RETRIEVER_LABELS
        }
        return normalized_docs, guardrail_retrieval_hit_count, main_retrieval_hit_count

    def _stage_iteration_values(
        self, stage_iteration: IndexedStageIteration
    ) -> tuple[str | None, dict[str, Any] | None, str, str]:
        """Read a shared iteration, falling back to its filter for language."""
        stage_file_filter = stage_iteration.file_filter
        stage_language_bucket = self._normalize_language(
            stage_iteration.language_bucket
        )
        if stage_language_bucket is None:
            stage_language_bucket = self._language_from_filter(stage_file_filter)
        return (
            stage_language_bucket,
            stage_file_filter,
            stage_iteration.main_retrieval_query,
            stage_iteration.secondary_guardrail_query,
        )

    def run_stage_group(
        self,
        mySession: Session,
        *,
        stage_iterations: list[IndexedStageIteration],
        specs: list[IndexedSpec],
        use_guardrail: bool,
        dispatch_per_spec: bool,
        suppress_dispatch_trace: bool,
    ) -> tuple[dict[str, list[Any]], int, int]:
        """Dispatch shared query iterations and aggregate documents and counts.

        BM25 specs run together per invocation; Graph/Regex specs run separately.
        Alternate query hits keep their best weighted reciprocal rank, so
        repeated alternatives cannot outvote the original.
        """
        merged_docs: dict[str, list[Any]] = {
            label: [] for label in INDEXED_RETRIEVER_LABELS
        }
        if not specs or not stage_iterations:
            return merged_docs, 0, 0

        total_guardrail_retrieval_hit_count = 0
        total_main_retrieval_hit_count = 0
        ranked_results: dict[str, list[tuple[list[Any], float]]] = {
            label: [] for label in INDEXED_RETRIEVER_LABELS
        }
        for stage_iteration in stage_iterations:
            (
                stage_language_bucket,
                stage_file_filter,
                stage_primary_query,
                stage_guardrail_query,
            ) = self._stage_iteration_values(stage_iteration)
            spec_groups = [[spec] for spec in specs] if dispatch_per_spec else [specs]
            weight = 0.9 if stage_iteration.is_alternate else 1.0
            for stage_specs in spec_groups:
                if not stage_specs:
                    continue
                _flow_context = FlowVisionalizer.set_context(
                    mySession,
                    variant="alternate" if stage_iteration.is_alternate else "main",
                )
                try:
                    (
                        stage_docs,
                        stage_guardrail_retrieval_hit_count,
                        stage_main_retrieval_hit_count,
                    ) = self._dispatch_specs(
                        mySession,
                        stage_specs=stage_specs,
                        language_bucket=stage_language_bucket,
                        file_filter=stage_file_filter,
                        main_retrieval_query=stage_primary_query,
                        secondary_guardrail_query=stage_guardrail_query,
                        use_guardrail=use_guardrail,
                        suppress_dispatch_trace=suppress_dispatch_trace,
                    )
                finally:
                    FlowVisionalizer.restore_context(mySession, _flow_context)
                for label, docs in stage_docs.items():
                    ranked_results[label].append((docs, weight))
                merged_docs = self._helper.merge_indexed_stage_docs(
                    merged_docs, stage_docs
                )
                (
                    total_guardrail_retrieval_hit_count,
                    total_main_retrieval_hit_count,
                ) = self._retriever.accumulate_retrieval_hit_counts(
                    total_guardrail_retrieval_hit_count,
                    total_main_retrieval_hit_count,
                    stage_guardrail_retrieval_hit_count,
                    stage_main_retrieval_hit_count,
                )

        if any(iteration.is_alternate for iteration in stage_iterations):
            FlowVisionalizer.print_label(mySession, "F28", "started")
            merged_docs = self._merge_alternate_variants(mySession, ranked_results)
        return (
            merged_docs,
            total_guardrail_retrieval_hit_count,
            total_main_retrieval_hit_count,
        )

    def _dispatch_specs(
        self,
        mySession: Session,
        *,
        stage_specs: list[IndexedSpec],
        language_bucket: str | None,
        file_filter: dict[str, Any] | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        suppress_dispatch_trace: bool,
    ) -> tuple[dict[str, list[Any]], int, int]:
        """Run one query and emit per-retriever traces unless already combined."""
        dispatch_scope = "/".join(str(spec[0]) for spec in stage_specs)
        if not suppress_dispatch_trace:
            self._messages.trace_query_dispatch(
                mySession,
                retriever_scope=dispatch_scope,
                language_bucket=language_bucket,
                main_retrieval_query=main_retrieval_query,
                secondary_guardrail_query=secondary_guardrail_query,
                use_guardrail=use_guardrail,
            )
        stage_docs, guardrail_retrieval_hit_count, main_retrieval_hit_count = (
            self.run_specs(
                mySession,
                indexed_specs=stage_specs,
                main_retrieval_query=main_retrieval_query,
                secondary_guardrail_query=secondary_guardrail_query,
                use_guardrail=use_guardrail and bool(secondary_guardrail_query),
                file_filter=file_filter,
            )
        )
        self._messages.debug_query_step(
            mySession,
            f"Step 6: retriever={dispatch_scope}; language={language_bucket}; "
            f"query={main_retrieval_query!r}; "
            f"hits={ {label: len(docs) for label, docs in stage_docs.items()} }",
        )
        return stage_docs, guardrail_retrieval_hit_count, main_retrieval_hit_count

    def _merge_alternate_variants(
        self,
        mySession: Session,
        ranked_results: dict[str, list[tuple[list[Any], float]]],
    ) -> dict[str, list[Any]]:
        """Rank each retriever's variants by their best weighted reciprocal rank."""
        rrf_k = float(
            getattr(getattr(self._retriever, "bm25_retriever", None), "rrf_k", 60)
        )
        merged_docs = {
            label: self._helper.merge_ranked_variants(ranked_lists, rrf_k=rrf_k)
            for label, ranked_lists in ranked_results.items()
        }
        self._messages.debug_query_step(
            mySession,
            "Step 7: merged indexed variants by best weighted reciprocal rank "
            f"(original=1.0, alternate=0.9); unique hits="
            f"{ {label: len(docs) for label, docs in merged_docs.items()} }",
        )
        return merged_docs
