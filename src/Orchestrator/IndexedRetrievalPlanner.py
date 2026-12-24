"""Plan language-filtered queries for indexed retrievers."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal, cast

from Commons.Exceptions import ConfigurationError, QueryTranslationError
from Globals.Session import Session
from Helpers.LanguageConfig import get_active_language_codes
from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorMessages import OrchestratorMessages
from Orchestrator.OrchestratorOverrides import OrchestratorOverrides
from Orchestrator.OrchestratorTypes import (IndexedStageIteration,
                                            IndexedStageState)

if TYPE_CHECKING:
    from Chat.RagRetrievalContext import RagRetrievalContext


class IndexedRetrievalPlanner:
    """Build the indexed query matrix using this orchestrator's dependencies.

    The planner shares explicit turn state with the local pipeline and indexed
    executor. Configuration is read through the supplied overrides, rather than
    being constructed independently or stored in a singleton.
    """

    def __init__(
        self,
        retriever: RagRetrievalContext,
        state: IndexedStageState,
        overrides: OrchestratorOverrides,
        messages: OrchestratorMessages,
    ) -> None:
        """Set up planning for language-specific indexed retrieval stages.

        Uses the chat retriever to discover languages and shape queries, shared
        state for turn settings, overrides for configuration, and messages for
        diagnostics. Produces iterations for BM25, Graph, and Regex dispatch.
        """
        self._retriever = retriever
        self._state = state
        self._overrides = overrides
        self._messages = messages

    def normalize_language_bucket(self, language: Any) -> str | None:
        """Normalize a language label using the retriever's language mapping.

        Empty values remain absent; errors from the shared normalization path
        propagate to the caller rather than silently changing the search scope.
        """
        return self._retriever.normalize_language_bucket(language)

    def language_bucket_from_filter(
        self,
        file_filter: dict[str, Any] | None,
    ) -> str | None:
        """Return the normalized language selected by a flat or ``$eq`` filter.

        A missing or empty language leaves the search free to use all eligible
        document languages.
        """
        if not isinstance(file_filter, dict) or "Language" not in file_filter:
            return None
        language_value = file_filter.get("Language")
        if isinstance(language_value, dict):
            language_dict = cast(dict[str, Any], language_value)
            eq_value = language_dict.get("$eq")
            return self.normalize_language_bucket(eq_value)
        return self.normalize_language_bucket(language_value)

    @staticmethod
    def _remove_language_from_filter(
        file_filter: dict[str, Any] | None,
    ) -> dict[str, Any] | None:
        """Drop Language from a flat filter so discovery sees all languages."""
        if not isinstance(file_filter, dict):
            return None
        without_language = {k: v for k, v in file_filter.items() if k != "Language"}
        return without_language or None

    def _indexed_query_settings(self) -> dict[str, Any]:
        """Read indexed-query options and reject unsupported values.

        A zero language-detection limit means the whole collection is scanned.
        Translation policy and alternate-query switches must use valid types.
        """
        settings = self._overrides.cfg_get_dict("_INDEXED_QUERY", {})
        policy = settings.get("translation_failure_policy", "skip_language")
        if policy not in {"stop", "skip_language"}:
            raise ConfigurationError(
                "_INDEXED_QUERY.translation_failure_policy must be stop or skip_language"
            )
        limit = settings.get("language_detection_limit", 0)
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ConfigurationError(
                "_INDEXED_QUERY.language_detection_limit must be a nonnegative integer (0 = all)"
            )
        if not isinstance(settings.get("use_alternates", True), bool):
            raise ConfigurationError("_INDEXED_QUERY.use_alternates must be a boolean")
        return settings

    def _discover_indexed_languages(
        self,
        file_filter: dict[str, Any] | None,
    ) -> list[str]:
        """Discover normalized language values from collection metadata.

        Preserve non-language filters while scanning. Collection errors are
        reported and re-raised so a failed scan cannot look like empty coverage.
        """
        collection = self._retriever.collection
        if collection is None:
            return []

        where_filter = self._remove_language_from_filter(file_filter)
        limit = self._indexed_query_settings().get("language_detection_limit", 0)
        query_options: dict[str, Any] = {}
        if limit:
            query_options["limit"] = limit
        try:
            # Validate collection responses even if a backend violates its type.
            result = cast(
                object,
                collection.get(
                    include=["metadatas"],
                    where=where_filter,
                    **query_options,
                ),
            )
        except Exception as exc:
            self._messages.write_retrieval_orchestration(
                severity="E",
                message=f"Document-language discovery failed: {exc}",
            )
            raise

        result_dict: dict[str, Any] | None = (
            cast(dict[str, Any], result) if isinstance(result, dict) else None
        )
        metadatas_obj = (
            result_dict.get("metadatas") if result_dict is not None else None
        )
        if not isinstance(metadatas_obj, list):
            return []
        metadatas = cast(list[Any], metadatas_obj)

        languages: set[str] = set()
        for meta in metadatas:
            if not isinstance(meta, dict):
                continue
            meta_dict = cast(dict[str, Any], meta)
            normalized = self.normalize_language_bucket(meta_dict.get("Language"))
            if normalized:
                languages.add(normalized)

        return sorted(languages)

    def _active_configured_language_codes(self) -> set[str]:
        """Return active language codes from shared ACTIVE_LANGUAGES config."""
        configured_codes = get_active_language_codes(self._retriever.cfg)
        active_codes: set[str] = set()
        for code in configured_codes:
            normalized = self.normalize_language_bucket(code)
            if normalized:
                active_codes.add(normalized)

        return active_codes or {"en"}

    def _relevant_indexed_languages(
        self,
        mySession: Session,
        available_languages: list[str],
    ) -> list[str]:
        """Select query-relevant languages from the discovered set."""
        available = {lang for lang in available_languages if lang}
        if not available:
            return []

        current_query_lang = cast(
            str | None, getattr(mySession, "current_query_lang", None)
        )
        user_language = cast(str | None, getattr(mySession, "user_language", None))
        retrieval_language = cast(
            str | None, getattr(mySession, "retrieval_language", None)
        )
        candidates: list[str | None] = [
            current_query_lang,
            user_language,
            retrieval_language,
            "english",
            "en",
        ]

        selected: list[str] = []
        for candidate in candidates:
            normalized = self.normalize_language_bucket(candidate)
            if normalized and normalized in available and normalized not in selected:
                selected.append(normalized)
        return selected

    def _plan_indexed_language_buckets(
        self,
        mySession: Session,
        file_filter: dict[str, Any] | None,
    ) -> list[str]:
        """Select active document languages in retrieval priority order.

        Respect an explicit language filter and prioritize query-relevant
        languages without excluding other active languages present in the corpus.
        """
        vector_store_languages = self._discover_indexed_languages(None)
        active_languages: set[str] | None = None
        if vector_store_languages:
            active_languages = self._active_configured_language_codes()
            self._messages.emit_vector_store_language_status(
                mySession,
                vector_store_languages=vector_store_languages,
                active_codes=sorted(active_languages),
            )

        explicit_language = self.language_bucket_from_filter(file_filter)
        # A language-only filter is removed during discovery, so its scan is
        # identical to the unfiltered corpus scan already performed above.
        available_languages = (
            vector_store_languages
            if self._remove_language_from_filter(file_filter) is None
            else self._discover_indexed_languages(file_filter)
        )
        if active_languages is None:
            active_languages = self._active_configured_language_codes()
        allowed_languages = sorted(
            lang for lang in available_languages if lang in active_languages
        )
        limit = self._indexed_query_settings().get("language_detection_limit", 0)
        self._messages.debug_query_step(
            mySession,
            f"Step 4: document languages={available_languages!r}; "
            f"active/present={allowed_languages!r}; "
            f"metadata limit={limit or 'whole collection'}",
        )

        if explicit_language:
            return [explicit_language] if explicit_language in allowed_languages else []

        relevant_languages = self._relevant_indexed_languages(
            mySession,
            allowed_languages,
        )
        if relevant_languages:
            # Keep query-relevant buckets first, then run remaining active/present
            # buckets so multilingual corpora are still fully covered.
            relevant = [
                lang for lang in relevant_languages if lang in allowed_languages
            ]
            relevant_set = set(relevant)
            remaining = [lang for lang in allowed_languages if lang not in relevant_set]
            return relevant + remaining

        # Loop only over languages active in config and present in the vector store.
        return [lang for lang in allowed_languages]

    @staticmethod
    def build_indexed_stage_filter(
        base_file_filter: dict[str, Any] | None,
        language_bucket: str | None,
    ) -> dict[str, Any] | None:
        """Copy the base filter and select a language for one indexed stage.

        The input filter is not modified; return None if neither constraint
        exists.
        """
        staged_filter = dict(base_file_filter or {})
        if language_bucket:
            staged_filter["Language"] = language_bucket
        return staged_filter or None

    def _indexed_stage_filters(
        self,
        mySession: Session,
        file_filter: dict[str, Any] | None,
    ) -> list[dict[str, Any] | None]:
        """Return shared indexed-retriever filters for each language iteration."""
        stage_filters: list[dict[str, Any] | None] = []
        for language_bucket in self._plan_indexed_language_buckets(
            mySession,
            file_filter,
        ):
            stage_filters.append(
                self.build_indexed_stage_filter(file_filter, language_bucket)
            )
        return stage_filters

    def hyde_language_legs(
        self, session: Session, file_filter: dict[str, Any] | None
    ) -> list[tuple[str, dict[str, Any] | None]]:
        """Reuse the indexed language buckets and their metadata filters."""
        return [
            (language, self.build_indexed_stage_filter(file_filter, language))
            for language in self._plan_indexed_language_buckets(session, file_filter)
        ]

    def _shape_indexed_stage_queries(
        self,
        mySession: Session,
        *,
        language_bucket: str | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
    ) -> tuple[str, str]:
        """Return per-language query forms shared by BM25, Graph, and Regex.

        Delegates query-shaping policy to RAGChatImpl.
        This keeps translation/backend policy centralized in RAGChatImpl.
        """
        target_language = self.normalize_language_bucket(language_bucket)
        try:
            # Keep validation at this boundary even for a mistyped backend result.
            shaped = cast(
                object,
                self._retriever.shape_indexed_stage_queries(
                    mySession,
                    language_bucket=target_language,
                    main_retrieval_query=main_retrieval_query,
                    secondary_guardrail_query=secondary_guardrail_query,
                    enable_translation=self._state.enable_translation,
                    enable_synonym_expansion=self._state.enable_wordnet_expansion,
                ),
            )
            if not isinstance(shaped, tuple):
                raise QueryTranslationError(
                    f"Indexed query shaping for {target_language} returned an invalid query pair"
                )
            query_pair = cast(tuple[object, ...], shaped)
            if len(query_pair) != 2:
                raise QueryTranslationError(
                    f"Indexed query shaping for {target_language} returned an invalid query pair"
                )
            primary, guardrail = query_pair
            if (
                not isinstance(primary, str)
                or not isinstance(guardrail, str)
                or (main_retrieval_query.strip() and not primary.strip())
            ):
                raise QueryTranslationError(
                    f"Indexed query shaping for {target_language} returned invalid query text"
                )
            return primary.strip(), guardrail.strip()
        except QueryTranslationError:
            raise
        except Exception as exc:
            self._messages.write_retrieval_orchestration(
                severity="E",
                message=f"Indexed query shaping failed for {target_language}: {exc}",
            )
            raise

    def _shape_primary_indexed_query(
        self,
        mySession: Session,
        *,
        language_bucket: str | None,
        query: str,
        failure_policy: str,
    ) -> str | None:
        """Shape a required query; report a skipped language or stop on failure."""
        previous = FlowVisionalizer.set_context(mySession, variant="main")
        try:
            shaped_query, _ = self._shape_indexed_stage_queries(
                mySession,
                language_bucket=language_bucket,
                main_retrieval_query=query,
                secondary_guardrail_query="",
            )
            return shaped_query
        except QueryTranslationError as exc:
            self._messages.warn_indexed_translation_once(
                mySession,
                language=language_bucket,
                category="primary",
                query=query,
                severity="E" if failure_policy == "stop" else "W",
                message=f"Translation failed for {language_bucket}: {exc}. "
                + (
                    "Stopping before retrieval."
                    if failure_policy == "stop"
                    else "Skipping this language's BM25/Graph/Regex searches; coverage is incomplete."
                ),
            )
            if failure_policy == "stop":
                raise QueryTranslationError(
                    f"Cannot translate the query for document language '{language_bucket}'."
                ) from exc
            self._messages.record_indexed_query_notice(
                mySession,
                f"Translation unavailable for document language '{language_bucket}'; "
                "its BM25/Graph/Regex searches were skipped. Retrieval coverage is incomplete.",
            )
            return None
        finally:
            FlowVisionalizer.restore_context(mySession, previous)

    def _shape_optional_indexed_query(
        self,
        mySession: Session,
        *,
        language_bucket: str | None,
        query: str,
        category: Literal["guardrail", "alternative"],
    ) -> str | None:
        """Report optional-query failures without aborting the required query."""
        previous = FlowVisionalizer.set_context(
            mySession, variant="secondary" if category == "guardrail" else "alternate"
        )
        try:
            shaped_query, _ = self._shape_indexed_stage_queries(
                mySession,
                language_bucket=language_bucket,
                main_retrieval_query=query,
                secondary_guardrail_query="",
            )
            return shaped_query
        except QueryTranslationError as exc:
            self._messages.warn_indexed_translation_once(
                mySession,
                language=language_bucket,
                category=category,
                query=query,
                message=f"Skipping {category} for {language_bucket}: {exc}",
            )
            notice = (
                f"The optional guardrail query was skipped for document language '{language_bucket}'."
                if category == "guardrail"
                else f"Some query alternatives were skipped for document language '{language_bucket}'."
            )
            self._messages.record_indexed_query_notice(mySession, notice)
            return None
        finally:
            FlowVisionalizer.restore_context(mySession, previous)

    def _shape_indexed_query_alternatives(
        self,
        mySession: Session,
        *,
        language_bucket: str | None,
        main_retrieval_query: str,
        alternatives: list[str],
    ) -> list[tuple[str, str]]:
        """Keep successful original/shaped pairs for the per-language report."""
        shaped_alternatives: list[tuple[str, str]] = []
        for alternative in alternatives:
            if (
                alternative.strip().casefold()
                == main_retrieval_query.strip().casefold()
            ):
                continue
            shaped = self._shape_optional_indexed_query(
                mySession,
                language_bucket=language_bucket,
                query=alternative,
                category="alternative",
            )
            if shaped is not None:
                shaped_alternatives.append((alternative, shaped))
        return shaped_alternatives

    def indexed_stage_iterations(
        self,
        mySession: Session,
        *,
        file_filter: dict[str, Any] | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
    ) -> list[IndexedStageIteration]:
        """Build the shared per-language query matrix for indexed retrievers.

        Apply translation and expansion when enabled, drop duplicate alternate
        queries, and report each staged query. Failed required translations
        follow the configured stop-or-skip policy.
        """
        iterations: list[IndexedStageIteration] = []
        shape_queries = bool(self._state.shape_queries)
        settings = self._indexed_query_settings()
        alternatives_enabled = getattr(mySession, "indexed_queries_alternatives", None)
        if alternatives_enabled is None:
            alternatives_enabled = settings.get("use_alternates", True)
        alternatives = (
            self._state.alternate_queries
            if shape_queries and alternatives_enabled
            else []
        )
        for stage_file_filter in self._indexed_stage_filters(mySession, file_filter):
            stage_language_bucket = self.language_bucket_from_filter(stage_file_filter)
            if shape_queries:
                shaped = self._shape_stage_iteration_queries(
                    mySession,
                    language_bucket=stage_language_bucket,
                    main_retrieval_query=main_retrieval_query,
                    secondary_guardrail_query=secondary_guardrail_query,
                    alternatives=alternatives,
                    failure_policy=settings.get(
                        "translation_failure_policy", "skip_language"
                    ),
                )
                if shaped is None:
                    continue
                stage_primary_query, stage_guardrail_query, stage_alternatives = shaped
            else:
                stage_primary_query = main_retrieval_query
                stage_guardrail_query = secondary_guardrail_query
                stage_alternatives = []
            iterations.extend(
                self._expand_stage_iterations(
                    language_bucket=stage_language_bucket,
                    file_filter=stage_file_filter,
                    main_retrieval_query=stage_primary_query,
                    secondary_guardrail_query=stage_guardrail_query,
                    stage_alternatives=stage_alternatives,
                )
            )
            was_translated = (
                stage_primary_query != main_retrieval_query
                or stage_guardrail_query != secondary_guardrail_query
                or any(shaped != original for original, shaped in stage_alternatives)
            )
            self._messages.write_indexed_stage_query_status(
                mySession=mySession,
                flow_name=self._state.flow_name,
                target_language=self.normalize_language_bucket(stage_language_bucket),
                main_retrieval_query_source=self._state.main_retrieval_query_source,
                primary_source_language=self._messages.indexed_query_source_language(
                    mySession,
                    self._state.main_retrieval_query_source,
                ),
                was_translated=was_translated,
                main_retrieval_query=main_retrieval_query,
                stage_primary_query=stage_primary_query,
                secondary_guardrail_query_source=self._state.secondary_guardrail_query_source,
                guardrail_source_language=self._messages.indexed_query_source_language(
                    mySession,
                    self._state.secondary_guardrail_query_source,
                ),
                secondary_guardrail_query=secondary_guardrail_query,
                stage_guardrail_query=stage_guardrail_query,
                guardrail_disabled_reason=self._indexed_guardrail_disabled_reason(
                    main_retrieval_query=main_retrieval_query,
                    secondary_guardrail_query=secondary_guardrail_query,
                ),
                indexed_shaping_enabled=shape_queries,
                stage_alternatives=stage_alternatives,
            )
        return iterations

    def _shape_stage_iteration_queries(
        self,
        mySession: Session,
        *,
        language_bucket: str | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        alternatives: list[str],
        failure_policy: str,
    ) -> tuple[str, str, list[tuple[str, str]]] | None:
        """Shape primary, guardrail and alternate queries for one language bucket.

        Returns ``None`` when the primary query cannot be shaped and the language
        must be skipped; guardrail/alternate failures only drop that query.
        """
        stage_primary_query = self._shape_primary_indexed_query(
            mySession,
            language_bucket=language_bucket,
            query=main_retrieval_query,
            failure_policy=failure_policy,
        )
        if stage_primary_query is None:
            return None
        if not secondary_guardrail_query:
            stage_guardrail_query = ""
        elif secondary_guardrail_query == main_retrieval_query:
            stage_guardrail_query = stage_primary_query
        else:
            stage_guardrail_query = (
                self._shape_optional_indexed_query(
                    mySession,
                    language_bucket=language_bucket,
                    query=secondary_guardrail_query,
                    category="guardrail",
                )
                or ""
            )
        stage_alternatives = self._shape_indexed_query_alternatives(
            mySession,
            language_bucket=language_bucket,
            main_retrieval_query=main_retrieval_query,
            alternatives=alternatives,
        )
        return stage_primary_query, stage_guardrail_query, stage_alternatives

    @staticmethod
    def _expand_stage_iterations(
        *,
        language_bucket: str | None,
        file_filter: dict[str, Any] | None,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        stage_alternatives: list[tuple[str, str]],
    ) -> list[IndexedStageIteration]:
        """Build the primary iteration plus one per distinct shaped alternate query."""
        iterations = [
            IndexedStageIteration(
                language_bucket=language_bucket,
                file_filter=file_filter,
                main_retrieval_query=main_retrieval_query,
                secondary_guardrail_query=secondary_guardrail_query,
            )
        ]
        seen = {main_retrieval_query.casefold()}
        for _, shaped_alternative in stage_alternatives:
            if shaped_alternative.casefold() in seen:
                continue
            seen.add(shaped_alternative.casefold())
            iterations.append(
                IndexedStageIteration(
                    language_bucket=language_bucket,
                    file_filter=file_filter,
                    main_retrieval_query=shaped_alternative,
                    secondary_guardrail_query="",
                    is_alternate=True,
                )
            )
        return iterations

    def _indexed_guardrail_disabled_reason(
        self,
        *,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
    ) -> str | None:
        """Explain why the indexed guardrail query is not used, or ``None`` if it is."""
        if not self._state.guardrail_enabled:
            return "disabled_by_flow"
        if secondary_guardrail_query and (
            secondary_guardrail_query.strip().casefold()
            == main_retrieval_query.strip().casefold()
        ):
            return "same as primary"
        return None
