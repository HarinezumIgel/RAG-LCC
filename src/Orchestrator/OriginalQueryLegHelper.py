"""Merge and record results from the original-language retrieval leg."""

from __future__ import annotations

from typing import Any

from Globals.Session import Session
from Gui.Colors import BRIGHT_MAGENTA
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorTypes import IndexedStageResult, OriginalQueryLeg


class OriginalQueryLegHelper:
    """Merge native-language results and record their contribution to the turn.

    Retrieval itself remains the pipeline's responsibility. The helper owns no
    turn state: each call receives the current session, results and leg settings.
    """

    def __init__(
        self, helper: OrchestratorHelper, messages: OrchestratorMessages
    ) -> None:
        """Set up result merging for the original-language retrieval leg.

        The helper merges native-language hits with primary results, counts new
        and overlapping documents, and reports the leg's contribution. Retrieval
        itself is performed by the local pipeline.
        """
        self._helper = helper
        self._messages = messages

    def merge_native_vector_leg(
        self,
        mySession: Session,
        *,
        vector_docs: list[Any],
        native_vector_docs: list[Any],
        original_language_retrieval_leg: OriginalQueryLeg,
    ) -> tuple[list[Any], dict[str, int]]:
        """Merge native vector hits into the primary vector results.

        Preserve the primary ordering and report how many native hits were new
        or overlapped existing chunks. Only enabled legs produce a status line.
        """
        merged_vector_docs, added, overlap = self._helper.merge_docs_with_native_leg(
            base_docs=vector_docs,
            native_docs=native_vector_docs,
            source_marker="VectorRaw",
        )
        if original_language_retrieval_leg.enabled:
            self._messages.write_retrieval_orchestration(
                severity="I",
                message=(
                    "original-language vector merge "
                    f"added={added} overlap={overlap} "
                    f"total_vector={len(merged_vector_docs)}"
                ),
                color=BRIGHT_MAGENTA,
                mySession=mySession,
            )
        return merged_vector_docs, {
            "vector_hits": len(native_vector_docs),
            "vector_added": added,
            "vector_overlap": overlap,
        }

    def merge_native_indexed_leg(
        self,
        mySession: Session,
        indexed_stage_result: IndexedStageResult,
        native_stage_result: IndexedStageResult | None,
    ) -> tuple[dict[str, list[Any]], dict[str, int]]:
        """Merge native-language BM25/Graph/Regex hits into the indexed results.

        Returns the merged docs keyed by ``bm25``/``graph``/``regex`` and the
        ``<name>_hits/_added/_overlap`` counters expected by
        ``store_original_query_leg_stats``. When the native indexed stage was
        skipped, preserve the base results and record zero native contributions.
        """
        merged: dict[str, list[Any]] = {}
        stats: dict[str, int] = {}
        for name, marker in (
            ("bm25", "BM25Raw"),
            ("graph", "GraphRaw"),
            ("regex", "RegexRaw"),
        ):
            base_docs = list(getattr(indexed_stage_result, f"{name}_docs"))
            if native_stage_result is None:
                merged[name] = base_docs
                stats.update(
                    {f"{name}_hits": 0, f"{name}_added": 0, f"{name}_overlap": 0}
                )
                continue
            native_docs = getattr(native_stage_result, f"{name}_docs")
            merged[name], added, overlap = self._helper.merge_docs_with_native_leg(
                base_docs=base_docs,
                native_docs=native_docs,
                source_marker=marker,
            )
            stats.update(
                {
                    f"{name}_hits": len(native_docs),
                    f"{name}_added": added,
                    f"{name}_overlap": overlap,
                }
            )

        if native_stage_result is not None:
            summary = " ".join(
                f"{name}(h={stats[f'{name}_hits']},a={stats[f'{name}_added']},"
                f"o={stats[f'{name}_overlap']})"
                for name in ("bm25", "graph", "regex")
            )
            self._messages.write_retrieval_orchestration(
                severity="I",
                message=f"original-language indexed merge {summary}",
                color=BRIGHT_MAGENTA,
                mySession=mySession,
            )
        return merged, stats

    @staticmethod
    def store_original_query_leg_stats(
        mySession: Session,
        *,
        original_language_retrieval_leg: OriginalQueryLeg,
        vector_hits: int,
        vector_added: int,
        vector_overlap: int,
        bm25_hits: int = 0,
        bm25_added: int = 0,
        bm25_overlap: int = 0,
        graph_hits: int = 0,
        graph_added: int = 0,
        graph_overlap: int = 0,
        regex_hits: int = 0,
        regex_added: int = 0,
        regex_overlap: int = 0,
    ) -> None:
        """Persist the leg decision and per-retriever merge counts for this turn.

        Counts distinguish all native hits from newly added and overlapping
        chunks, including zeros for retrievers that did not run.
        """
        mySession.original_language_retrieval_leg_enabled = bool(original_language_retrieval_leg.enabled)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_query = original_language_retrieval_leg.query  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_language = original_language_retrieval_leg.language_bucket  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_reason = original_language_retrieval_leg.reason  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_vector_hits = int(vector_hits)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_vector_added = int(vector_added)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_vector_overlap = int(vector_overlap)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_bm25_hits = int(bm25_hits)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_bm25_added = int(bm25_added)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_bm25_overlap = int(bm25_overlap)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_graph_hits = int(graph_hits)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_graph_added = int(graph_added)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_graph_overlap = int(graph_overlap)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_regex_hits = int(regex_hits)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_regex_added = int(regex_added)  # type: ignore[attr-defined]
        mySession.original_language_retrieval_leg_regex_overlap = int(regex_overlap)  # type: ignore[attr-defined]
