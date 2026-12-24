"""Coordinate the local retrieval stages for one orchestrator."""

from __future__ import annotations

from functools import partial
from typing import TYPE_CHECKING, Any, Callable, cast

from Commons.Exceptions import ConfigurationError, QueryTranslationError
from Globals.Session import Session
from Gui.Colors import BRIGHT_MAGENTA, CYAN, WHITE
from Helpers.DebugHelper import DebugHelper
from Helpers.Helpers import (RETRIEVAL_TEXT_PREVIEW_LENGTH, chunk_id_for_print,
                             retrieval_text_preview, truncate_for_print)
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.IndexedRetrievalExecutor import IndexedRetrievalExecutor
from Orchestrator.IndexedRetrievalPlanner import IndexedRetrievalPlanner
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorTypes import (GuardrailInputs, IndexedSpec,
                                            IndexedStageResult,
                                            IndexedStageState, LocalDocs,
                                            LocalStageInputs, LocalStageResult,
                                            OriginalQueryLeg,
                                            PostGatePipelineInputs,
                                            StageExecutionGates,
                                            VectorStageResult)
from Orchestrator.OriginalQueryLegHelper import OriginalQueryLegHelper
from Retrievers.BM25Retriever import BM25Retriever

if TYPE_CHECKING:
    from Chat.RagRetrievalContext import RagRetrievalContext


class LocalRetrievalPipeline:
    """Run local stages using explicitly supplied per-orchestrator dependencies.

    The orchestrator configures flow flags for each turn. The indexed planner
    and executor share their state with this pipeline; no dependencies are global.
    """

    def __init__(
        self,
        retriever: RagRetrievalContext,
        helper: OrchestratorHelper,
        messages: OrchestratorMessages,
        original_language_retrieval_leg_helper: OriginalQueryLegHelper,
        indexed_state: IndexedStageState,
        indexed_planner: IndexedRetrievalPlanner,
        indexed_executor: IndexedRetrievalExecutor,
        resolve_guardrail: Callable[[str, str], GuardrailInputs],
        resolve_original_leg: Callable[[Session, str, str], OriginalQueryLeg],
        apply_original_leg_gate: Callable[[OriginalQueryLeg, bool], OriginalQueryLeg],
    ) -> None:
        """Bind retrieval services and decision callbacks to this pipeline.

        Mutable flow flags and rerank queries belong to this instance. Indexed
        iteration state is shared explicitly with the planner and executor.
        """
        self._rag_chat_impl = retriever
        self.orchestratorHelper = helper
        self.orchestratorMessages = messages
        self.originalQueryLegHelper = original_language_retrieval_leg_helper
        self.indexedStageState = indexed_state
        self.indexedRetrievalPlanner = indexed_planner
        self.indexedRetrievalExecutor = indexed_executor
        self._resolve_guardrail_inputs = resolve_guardrail
        self._resolve_original_query_leg = resolve_original_leg
        self._apply_original_leg_flow_gate = apply_original_leg_gate
        self.flow_enable_indexed_query_shaping = True
        self.flow_enable_original_language_vector_leg = True
        self.flow_enable_vector_retriever = True
        self.flow_enable_hyde_retriever = False
        self.flow_enable_bm25_retriever = True
        self.flow_enable_graph_retriever = True
        self.flow_enable_regex_retriever = True
        self.respect_legacy_retrieve_mode = True
        self.rerank_language_queries: list[dict[str, Any]] = []

    def _run_vector_stage(
        self,
        mySession: Session,
        *,
        vector_enabled: bool,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        alternate_queries: list[str],
    ) -> VectorStageResult:
        """Run vector retrieval stage and return docs plus top-k counters."""
        vector_weight = float(
            mySession.vector_weight if mySession.vector_weight is not None else 1.0
        )
        if not vector_enabled or vector_weight == 0.0:
            return VectorStageResult(
                vector_docs=[],
                guardrail_retrieval_hit_count=0,
                main_retrieval_hit_count=0,
                alternate_queries=[],
            )

        self.orchestratorMessages.emit_vector_query_language_flow(mySession)

        self.orchestratorMessages.trace_query_dispatch(
            mySession,
            retriever_scope="Vector",
            language_bucket=None,
            main_retrieval_query=main_retrieval_query,
            secondary_guardrail_query=secondary_guardrail_query,
            use_guardrail=use_guardrail,
            include_language=False,
        )

        return self._rag_chat_impl.run_vector_retriever_with_guardrail(
            mySession=mySession,
            main_retrieval_query=main_retrieval_query,
            secondary_guardrail_query=secondary_guardrail_query,
            use_guardrail=use_guardrail,
            alternate_queries=alternate_queries,
        )

    def _resolve_local_stage_inputs(
        self,
        mySession: Session,
        *,
        retrieve_mode: str | None,
        main_retrieval_query: str,
        alternate_queries: list[str],
        flow_translation_source_query: str,
        resolved_guardrail: GuardrailInputs | None,
    ) -> LocalStageInputs:
        """Resolve local stage flags, queries, and shared filters once.

        Direct calls may further restrict the flow flags using the legacy
        retrieval mode. Post-gate calls already have resolved flow settings.
        """
        vector_enabled = bool(self.flow_enable_vector_retriever)
        bm25_enabled = bool(self.flow_enable_bm25_retriever)
        graph_enabled = bool(self.flow_enable_graph_retriever)
        regex_enabled = bool(self.flow_enable_regex_retriever)

        # Backward compatibility: legacy seams may still pass retrieve_mode.
        mode_text = str(retrieve_mode or "").strip().upper()
        if mode_text and self.respect_legacy_retrieve_mode:
            (
                vector_mode_enabled,
                bm25_mode_enabled,
                graph_mode_enabled,
                regex_mode_enabled,
            ) = self._rag_chat_impl.mode_flags_for_local_retrievers(mode_text)
            vector_enabled = bool(vector_enabled and vector_mode_enabled)
            bm25_enabled = bool(bm25_enabled and bm25_mode_enabled)
            graph_enabled = bool(graph_enabled and graph_mode_enabled)
            regex_enabled = bool(regex_enabled and regex_mode_enabled)

        guardrail_inputs = resolved_guardrail
        if guardrail_inputs is None:
            guardrail_inputs = self._resolve_guardrail_inputs(
                main_retrieval_query, flow_translation_source_query
            )

        original_language_retrieval_leg = self._resolve_original_query_leg(
            mySession,
            guardrail_inputs.main_retrieval_query,
            guardrail_inputs.secondary_guardrail_query,
        )
        original_language_retrieval_leg = self._apply_original_leg_flow_gate(
            original_language_retrieval_leg,
            self.flow_enable_original_language_vector_leg,
        )

        return LocalStageInputs(
            vector_enabled=vector_enabled,
            bm25_enabled=bm25_enabled,
            graph_enabled=graph_enabled,
            regex_enabled=regex_enabled,
            indexed_query_shaping=bool(self.flow_enable_indexed_query_shaping),
            main_retrieval_query=guardrail_inputs.main_retrieval_query,
            secondary_guardrail_query=guardrail_inputs.secondary_guardrail_query,
            use_guardrail=guardrail_inputs.use_guardrail,
            alternate_queries=list(alternate_queries),
            file_filter=self._rag_chat_impl.resolve_file_filter(mySession),
            original_language_retrieval_leg=original_language_retrieval_leg,
        )

    def _run_local_retrieval_stages(
        self,
        mySession: Session,
        *,
        local_inputs: LocalStageInputs,
    ) -> LocalStageResult:
        """Validate the shared query matrix before executing any local searches.

        The previous prepared iterations and shaping mode are restored even
        if planning or retrieval fails, so a nested stage keeps its own state.
        """
        previous = self.indexedStageState.prepared_iterations
        previous_shape = self.indexedStageState.shape_queries
        self.rerank_language_queries = []
        with self.orchestratorMessages.deferred_indexed_status():
            try:
                indexed_enabled = any(
                    enabled and getattr(mySession, weight_field, None) != 0.0
                    for enabled, weight_field in [
                        (local_inputs.bm25_enabled, "bm25_weight"),
                        (local_inputs.graph_enabled, "graph_weight"),
                        (local_inputs.regex_enabled, "regex_weight"),
                    ]
                )
                if indexed_enabled:
                    self.indexedStageState.shape_queries = (
                        local_inputs.indexed_query_shaping
                    )
                    self.indexedStageState.prepared_iterations = (
                        self.indexedRetrievalPlanner.indexed_stage_iterations(
                            mySession,
                            file_filter=local_inputs.file_filter,
                            main_retrieval_query=local_inputs.main_retrieval_query,
                            secondary_guardrail_query=(
                                local_inputs.secondary_guardrail_query
                                if local_inputs.use_guardrail
                                else ""
                            ),
                        )
                    )
                    self.rerank_language_queries = [
                        {
                            "language": self.indexedRetrievalPlanner.normalize_language_bucket(
                                iteration.language_bucket
                            )
                            or "N/A",
                            "query": iteration.main_retrieval_query,
                        }
                        for iteration in self.indexedStageState.prepared_iterations
                        if iteration.main_retrieval_query.strip()
                        and not iteration.is_alternate
                    ]
                    if (
                        not self.indexedStageState.prepared_iterations
                        and not local_inputs.vector_enabled
                        and not self.flow_enable_hyde_retriever
                        and not getattr(mySession, "web_search", False)
                    ):
                        message = "No usable indexed language queries or vector/web retrieval paths remain."
                        self.orchestratorMessages.write_retrieval_orchestration(
                            severity="E", message=message
                        )
                        raise QueryTranslationError(message)
                return self._execute_local_retrieval_stages(
                    mySession, local_inputs=local_inputs
                )
            finally:
                self.indexedStageState.prepared_iterations = previous
                self.indexedStageState.shape_queries = previous_shape

    def _execute_local_retrieval_stages(
        self,
        mySession: Session,
        *,
        local_inputs: LocalStageInputs,
    ) -> LocalStageResult:
        """Run vector, indexed, and native-language legs and merge their results.

        Accumulate guardrail top-k counters from the primary vector and indexed
        legs; native-language results are recorded separately.
        """
        guardrail_retrieval_hit_count: int = 0
        main_retrieval_hit_count: int = 0

        vector_stage_result = self._run_vector_stage(
            mySession,
            vector_enabled=local_inputs.vector_enabled,
            main_retrieval_query=local_inputs.main_retrieval_query,
            secondary_guardrail_query=local_inputs.secondary_guardrail_query,
            use_guardrail=local_inputs.use_guardrail,
            alternate_queries=local_inputs.alternate_queries,
        )
        alternate_queries_used = cast(
            list[str],
            getattr(vector_stage_result, "alternate_queries", None) or [],
        )
        self.orchestratorMessages.emit_vector_alternate_queries_status(
            alternate_queries=alternate_queries_used,
        )
        guardrail_retrieval_hit_count, main_retrieval_hit_count = (
            self._rag_chat_impl.accumulate_retrieval_hit_counts(
                guardrail_retrieval_hit_count,
                main_retrieval_hit_count,
                vector_stage_result.guardrail_retrieval_hit_count,
                vector_stage_result.main_retrieval_hit_count,
            )
        )
        native_vector_docs = self._run_original_query_vector_leg(
            mySession,
            vector_enabled=local_inputs.vector_enabled,
            original_language_retrieval_leg=local_inputs.original_language_retrieval_leg,
        )
        if (
            local_inputs.original_language_retrieval_leg.enabled
            and local_inputs.vector_enabled
        ):
            FlowVisionalizer.print_label(mySession, "F27", "started", variant="Vector")
        merged_vector_docs, native_vector_stats = (
            self.originalQueryLegHelper.merge_native_vector_leg(
                mySession,
                vector_docs=vector_stage_result.vector_docs,
                native_vector_docs=native_vector_docs,
                original_language_retrieval_leg=local_inputs.original_language_retrieval_leg,
            )
        )

        indexed_specs = self._rag_chat_impl.indexed_retriever_specs(
            mySession,
            bm25_enabled=local_inputs.bm25_enabled,
            graph_enabled=local_inputs.graph_enabled,
            regex_enabled=local_inputs.regex_enabled,
        )
        indexed_stage_result = self.indexedRetrievalExecutor.run_with_shape_mode(
            mySession,
            indexed_specs=indexed_specs,
            main_retrieval_query=local_inputs.main_retrieval_query,
            secondary_guardrail_query=local_inputs.secondary_guardrail_query,
            use_guardrail=local_inputs.use_guardrail,
            file_filter=local_inputs.file_filter,
            shape_queries=local_inputs.indexed_query_shaping,
        )
        guardrail_retrieval_hit_count, main_retrieval_hit_count = (
            self._rag_chat_impl.accumulate_retrieval_hit_counts(
                guardrail_retrieval_hit_count,
                main_retrieval_hit_count,
                indexed_stage_result.guardrail_retrieval_hit_count,
                indexed_stage_result.main_retrieval_hit_count,
            )
        )

        native_indexed_stage_result = self._run_original_query_indexed_leg(
            mySession,
            original_language_retrieval_leg=local_inputs.original_language_retrieval_leg,
            indexed_specs=indexed_specs,
            file_filter=local_inputs.file_filter,
        )
        if native_indexed_stage_result is not None:
            FlowVisionalizer.print_label(mySession, "F27", "started", variant="indexed")
        merged_indexed_docs, native_indexed_stats = (
            self.originalQueryLegHelper.merge_native_indexed_leg(
                mySession,
                indexed_stage_result,
                native_indexed_stage_result,
            )
        )
        self.originalQueryLegHelper.store_original_query_leg_stats(
            mySession,
            original_language_retrieval_leg=local_inputs.original_language_retrieval_leg,
            **native_vector_stats,
            **native_indexed_stats,
        )

        return LocalStageResult(
            local_docs=LocalDocs(
                vector_docs=merged_vector_docs,
                bm25_docs=merged_indexed_docs["bm25"],
                graph_docs=merged_indexed_docs["graph"],
                regex_docs=merged_indexed_docs["regex"],
            ),
            guardrail_retrieval_hit_count=guardrail_retrieval_hit_count,
            main_retrieval_hit_count=main_retrieval_hit_count,
        )

    def _run_original_query_vector_leg(
        self,
        mySession: Session,
        *,
        vector_enabled: bool,
        original_language_retrieval_leg: OriginalQueryLeg,
    ) -> list[Any]:
        """Retrieve the original-language query without guardrail or alternates.

        A disabled original leg returns no documents. When vector retrieval is
        disabled, emit the existing skip status instead of dispatching a query.
        """
        if not original_language_retrieval_leg.enabled:
            return []
        if not vector_enabled:
            self.orchestratorMessages.write_retrieval_orchestration(
                severity="I",
                message=(
                    "original-language vector leg skipped "
                    "(vector retriever disabled by flow, mode, or weight)"
                ),
                color=BRIGHT_MAGENTA,
                mySession=mySession,
            )
            return []

        self.orchestratorMessages.trace_query_dispatch(
            mySession,
            retriever_scope="VectorRaw",
            language_bucket=original_language_retrieval_leg.language_bucket,
            main_retrieval_query=original_language_retrieval_leg.query,
            secondary_guardrail_query="",
            use_guardrail=False,
            include_language=True,
        )
        _flow_context = FlowVisionalizer.set_context(mySession, leg="original")
        try:
            result = self._rag_chat_impl.run_vector_retriever_with_guardrail(
                mySession=mySession,
                main_retrieval_query=original_language_retrieval_leg.query,
                secondary_guardrail_query="",
                use_guardrail=False,
                alternate_queries=[],
            )
        finally:
            FlowVisionalizer.restore_context(mySession, _flow_context)
        native_docs = result.vector_docs
        self.orchestratorMessages.write_retrieval_orchestration(
            severity="I",
            message=(
                "original-language vector leg completed "
                f"lang={original_language_retrieval_leg.language_bucket or 'unknown'} "
                f"hits={len(native_docs)}"
            ),
            color=BRIGHT_MAGENTA,
            mySession=mySession,
        )
        return native_docs

    def _run_original_query_indexed_leg(
        self,
        mySession: Session,
        *,
        original_language_retrieval_leg: OriginalQueryLeg,
        indexed_specs: list[IndexedSpec],
        file_filter: dict[str, Any] | None,
    ) -> IndexedStageResult | None:
        """Dispatch the original query unchanged to enabled indexed retrievers.

        Restrict the filter to the original language and disable query shaping
        and guardrails. Return None if the leg or all indexed retrievers are off.
        """
        if not original_language_retrieval_leg.enabled:
            return None
        if not any(spec[1] and spec[2] != 0.0 for spec in indexed_specs):
            self.orchestratorMessages.write_retrieval_orchestration(
                severity="I",
                message=(
                    "original-language indexed leg skipped "
                    "(no indexed retriever enabled by flow, mode, or weight)"
                ),
                color=BRIGHT_MAGENTA,
                mySession=mySession,
            )
            return None

        native_file_filter = self.indexedRetrievalPlanner.build_indexed_stage_filter(
            file_filter,
            original_language_retrieval_leg.language_bucket,
        )
        _flow_context = FlowVisionalizer.set_context(mySession, leg="original")
        try:
            return self.indexedRetrievalExecutor.run_with_shape_mode(
                mySession,
                indexed_specs=indexed_specs,
                main_retrieval_query=original_language_retrieval_leg.query,
                secondary_guardrail_query="",
                use_guardrail=False,
                file_filter=native_file_filter,
                shape_queries=False,
            )
        finally:
            FlowVisionalizer.restore_context(mySession, _flow_context)

    def _store_guardrail_hit_counts_if_enabled(
        self,
        mySession: Session,
        *,
        use_guardrail: bool,
        guardrail_retrieval_hit_count: int,
        main_retrieval_hit_count: int,
    ) -> None:
        """Persist guardrail top-k counters only when guardrail execution is active."""
        if not use_guardrail:
            return
        self._rag_chat_impl.store_guardrail_retrieval_hit_counts(
            mySession,
            guardrail_retrieval_hit_count=guardrail_retrieval_hit_count,
            main_retrieval_hit_count=main_retrieval_hit_count,
        )

    def run_local_docs_stage(
        self,
        mySession: Session,
        *,
        retrieve_mode: str | None,
        main_retrieval_query: str,
        alternate_queries: list[str],
        flow_translation_source_query: str,
        resolved_guardrail: GuardrailInputs | None,
    ) -> LocalDocs:
        """Run local stages end-to-end and return assembled local docs.

        Split turns fan out through the same stage implementation. Persist
        top-k counts only when the resolved guardrail leg was enabled.
        """
        local_inputs = self._resolve_local_stage_inputs(
            mySession,
            retrieve_mode=retrieve_mode,
            main_retrieval_query=main_retrieval_query,
            alternate_queries=alternate_queries,
            flow_translation_source_query=flow_translation_source_query,
            resolved_guardrail=resolved_guardrail,
        )
        mode = str(retrieve_mode or "").strip().upper()
        hyde_allowed = self.flow_enable_hyde_retriever
        if self.respect_legacy_retrieve_mode and mode:
            hyde_allowed = (
                hyde_allowed
                and self._rag_chat_impl.mode_flags_for_local_retrievers(mode)[0]
            )
        show_comparison = bool(
            hyde_allowed and DebugHelper.check_session(mySession, 3000)
        )
        mySession.vector_hyde_search_queries = set() if show_comparison else None
        mySession.vector_hyde_search_languages = set() if show_comparison else None
        local_stage_result = (
            self._run_split_local_stages(mySession, local_inputs)
            if getattr(mySession, "keyword_action_split", None) is not None
            else self._run_local_retrieval_stages(mySession, local_inputs=local_inputs)
        )

        local_stage_result.local_docs.hyde_enabled = bool(hyde_allowed)
        if hyde_allowed:
            language_legs: list[tuple[str, dict[str, Any] | None]] = []
            translate_legs = bool(
                local_inputs.indexed_query_shaping
                and self.indexedStageState.enable_translation
            )
            if translate_legs:
                try:
                    language_legs = self.indexedRetrievalPlanner.hyde_language_legs(
                        mySession, local_inputs.file_filter
                    )
                except ConfigurationError:
                    raise
                except Exception as exc:
                    self.orchestratorMessages.write(
                        "W",
                        "HyDE",
                        f"Language discovery failed ({type(exc).__name__}); multilingual coverage is incomplete.",
                    )
            local_stage_result.local_docs.hyde_docs = (
                self._rag_chat_impl.hyde_retriever.retrieve(
                    mySession,
                    local_inputs.main_retrieval_query,
                    language_legs,
                    translate_legs=translate_legs,
                )
            )
            if show_comparison:
                self._print_vector_hyde_comparison(
                    local_stage_result.local_docs, mySession
                )
            split = getattr(mySession, "keyword_action_split", None)
            if split is not None:
                for doc in local_stage_result.local_docs.hyde_docs:
                    ids = mySession.keyword_action_query_ids.setdefault(
                        self.orchestratorHelper.doc_identity(doc), []
                    )
                    for query_id in range(len(split.retrieval_queries)):
                        if query_id not in ids:
                            ids.append(query_id)

        self._store_guardrail_hit_counts_if_enabled(
            mySession,
            use_guardrail=local_inputs.use_guardrail,
            guardrail_retrieval_hit_count=local_stage_result.guardrail_retrieval_hit_count,
            main_retrieval_hit_count=local_stage_result.main_retrieval_hit_count,
        )

        if DebugHelper.check_session(mySession, 3320):
            mySession.debug(
                [
                    "retrieval_queries_used",
                    "guardrail_retrieval_hit_count",
                    "main_retrieval_hit_count",
                    "original_language_retrieval_leg_reason",
                    "keyword_action_local_needs",
                    "keyword_action_keyword_leg",
                ],
                context="local retrieval",
            )

        return local_stage_result.local_docs

    def _print_vector_hyde_comparison(
        self, local_docs: LocalDocs, session: Session
    ) -> None:
        """Compare pre-fusion candidate identities and ranks across both lists."""
        languages = set(session.vector_hyde_search_languages or ())
        for query in session.vector_hyde_search_queries or ():
            language, fallback, _, _, _, _ = (
                self._rag_chat_impl._fileUtils._detect_lang_iso(  # pyright: ignore[reportPrivateUsage]
                    query, installed_codes=set()
                )
            )
            languages.add("unknown" if fallback else language)
        language_label = ", ".join(sorted(languages)) or "none"
        vector: dict[str, tuple[int, Any]] = {}
        hyde: dict[str, tuple[int, Any]] = {}
        for docs, ranked in (
            (local_docs.vector_docs, vector),
            (local_docs.hyde_docs, hyde),
        ):
            for rank, doc in enumerate(docs, start=1):
                ranked.setdefault(BM25Retriever.fusion_document_key(doc), (rank, doc))

        vector_keys, hyde_keys = set(vector), set(hyde)
        write = partial(self.orchestratorMessages.write, color=CYAN, wrap=False)
        write(
            "I",
            "V / HyDE analysis",
            f"Pre-fusion unique chunks (search query languages: {language_label}): "
            f"V-only={len(vector_keys - hyde_keys)} "
            f"H-only={len(hyde_keys - vector_keys)} shared={len(vector_keys & hyde_keys)}",
            color=CYAN,
        )
        if not vector or not hyde:
            write(
                "I",
                "V / HyDE analysis",
                "An empty list may mean the retriever was disabled, skipped, failed, or found no candidates.",
            )
        if not vector and not hyde:
            return

        write(
            "I",
            "V / HyDE analysis",
            f"    Ranks {'are':>6} 1-based positions in the combined pre-fusion lists; - = not found.",
            color=CYAN,
        )
        header = (
            f"{'V':>5} {'H':>5}  {'Language':<10}  {'File':<30}  "
            f"{'Text':<{RETRIEVAL_TEXT_PREVIEW_LENGTH}}  Chunk ID"
        )
        write("I", "V / HyDE analysis", header)
        write("I", "V / HyDE analysis", "." * len(header))
        for key in dict.fromkeys((*vector, *hyde)):
            v_rank, v_doc = vector.get(key, (0, None))
            h_rank, h_doc = hyde.get(key, (0, None))
            doc = v_doc if v_doc is not None else h_doc
            metadata = doc.metadata
            language = truncate_for_print(
                str(metadata.get("Language") or "unknown"), 10
            )
            filename = truncate_for_print(
                str(metadata.get("FileName") or metadata.get("source") or "<unknown>"),
                30,
            )
            text = retrieval_text_preview(getattr(doc, "page_content", ""))
            write(
                "I",
                "V / HyDE analysis",
                f"{str(v_rank or '-'):>5} {str(h_rank or '-'):>5}  "
                f"{language:<10}  {filename:<30}  "
                f"{text:<{RETRIEVAL_TEXT_PREVIEW_LENGTH}}  {chunk_id_for_print(doc)}",
                color=WHITE,
            )

    def _run_split_local_stages(
        self, mySession: Session, local_inputs: LocalStageInputs
    ) -> LocalStageResult:
        """Reuse the existing local stages for each need; run safety-net legs once."""
        from dataclasses import replace

        split = mySession.keyword_action_split
        if split is None:
            raise ValueError("Split local retrieval requires validated decomposition")
        ranked: dict[str, list[tuple[list[Any], float]]] = {
            label: [] for label in ("vector", "bm25", "graph", "regex")
        }
        total_seed = 0
        total_final = 0
        language_queries: list[dict[str, Any]] = []
        original_leg_stats: dict[str, Any] = {}
        previous_alternates = self.indexedStageState.alternate_queries
        self.indexedStageState.alternate_queries = []
        try:
            for query_id, query in enumerate(split.retrieval_queries):
                # Fan out only the main local query. Guardrail and native legs
                # still belong to the original turn and must run only once.
                inputs = replace(
                    local_inputs,
                    main_retrieval_query=query,
                    alternate_queries=[],
                    use_guardrail=local_inputs.use_guardrail and query_id == 0,
                    secondary_guardrail_query=(
                        local_inputs.secondary_guardrail_query if query_id == 0 else ""
                    ),
                    original_language_retrieval_leg=(
                        local_inputs.original_language_retrieval_leg
                        if query_id == 0
                        else replace(
                            local_inputs.original_language_retrieval_leg,
                            enabled=False,
                            reason="already run for this turn",
                        )
                    ),
                )
                if DebugHelper.check_session(mySession, 3000):
                    self.orchestratorMessages.write(
                        "D",
                        "KeywordActionSplitter",
                        f"Local query_id={query_id}: {query!r}",
                    )
                _flow_context = FlowVisionalizer.set_context(
                    mySession, question=str(query_id + 1)
                )
                try:
                    result = self._run_local_retrieval_stages(
                        mySession, local_inputs=inputs
                    )
                finally:
                    FlowVisionalizer.restore_context(mySession, _flow_context)
                mySession.keyword_action_local_needs += 1
                if query_id == 0:
                    original_leg_stats = {
                        key: value
                        for key, value in vars(mySession).items()
                        if key.startswith("original_language_retrieval_leg_")
                    }
                language_queries.extend(self.rerank_language_queries)
                mySession.keyword_action_language_queries[query_id] = {
                    str(item["language"]): str(item["query"])
                    for item in self.rerank_language_queries
                }
                counts: dict[str, int] = {}
                for label in ranked:
                    docs: list[Any] = getattr(result.local_docs, f"{label}_docs")
                    counts[label] = len(docs)
                    ranked[label].append((docs, 1.0))
                    for doc in docs:
                        # Track associations outside document metadata so they
                        # remain turn-local and survive fusion of document copies.
                        identity = self.orchestratorHelper.doc_identity(doc)
                        ids = mySession.keyword_action_query_ids.setdefault(
                            identity, []
                        )
                        if query_id not in ids:
                            ids.append(query_id)
                total_seed += result.guardrail_retrieval_hit_count
                total_final += result.main_retrieval_hit_count
                if DebugHelper.check_session(mySession, 3000):
                    self.orchestratorMessages.write(
                        "D",
                        "KeywordActionSplitter",
                        f"query_id={query_id} hits: {counts}",
                    )

            if (
                split.key_words
                and local_inputs.bm25_enabled
                and mySession.bm25_weight != 0.0
            ):
                # The combined keyword leg has no single associated need.
                # Its additional chunks are scored against all needs later.
                keyword_query = " ".join(split.key_words)
                if DebugHelper.check_session(mySession, 3000):
                    self.orchestratorMessages.write(
                        "D",
                        "KeywordActionSplitter",
                        f"BM25 keyword query: {keyword_query!r}",
                    )
                keyword_inputs = replace(
                    local_inputs,
                    vector_enabled=False,
                    graph_enabled=False,
                    regex_enabled=False,
                    main_retrieval_query=keyword_query,
                    secondary_guardrail_query="",
                    use_guardrail=False,
                    alternate_queries=[],
                    original_language_retrieval_leg=replace(
                        local_inputs.original_language_retrieval_leg,
                        enabled=False,
                        reason="keyword leg",
                    ),
                )
                _flow_context = FlowVisionalizer.set_context(mySession, leg="keyword")
                try:
                    keywords = self._run_local_retrieval_stages(
                        mySession, local_inputs=keyword_inputs
                    )
                finally:
                    FlowVisionalizer.restore_context(mySession, _flow_context)
                mySession.keyword_action_keyword_leg = True
                ranked["bm25"].append((keywords.local_docs.bm25_docs, 1.0))
                total_final += keywords.main_retrieval_hit_count
        finally:
            self.indexedStageState.alternate_queries = previous_alternates
            self.rerank_language_queries = language_queries
            for key, value in original_leg_stats.items():
                setattr(mySession, key, value)
        rrf_k = self._rag_chat_impl.bm25_retriever.rrf_k
        FlowVisionalizer.print_label(mySession, "F29", "started")
        merged = {
            label: self.orchestratorHelper.merge_ranked_variants(lists, rrf_k=rrf_k)
            for label, lists in ranked.items()
        }
        return LocalStageResult(
            LocalDocs(
                merged["vector"], merged["bm25"], merged["graph"], merged["regex"]
            ),
            total_seed,
            total_final,
        )

    def run_local_pipeline_stage(
        self,
        mySession: Session,
        *,
        pipeline_inputs: PostGatePipelineInputs,
        stage_gates: StageExecutionGates,
    ) -> LocalDocs:
        """Execute or skip local retrieval and report its confidence event.

        Post-gate flow settings take precedence over the legacy retrieve mode.
        Restore the previous mode behavior even when local retrieval raises.
        """
        local_docs = LocalDocs([], [], [], [])
        if stage_gates.local_stage_enabled:
            self.orchestratorMessages.trace_stage(
                mySession,
                stage_name="retrieve local candidates",
                details=(f"mode={pipeline_inputs.retrieve_mode}"),
            )
            previous_mode_override_flag = self.respect_legacy_retrieve_mode
            self.respect_legacy_retrieve_mode = False
            try:
                local_docs = self.run_local_docs_stage(
                    mySession,
                    retrieve_mode=pipeline_inputs.retrieve_mode,
                    main_retrieval_query=pipeline_inputs.main_retrieval_query,
                    alternate_queries=pipeline_inputs.alternate_queries,
                    flow_translation_source_query=pipeline_inputs.flow_translation_source_query,
                    resolved_guardrail=pipeline_inputs.resolved_guardrail,
                )
            finally:
                self.respect_legacy_retrieve_mode = previous_mode_override_flag
            self.orchestratorMessages.trace(
                mySession,
                "local docs fetched "
                f"vector={len(local_docs.vector_docs)} "
                f"bm25={len(local_docs.bm25_docs)} "
                f"graph={len(local_docs.graph_docs)} regex={len(local_docs.regex_docs)} "
                f"hyde={len(local_docs.hyde_docs)}",
            )

            total_local_docs = (
                len(local_docs.vector_docs)
                + len(local_docs.bm25_docs)
                + len(local_docs.graph_docs)
                + len(local_docs.regex_docs)
                + len(local_docs.hyde_docs)
            )
            self.orchestratorMessages.log_step(
                mySession,
                step_name="retrieve local candidates",
                status="executed",
                confidence_level=("HIGH" if total_local_docs > 0 else "LOW"),
                confidence_score=(1.0 if total_local_docs > 0 else 0.0),
                detail=(
                    f"vector={len(local_docs.vector_docs)} "
                    f"bm25={len(local_docs.bm25_docs)} "
                    f"graph={len(local_docs.graph_docs)} "
                    f"regex={len(local_docs.regex_docs)}"
                    f" hyde={len(local_docs.hyde_docs)}"
                ),
                source="orchestrator",
            )
        else:
            self.orchestratorMessages.trace(
                mySession,
                "local stage skipped " f"(web_mode={stage_gates.web_mode})",
            )

            self.orchestratorMessages.log_step(
                mySession,
                step_name="retrieve local candidates",
                status="skipped",
                confidence_level="N/A",
                detail=(f"web_mode={stage_gates.web_mode}"),
                source="orchestrator",
            )
        return local_docs
