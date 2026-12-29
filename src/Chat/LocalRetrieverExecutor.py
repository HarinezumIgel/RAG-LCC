"""Extracted LocalRetrieverExecutor behavior; the coordinating facade owns shared state."""

from __future__ import annotations

import ntpath
import time
from collections.abc import Callable
from typing import Any, cast

from chromadb.api import Collection  # type: ignore[attr-defined]

from Algos.Synonyms import Synonyms
from Chat.FileSelector import FileSelector
from Chat.RagRetrievalContext import RagRetrievalContext
from Commons.Exceptions import QueryTranslationError
from Globals.Session import Session
from Gui.Colors import YELLOW
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper
from Helpers.FilterConditions import describe, matches
from Orchestrator import FlowConfig
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorHelper import OrchestratorHelper
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorTypes import VectorStageResult
from Retrievers.BM25Retriever import BM25Retriever


class LocalRetrieverExecutor(RagRetrievalContext):
    @staticmethod
    def _chroma_where(flt: "dict[str, Any] | None") -> "dict[str, Any] | None":
        """Normalise a flat multi-field filter into ChromaDB ``where`` form.

        ChromaDB requires an explicit ``$and`` when more than one field is
        present. BM25/graph matchers AND flat multi-key dicts directly, so the
        shared ``base_kwargs`` filter stays flat and is converted only here for
        the vector query.
        """
        if not flt:
            return flt
        # Single field or an existing logical operator ($and/$or) — pass through.
        if len(flt) <= 1:
            return flt
        return {"$and": [{k: v} for k, v in flt.items()]}

    def _vector_kwargs(self, mySession: Session) -> "dict[str, Any]":
        """Return base_kwargs with the filter normalised for the Chroma query."""
        kwargs: dict[str, Any] = dict(mySession.base_kwargs or {})
        if "filter" in kwargs:
            kwargs["filter"] = self._chroma_where(kwargs["filter"])
        return kwargs

    @staticmethod
    def resolve_file_filter(mySession: Session) -> dict[str, Any] | None:
        """Extract the shared metadata file/path filter from base_kwargs."""
        if mySession.base_kwargs and "filter" in mySession.base_kwargs:
            return mySession.base_kwargs["filter"]
        return None

    @staticmethod
    def use_stored_filter_values(
        mySession: Session, collection: Collection, pretty: PrettyWriter
    ) -> None:
        """Replace typed filter values by the matching values stored in the collection.

        Chroma and the indexed retrievers compare literally, but ingestion stores
        paths with forward slashes, page or word counts as numbers and dates as
        text. Chroma compares only numbers, so conditions become a list of values.
        """
        base_kwargs = mySession.base_kwargs or {}
        active = cast(dict[str, Any], base_kwargs.get("filter") or {})
        stored: dict[str, Any] = {}
        for field, condition in active.items():
            typed = (
                cast(dict[str, Any], condition).get("$eq")
                if isinstance(condition, dict)
                else condition
            )
            stored[field] = condition
            if not isinstance(typed, str) or typed == "Chat Context":
                continue
            values = LocalRetrieverExecutor._stored_values(collection, field, typed)
            if not values:
                pretty.write(
                    "W",
                    "Active filter",
                    f"No document in this collection has {describe(field, typed)}. "
                    "Upper and lower case must match.",
                )
            else:
                stored[field] = (
                    {"$eq": values[0]} if len(values) == 1 else {"$in": values}
                )
        if stored:
            mySession.base_kwargs = {**base_kwargs, "filter": stored}

    @staticmethod
    def _stored_values(collection: Collection, field: str, typed: str) -> list[Any]:
        """Return the distinct stored values that match a typed value or condition."""
        if collection.get(where={field: {"$eq": typed}}, limit=1, include=[])["ids"]:
            return [typed]
        if field == "FilePath":
            same_name = collection.get(
                where={"FileName": {"$eq": ntpath.basename(typed)}},
                include=["metadatas"],
            )
            identity = FileSelector.path_identity(typed)
            paths = (
                str(meta.get("FilePath", "")) for meta in same_name["metadatas"] or []
            )
            return [
                path
                for path in dict.fromkeys(paths)
                if FileSelector.path_identity(path) == identity
            ]
        values: dict[Any, None] = {}
        batch = 5000  # Chroma cannot return a large collection at once
        for offset in range(0, collection.count(), batch):
            page = collection.get(include=["metadatas"], limit=batch, offset=offset)
            values.update(
                dict.fromkeys(
                    meta[field]
                    for meta in page["metadatas"] or []
                    if meta and meta.get(field) is not None
                )
            )
        return [value for value in values if matches(value, typed)]

    def _query_language_label(
        self,
        mySession: Session,
        *,
        file_filter: dict[str, Any] | None = None,
    ) -> str:
        """Resolve a compact language label for retrieval query logs."""
        if isinstance(file_filter, dict) and "Language" in file_filter:
            language_value = file_filter.get("Language")
            if isinstance(language_value, dict):
                language_dict = cast(dict[str, Any], language_value)
                language_value = language_dict.get("$eq")
            normalized = self.normalize_language_bucket(language_value)
            if normalized:
                return normalized

        for candidate in (
            getattr(mySession, "retrieval_language", None),
            getattr(mySession, "current_query_lang", None),
            getattr(mySession, "user_language", None),
        ):
            normalized = self.normalize_language_bucket(candidate)
            if normalized:
                return normalized

        return "default"

    def normalize_language_bucket(self, language: Any) -> str | None:
        """Normalize a language name or code for indexed retrieval.

        Known names use the shared language mapping. Empty values return None;
        other values are stripped and lowercased.
        """
        text = str(language or "").strip().lower()
        if not text:
            return None

        mapping_obj = getattr(self._shared, "lang_name_to_code", None)
        if isinstance(mapping_obj, dict):
            mapping = cast(dict[str, Any], mapping_obj)
            mapped = mapping.get(text)
            if mapped is not None:
                mapped_text = str(mapped).strip().lower()
                if mapped_text:
                    return mapped_text

        return text

    def shape_indexed_stage_queries(
        self,
        mySession: Session,
        *,
        language_bucket: str | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        enable_translation: bool = True,
        enable_synonym_expansion: bool = True,
    ) -> tuple[str, str]:
        """Shape shared BM25/Graph/Regex queries for one language bucket.

        Retrieval queries are normalized to English upstream, or kept in the
        user's language when the flow uses NATIVE retrieval. Translation runs
        source->bucket language; WordNet expansion only applies to English
        queries. Both are independently controlled by orchestration-flow toggles.
        """
        target_language = self.normalize_language_bucket(language_bucket)
        source_language = "en"
        if self._is_native_retrieval(mySession):
            source_language = (
                self.normalize_language_bucket(
                    getattr(mySession, "retrieval_language", None)
                )
                or "en"
            )
        source_is_english = source_language == "en" or source_language.startswith("en-")
        if not source_is_english:
            enable_synonym_expansion = False

        should_translate = bool(enable_translation)
        if not target_language or target_language == source_language:
            should_translate = False
        elif source_is_english and (
            target_language == "en" or target_language.startswith("en-")
        ):
            should_translate = False

        if should_translate:
            backend = str(
                getattr(mySession, "translation_backend", None)
                or getattr(self, "_translation_backend", "off")
                or "off"
            )
            if backend.strip().lower() != "argos":
                raise QueryTranslationError(
                    f"Indexed translation {source_language}->{target_language} requires the Argos backend"
                )

        def _shape_one_query(query: str) -> str:
            """Expand and translate one indexed query for the selected stage."""
            stage_query = str(query or "").strip()
            if not stage_query:
                return stage_query
            # Synony expanstion
            if enable_synonym_expansion:
                FlowVisionalizer.print_label(
                    mySession, "F20", f"started Lang={target_language or 'unknown'}"
                )
                expanded = self._expand_indexed_query_with_synonyms(stage_query).strip()
                stage_query = expanded or stage_query

            if should_translate and target_language is not None:
                pair_key = f"{source_language}->{target_language or '?'}"
                try:
                    FlowVisionalizer.print_label(
                        mySession, "F21", f"started Lang={target_language}"
                    )
                    translated_obj = self._shared.translate_query_text(
                        stage_query, target_language, source_language
                    )
                    translated = str(translated_obj or "").strip()
                    if not translated:
                        raise QueryTranslationError(
                            f"Indexed translation {pair_key} returned empty text"
                        )
                except QueryTranslationError:
                    FlowVisionalizer.print_label(
                        mySession, "F21", f"failed Lang={target_language}"
                    )
                    raise
                except Exception as exc:
                    FlowVisionalizer.print_label(
                        mySession, "F21", f"failed Lang={target_language}"
                    )
                    raise QueryTranslationError(
                        f"Indexed translation {pair_key} failed: {exc}"
                    ) from exc
                return translated

            return stage_query

        primary = _shape_one_query(main_retrieval_query)
        guardrail = (
            primary
            if secondary_guardrail_query == main_retrieval_query
            else _shape_one_query(secondary_guardrail_query)
        )
        return primary, guardrail

    def _expand_indexed_query_with_synonyms(self, query: str) -> str:
        """Append WordNet synonym terms to an indexed-retriever query string."""
        query_text = str(query or "").strip()
        if not query_text:
            return query_text

        tokens = [
            token.strip().lower()
            for token in self._shared.tokenize(query_text)
            if token.strip()
        ]
        if not tokens:
            tokens = [
                token.strip().lower() for token in query_text.split() if token.strip()
            ]
        if not tokens:
            return query_text

        try:
            expanded_terms = Synonyms().expand(tokens)
        except Exception:
            return query_text

        base_terms = {token.lower() for token in tokens}
        extras: list[str] = []
        seen_extras: set[str] = set()
        for term in expanded_terms:
            term_text = str(term or "").strip()
            if not term_text:
                continue
            term_key = term_text.lower()
            if term_key in base_terms or term_key in seen_extras:
                continue
            seen_extras.add(term_key)
            extras.append(term_text)

        if not extras:
            return query_text

        return f"{query_text} {' '.join(extras)}"

    def _run_indexed_retriever_with_guardrail(
        self,
        *,
        mySession: Session,
        retriever: Any,
        directory_for_collection: Callable[[str], str],
        label: str,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        file_filter: dict[str, Any] | None,
    ) -> tuple[list[Any], int, int]:
        """Run one indexed retriever on main and optional guardrail queries.

        The flow selects both query sources; the guardrail runs when enabled
        and its query differs from the main query.

        Returns:
            (docs, guardrail_retrieval_hit_count, main_retrieval_hit_count)
        """
        assert self.collection is not None

        label_lower = label.lower()
        query_language = self._query_language_label(
            mySession,
            file_filter=file_filter,
        )
        self.pretty.write(
            "I",
            label,
            f"Querying {label_lower} index on collection {self.collection_name} "
            f"for language {query_language}",
        )
        self.perf_logger.log(
            "RAGChatImpl._retrieve",
            "chat",
            f"start {label_lower} block collection={self.collection_name}",
        )
        _t_block = time.perf_counter()

        index_dir = directory_for_collection(self.collection_name)
        retriever.load_or_rebuild(
            index_dir,
            self.collection_name,
            self.collection,
        )

        self.pretty.write("I", label, f"Query: {main_retrieval_query!r}", color=YELLOW)
        language = file_filter.get("Language") if file_filter else None
        language_label = language if isinstance(language, str) else "unknown"
        marker = {"BM25": "F23", "Graph": "F24", "Regex": "F25"}.get(label)
        FlowVisionalizer.print_label(
            mySession, marker, f"started Lang={language_label}"
        )
        try:
            main_docs = retriever.query(
                main_retrieval_query,
                k=mySession.retriever_k or 100,
                file_filter=file_filter,
            )
        except Exception:
            FlowVisionalizer.print_label(
                mySession, marker, f"failed Lang={language_label}"
            )
            raise
        FlowVisionalizer.print_label(
            mySession, marker, f"completed Lang={language_label} hits={len(main_docs)}"
        )
        OrchestratorHelper.record_retriever_scores(mySession, label, main_docs)
        OrchestratorMessages.record_retrieval_query(mySession, main_retrieval_query)
        for doc in main_docs:
            doc.metadata["retriever_sources"] = label

        docs = main_docs
        guardrail_retrieval_hit_count: int = 0
        main_retrieval_hit_count: int = len(main_docs)

        if use_guardrail:
            # The optional second query can recover results missed by the main query.
            self.pretty.write(
                "I",
                label,
                f"Guardrail query: {secondary_guardrail_query!r}",
                color=YELLOW,
            )
            FlowVisionalizer.print_label(
                mySession, marker, f"started Lang={language_label}", variant="secondary"
            )
            try:
                guardrail_docs = retriever.query(
                    secondary_guardrail_query,
                    k=mySession.retriever_k or 100,
                    file_filter=file_filter,
                )
            except Exception:
                FlowVisionalizer.print_label(
                    mySession,
                    marker,
                    f"failed Lang={language_label}",
                    variant="secondary",
                )
                raise
            FlowVisionalizer.print_label(
                mySession,
                marker,
                f"completed Lang={language_label} hits={len(guardrail_docs)}",
                variant="secondary",
            )
            OrchestratorHelper.record_retriever_scores(mySession, label, guardrail_docs)
            OrchestratorMessages.record_retrieval_query(
                mySession, secondary_guardrail_query
            )
            for doc in guardrail_docs:
                doc.metadata["retriever_sources"] = label
            guardrail_retrieval_hit_count = len(guardrail_docs)
            if guardrail_docs:
                FlowVisionalizer.print_label(
                    mySession, "F26", f"started Lang={language_label}", variant=label
                )
                docs = BM25Retriever.reciprocal_rank_fusion(
                    main_docs,
                    guardrail_docs,
                    k=self.bm25_retriever.rrf_k,
                    labels=[label, label],
                    weights=[1.0, 1.0],
                )

        self.pretty.write(
            "O",
            label,
            f"{label} retrieval returned {len(docs)} chunks",
        )
        self.perf_logger.log(
            "RAGChatImpl._retrieve",
            "chat",
            f"stop  {label_lower} block n={len(docs)} elapsed={time.perf_counter() - _t_block:.3f}s",
        )

        return docs, guardrail_retrieval_hit_count, main_retrieval_hit_count

    def run_vector_retriever_with_guardrail(
        self,
        *,
        mySession: Session,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        alternate_queries: list[str],
    ) -> VectorStageResult:
        """Run vector retrieval on main and optional guardrail queries.

        The flow selects both query sources; the guardrail runs when enabled
        and its query differs from the main query.

        Also runs alternate-query fanout and de-duplicates added chunks by id.

        Returns documents, counters, and only successfully executed alternates.
        """
        query_language = self._query_language_label(mySession)
        self.pretty.write(
            "I",
            "Chroma",
            f"Querying Chroma DB on vector store {self.persist_directory} "
            f"for language {query_language}",
        )
        assert (
            self.vector_store is not None
        ), "vector_store not initialized; call set_vector_store first"

        self.perf_logger.log(
            "RAGChatImpl._retrieve",
            "chat",
            "start vector similarity_search",
        )
        _t_vec = time.perf_counter()
        vector_kwargs = self._vector_kwargs(mySession)
        tracked_queries = getattr(mySession, "vector_hyde_search_queries", None)

        self.pretty.write(
            "I", "Chroma", f"Query: {main_retrieval_query!r}", color=YELLOW
        )
        FlowVisionalizer.print_label(mySession, "F22", "started")
        try:
            main_hits: list[Any] = self.vector_store.similarity_search_with_score(
                main_retrieval_query,
                **vector_kwargs,
            )
        except Exception:
            FlowVisionalizer.print_label(mySession, "F22", "failed")
            raise
        FlowVisionalizer.print_label(
            mySession, "F22", f"completed hits={len(main_hits)}"
        )
        if tracked_queries is not None:
            tracked_queries.add(main_retrieval_query)
        OrchestratorMessages.record_retrieval_query(mySession, main_retrieval_query)
        main_vector_docs = self.chatContext.annotate_chunks(main_hits)
        OrchestratorHelper.record_retriever_scores(
            mySession, "Vector", main_vector_docs
        )
        for doc in main_vector_docs:
            doc.metadata["retriever_sources"] = "Vector"

        vector_docs = main_vector_docs
        guardrail_retrieval_hit_count: int = 0
        main_retrieval_hit_count: int = len(main_vector_docs)

        if use_guardrail:
            self.pretty.write(
                "I",
                "Chroma",
                f"Guardrail query: {secondary_guardrail_query!r}",
                color=YELLOW,
            )
            try:
                # Fuse the main and guardrail results, as for indexed retrievers.
                FlowVisionalizer.print_label(
                    mySession, "F22", "started", variant="secondary"
                )
                guardrail_hits: list[Any] = (
                    self.vector_store.similarity_search_with_score(
                        secondary_guardrail_query,
                        **vector_kwargs,
                    )
                )
                FlowVisionalizer.print_label(
                    mySession,
                    "F22",
                    f"completed hits={len(guardrail_hits)}",
                    variant="secondary",
                )
                if tracked_queries is not None:
                    tracked_queries.add(secondary_guardrail_query)
                OrchestratorMessages.record_retrieval_query(
                    mySession, secondary_guardrail_query
                )
                guardrail_vector_docs = self.chatContext.annotate_chunks(guardrail_hits)
                OrchestratorHelper.record_retriever_scores(
                    mySession, "Vector", guardrail_vector_docs
                )
                for doc in guardrail_vector_docs:
                    doc.metadata["retriever_sources"] = "Vector"
                guardrail_retrieval_hit_count = len(guardrail_vector_docs)
                if guardrail_vector_docs:
                    FlowVisionalizer.print_label(
                        mySession, "F26", "started", variant="Vector"
                    )
                    vector_docs = BM25Retriever.reciprocal_rank_fusion(
                        main_vector_docs,
                        guardrail_vector_docs,
                        k=self.bm25_retriever.rrf_k,
                        labels=["Vector", "Vector"],
                        weights=[1.0, 1.0],
                    )
            except Exception as seed_exc:
                # Vector guardrail failures should not abort the whole turn.
                # We keep the primary-query result set and continue.
                FlowVisionalizer.print_label(
                    mySession, "F22", "failed", variant="secondary"
                )
                self.pretty.write(
                    "W",
                    "MultiQuery",
                    f"Guardrail-query vector search failed: {seed_exc}",
                )

        self.perf_logger.log(
            "RAGChatImpl._retrieve",
            "chat",
            f"stop  vector similarity_search n={len(vector_docs)} elapsed={time.perf_counter() - _t_vec:.3f}s",
        )

        executed_alternates: list[str] = []
        if alternate_queries:
            existing_ids: set[str] = {
                str(doc.metadata.get("id", doc.page_content)) for doc in vector_docs
            }
            for query_index, alt_query in enumerate(alternate_queries, start=1):
                self.pretty.write(
                    "I",
                    "Chroma",
                    f"Alternate query {query_index}: {alt_query!r}",
                    color=YELLOW,
                )
                try:
                    FlowVisionalizer.print_label(
                        mySession,
                        "F22",
                        f"started alternate={query_index}",
                        variant="alternate",
                    )
                    alt_hits: list[Any] = (
                        self.vector_store.similarity_search_with_score(
                            alt_query,
                            **vector_kwargs,
                        )
                    )
                    FlowVisionalizer.print_label(
                        mySession,
                        "F22",
                        f"completed alternate={query_index} hits={len(alt_hits)}",
                        variant="alternate",
                    )
                    if tracked_queries is not None:
                        tracked_queries.add(alt_query)
                    executed_alternates.append(alt_query)
                    OrchestratorMessages.record_retrieval_query(mySession, alt_query)
                    alt_docs = self.chatContext.annotate_chunks(alt_hits)
                    OrchestratorHelper.record_retriever_scores(
                        mySession, "Vector", alt_docs
                    )
                    for doc in alt_docs:
                        doc_id = str(doc.metadata.get("id", doc.page_content))
                        if doc_id not in existing_ids:
                            doc.metadata["retriever_sources"] = "Vector"
                            vector_docs.append(doc)
                            existing_ids.add(doc_id)
                except Exception as alt_exc:
                    FlowVisionalizer.print_label(
                        mySession,
                        "F22",
                        f"failed alternate={query_index}",
                        variant="alternate",
                    )
                    self.pretty.write(
                        "W",
                        "MultiQuery",
                        f"Alternate query {query_index} vector search failed: {alt_exc}",
                    )

        if DebugHelper.check_session(mySession, 1000):
            self._print_chroma_debug(vector_docs)
        self.pretty.write(
            "O",
            "Chroma",
            f"Querying Chroma DB query returned {len(vector_docs)} chunks",
        )

        return VectorStageResult(
            vector_docs=vector_docs,
            guardrail_retrieval_hit_count=guardrail_retrieval_hit_count,
            main_retrieval_hit_count=main_retrieval_hit_count,
            alternate_queries=executed_alternates,
        )

    @staticmethod
    def mode_flags_for_local_retrievers(
        retrieve_mode: str,
    ) -> tuple[bool, bool, bool, bool]:
        """Return enabled flags for Vector/BM25/Graph/Regex local retrievers."""
        return FlowConfig.mode_flags_for_local_retrievers(retrieve_mode)

    @staticmethod
    def _is_guardrail_query_active(
        main_retrieval_query: str, secondary_guardrail_query: str
    ) -> bool:
        """Return True when the secondary query differs from the main query."""
        return bool(
            secondary_guardrail_query
            and secondary_guardrail_query.lower()
            != main_retrieval_query.strip().lower()
        )

    def _resolve_guardrail_queries(
        self,
        *,
        main_retrieval_query: str,
        flow_translation_source_query: str,
    ) -> tuple[str, str, bool]:
        """Use the flow's translation-source query as the secondary query."""
        main_retrieval_query = main_retrieval_query or ""
        secondary_guardrail_query: str = (flow_translation_source_query or "").strip()
        use_guardrail: bool = self._is_guardrail_query_active(
            main_retrieval_query,
            secondary_guardrail_query,
        )
        return main_retrieval_query, secondary_guardrail_query, use_guardrail

    @staticmethod
    def accumulate_retrieval_hit_counts(
        current_guardrail_hits: int,
        current_main_hits: int,
        additional_guardrail_hits: int,
        additional_main_hits: int,
    ) -> tuple[int, int]:
        """Return updated guardrail counters after adding one retriever leg."""
        return (
            current_guardrail_hits + additional_guardrail_hits,
            current_main_hits + additional_main_hits,
        )

    def indexed_retriever_specs(
        self,
        mySession: Session,
        *,
        bm25_enabled: bool,
        graph_enabled: bool,
        regex_enabled: bool,
    ) -> list[tuple[str, bool, float, Any, int, Any]]:
        """Build retrieval specs for indexed local retrievers."""
        bm25_weight = float(
            mySession.bm25_weight if mySession.bm25_weight is not None else 1.0
        )
        graph_weight = float(
            mySession.graph_weight if mySession.graph_weight is not None else 1.0
        )
        regex_weight = float(
            mySession.regex_weight if mySession.regex_weight is not None else 1.0
        )
        return [
            (
                "BM25",
                bm25_enabled,
                bm25_weight,
                self.bm25_retriever,
                1000,
                self._print_bm25_debug,
            ),
            (
                "Graph",
                graph_enabled,
                graph_weight,
                self.graph_retriever,
                3000,
                self._print_graph_debug,
            ),
            (
                "Regex",
                regex_enabled,
                regex_weight,
                self.regex_retriever,
                3000,
                self._print_regex_debug,
            ),
        ]

    def run_indexed_local_retrievers(
        self,
        mySession: Session,
        *,
        indexed_specs: list[tuple[str, bool, float, Any, int, Any]],
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        file_filter: dict[str, Any] | None,
    ) -> tuple[dict[str, list[Any]], int, int]:
        """Run BM25/Graph/Regex retrieval specs and collect guardrail counters.

        Counts reflect the queries actually dispatched, not their source forms.
        """
        indexed_docs: dict[str, list[Any]] = {
            "BM25": [],
            "Graph": [],
            "Regex": [],
        }
        guardrail_retrieval_hit_count: int = 0
        main_retrieval_hit_count: int = 0

        for (
            label,
            enabled,
            weight,
            retriever,
            debug_level,
            debug_printer,
        ) in indexed_specs:
            if not enabled or weight == 0.0:
                continue
            if label == "BM25":
                assert self.persist_directory is not None
                directory_for_collection = retriever.get_bm25_dir
            elif label == "Graph":
                directory_for_collection = retriever.get_graph_dir
            elif label == "Regex":
                directory_for_collection = retriever.get_regex_dir
            else:
                raise ValueError(f"Unknown indexed retriever: {label!r}")

            (
                docs,
                guardrail_hits,
                main_hits,
            ) = self._run_indexed_retriever_with_guardrail(
                mySession=mySession,
                retriever=retriever,
                directory_for_collection=directory_for_collection,
                label=label,
                main_retrieval_query=main_retrieval_query,
                secondary_guardrail_query=secondary_guardrail_query,
                use_guardrail=use_guardrail,
                file_filter=file_filter,
            )
            indexed_docs[label] = docs
            guardrail_retrieval_hit_count += guardrail_hits
            main_retrieval_hit_count += main_hits
            if DebugHelper.check_session(mySession, debug_level):
                debug_printer(docs)

        return indexed_docs, guardrail_retrieval_hit_count, main_retrieval_hit_count

    def store_guardrail_retrieval_hit_counts(
        self,
        mySession: Session,
        *,
        guardrail_retrieval_hit_count: int,
        main_retrieval_hit_count: int,
    ) -> None:
        """Store summed main and guardrail search hits before fusion."""
        # These counters are only meaningful when the guardrail second leg ran.
        mySession.guardrail_retrieval_hit_count = guardrail_retrieval_hit_count
        mySession.main_retrieval_hit_count = main_retrieval_hit_count
        self.pretty.write(
            "I",
            "LangDrift",
            f"guardrail_retrieval_hit_count={guardrail_retrieval_hit_count}  "
            f"main_retrieval_hit_count={main_retrieval_hit_count}",
        )

    def _fetch_local_docs(
        self,
        mySession: Session,
        retrieve_mode: str,
        main_retrieval_query: str,
        alternate_queries: list[str],
        flow_translation_source_query: str = "",
    ) -> tuple[list[Any], list[Any], list[Any], list[Any]]:
        """Delegate local retrieval orchestration to Orchestrator."""
        return self.orchestrator.run_local_retrievers(
            mySession,
            retrieve_mode,
            main_retrieval_query,
            alternate_queries,
            flow_translation_source_query,
        )
