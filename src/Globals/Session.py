from __future__ import annotations

from collections.abc import Mapping
# Local module imports
from typing import TYPE_CHECKING, Any, Optional, cast

from Config.Config import Config
from Grounding.SourceReferences import SummaryStatement
from Gui.PrettyWriter import PrettyWriter
from Helpers.DebugHelper import DebugHelper
from Orchestrator import FlowConfig

if TYPE_CHECKING:
    from Chat.ConfidenceEvaluator import AnswerConfidenceResult
    from Chat.Query.KeywordActionSplitter import KeywordActionSplit
    from Orchestrator.FlowVisionalizer import FlowVisionalizer
    from Orchestrator.OrchestratorTypes import (FusionSummary, RerankerSummary,
                                                RetrieverScoreSummary)


class Session:
    """Per-request mutable state for the RAG pipeline.

    This is intentionally *not* a singleton.  The CLI path creates one
    instance and reuses it across the interactive loop; the service path
    creates a fresh instance for every incoming API request so that
    concurrent requests cannot clobber each other's parameters.
    """

    def __init__(self) -> None:
        self.cfg: Config = Config()
        self.pretty: PrettyWriter = PrettyWriter()
        self.is_service: bool = False

        self.file_name: Optional[str | None] = None
        self.file_path: Optional[str | None] = None
        self.file_path_select: Optional[str | None] = (
            None  # Internal flag only, will not be shown to user
        )
        # Interactive metadata filters ({field: value}) applied as an extra
        # ChromaDB `where` condition during retrieval (metadata! / metadata= /
        # metadata- in-chat commands).
        self.metadata_filters: dict[str, str] = {}
        self.query: str | None = None
        # API input before command removal and operator-system-prompt composition.
        self.user_query_input: str | None = None
        self.strategy: str | None = None
        default_orchestration_flow = FlowConfig.default_flow_name(self.cfg)
        self.orchestrator_flow: str = default_orchestration_flow
        # Alias used by orchestration pipeline diagnostics.
        self.flow_name: str = default_orchestration_flow
        # None inherits the selected flow; baseline answer confidence is independent.
        self.confidence_evaluation: str | None = None
        self.summary_length: str | None = None
        self.summary_temperature: float | None = None
        self.chunk_overlap: int | None = None
        self.referent_confidence_threshold: float | None = None
        self.referent_ambiguity_margin: float | None = None
        self.query_rewrite_mode: str | None = None
        self.retriever_k: int | None = None
        # None inherits the flow; orchestration resolves it before retrieval.
        self.rerank: bool | None = None
        self.final_chunks_to_llm: int | None = None
        self.chroma_threshold: float | None = None
        self.per_file_limit: int | None = None
        self.use_chat_context: bool | None = None
        self.turns: int | None = None
        self.prune_batch: int | None = None
        self.max_history_turns: int | None = None
        self.last_topic_referents: list[str] | None = (
            None  # saved from previous rewrite turn
        )
        self.vector_weight: float | None = None
        self.hyde_weight: float | None = None
        self.bm25_weight: float | None = None
        self.graph_weight: float | None = None
        self.regex_weight: float | None = None
        self.web_search: bool = False
        self.web_weight: float | None = None
        self.web_rerank_threshold: float | None = None
        self.fetch_page_content: bool = False
        self.web_fetch_k: int | None = None
        self.chat_name: str = self.cfg.get_str("_DEFAULT_CHAT_NAME")
        self.max_output_tokens: int | None = None
        self.max_output_tokens_override: int | None = None
        self.context_size_override: int | None = None
        self.temperature: float | None = None
        self.top_k: float | None = None
        self.top_p: float | None = None
        self.base_kwargs: dict[str, Any] | None = None
        self.collection_name: str | None = None
        self.retrieve_mode: str | None = "ALL"  # See _ALLOWED_RETRIEVE_MODES
        self.debug_level: int | None = None
        # Comparison mode for message levels: "le" (default), "is", or "ge".
        self.debug_mode: str = "le"
        self.flow_visualizer: bool = True
        self._flow_visualizer: FlowVisionalizer | None = None
        # None inherits the corresponding configuration value.
        self.indexed_queries_alternatives: bool | None = None
        self.rerank_low_score_fallback: bool | None = None
        # Extra Ollama options forwarded from API clients (e.g. OpenWebUI advanced params)
        self.extraOllamaOptions: dict[str, Any] | None = None
        # Top-level Ollama payload params forwarded from API clients (think, keep_alive, format)
        self.ollamaTopLevelParams: dict[str, Any] | None = None
        # Per-turn controls populated by Orchestrator flow selection.
        # None means "use global PromptRewrite defaults".
        self.enable_query_rewrite: bool | None = None
        self.enable_keyword_action_splitter: bool | None = None
        self.enable_pronoun_substitution: bool | None = None
        self.enable_guardrail_leg: bool | None = None
        self.enable_vector_alternate_queries: bool | None = None
        self.enable_low_score_fallback: bool | None = None
        self.enable_low_recall_rescue: bool | None = None
        self.enable_grounding: bool | None = None
        self.enable_indexed_query_shaping: bool | None = None
        self.enable_indexed_query_translation: bool | None = None
        self.enable_indexed_query_wordnet_expansion: bool | None = None
        self.enable_original_language_vector_leg: bool | None = None
        self.enable_vector_retriever: bool | None = None
        self.enable_hyde_retriever: bool | None = None
        self.enable_bm25_retriever: bool | None = None
        self.enable_graph_retriever: bool | None = None
        self.enable_regex_retriever: bool | None = None
        self.main_retrieval_query_source: str | None = None
        self.secondary_guardrail_query_source: str | None = None
        self.reranking_query_source: str | None = None
        # Session override of the flow's retrieval_language (ENGLISH | NATIVE).
        # Separate from retrieval_language_mode, which holds the effective value.
        self.retrieval_language_override: str | None = None
        self.confidence_step_events: list[dict[str, Any]] = []
        self.lang_detection_events: list[dict[str, Any]] = []
        self.rerank_partial_recall_rescue_triggered: bool = False
        # Preferred language for LLM responses, set interactively via /settings.
        self.preferred_response_language: str | None = None
        # Tracks the web_search state used in the previous query so RAGChatImpl
        # can auto-reset chat context when the mode is toggled mid-session.
        self.last_web_search: bool | None = None
        # Tracks the fetch_page_content state used in the previous query so
        # RAGChatImpl can auto-reset chat context when the mode is toggled.
        self.last_fetch_page_content: bool | None = None
        # Detected language (NLTK name) of the current user query, set by
        # RAGChatImpl after each language-detection call.  ChatContext uses it
        # to tag stored turns and filter fetched turns by language so that
        # German context never bleeds into an English query and vice-versa.
        self.current_query_lang: str | None = None
        # ENGLISH (legacy) | NATIVE; set per turn from the orchestration flow.
        self.retrieval_language_mode: str = "ENGLISH"

        # Set by RetrievalGate when retrieval should be skipped.  Chatter reads
        # this and prints the clarification message instead of the LLM answer.
        self.clarification_response: str | None = None
        # When True, RAGChatImpl produces a copy of every retrieved local
        # PDF source with the chunk text highlighted, kept in memory only
        # (see `marked_documents`).  Chatter opens the highlighted PDF(s)
        # in the OS default viewer so the user can save via "Save As".
        # RAGChat: always True (saves locally). RAGChatService: True only
        # when SERVE_RAGCHATSERVICE_GROUNDED_DOCS=1 (set in ChatCompletionHandler).
        self.mark_text: bool = self.cfg.get_str("_FRIENDLY_NAME") == "RAGChat"
        # Output of the visual-marker pass: list of (source_path,
        # highlighted_pdf_bytes) tuples for the current query.  Populated
        # by RAGChatImpl when mark_text is True; consumed by Chatter.
        self.marked_documents: list[tuple[str, bytes]] = []
        # Raw text of every chunk sent to the LLM for this query.  Populated
        # by RAGChatImpl after chunk selection so that Grounder can
        # match answer sentences back to source content.
        self.chunk_texts_for_grounding: list[str] = []
        # Last generated answer content for this query. Stored so that
        # grounded sentences can be extracted and marked in PDFs after
        # answer generation completes.
        self.last_answer_content: str | None = None
        # Translated grounding proxy, set when the answer language differs
        # from the evidence language and the translation was grounded.
        # Maps displayed answer sentences to their translations so CLI and
        # PDF highlights match what the evidence check accepted. The
        # displayed answer is never replaced.
        self.grounding_proxy_text: str = ""
        self.grounding_proxy_sentences: dict[str, str] = {}
        self.grounding_language: str = ""
        self.answer_grounding_verified: bool = False
        # Last chosen chunks for this query. Stored so that orange grounding
        # can map grounded sentences back to their source documents.
        self.last_chosen_chunks: list[Any] = []
        self._reset_turn_state(retrieval_language=None)

    def reset_turn_state(self) -> None:
        """Reset per-turn retrieval/rewrite telemetry and language contract fields."""
        self._reset_turn_state(retrieval_language="english")
        self.debug(
            [
                "query",
                "orchestrator_flow",
                "retrieve_mode",
                "collection_name",
                "web_search",
            ],
            context="turn reset",
        )

    def debug(
        self,
        slots: list[str] | None = None,
        *,
        show_all: bool = False,
        context: str = "",
    ) -> None:
        """Display selected session state at debug level 3320.

        Set ``show_all`` to display all instance attributes. Dotted paths select
        object attributes, dictionary keys, or nonnegative list/tuple indices,
        for example ``keyword_action_split.retrieval_queries.0``. Numeric
        dictionary keys can be selected in the same way, with string keys taking
        precedence. Missing paths are shown explicitly. The current session's
        debug comparison mode is respected regardless of the global setting.
        """
        if not DebugHelper.check_session(self, 3320):
            return
        if show_all:
            if slots is not None:
                raise ValueError("Session debug accepts paths or show_all, not both")
            label = f"Session ({context})" if context else "Session"
            for name, value in vars(self).items():
                self.pretty.write("D", label, f"{name} = {value!r}", force=True)
            return
        if slots is None:
            raise ValueError("Session debug requires paths or show_all=True")
        # Preserve validation for untyped callers.
        if not isinstance(slots, list):  # pyright: ignore[reportUnnecessaryIsInstance]
            raise TypeError("Session debug slots must be a list of dotted paths")
        label = f"Session ({context})" if context else "Session"
        for path in slots:
            if (
                not isinstance(path, str)
                or not path
                or any(  # pyright: ignore[reportUnnecessaryIsInstance]
                    not part for part in path.split(".")
                )
            ):
                raise ValueError(f"Invalid session debug path: {path!r}")
            value: Any = self
            missing = False
            for part in path.split("."):
                if isinstance(value, Mapping):
                    mapping = cast(Mapping[object, Any], value)
                    if part in mapping:
                        value = mapping[part]
                    elif part.isdecimal() and int(part) in mapping:
                        value = mapping[int(part)]
                    else:
                        missing = True
                        break
                elif isinstance(value, (list, tuple)) and part.isdecimal():
                    sequence = cast(list[Any] | tuple[Any, ...], value)
                    index = int(part)
                    if index >= len(sequence):
                        missing = True
                        break
                    value = sequence[index]
                else:
                    try:
                        value = getattr(cast(Any, value), part)
                    except AttributeError:
                        missing = True
                        break
            rendered = "<not found>" if missing else repr(cast(Any, value))
            self.pretty.write("D", label, f"{path} = {rendered}", force=True)

    def _reset_turn_state(self, retrieval_language: str | None) -> None:
        # One-shot flag set when the user prefixes their query with "new:" or
        # "new topic:" to signal a deliberate topic change.  When True,
        # PromptRewrite.rewrite() skips the LLM call for this turn only.
        # RAGChatImpl resets it to False at the start of every _retrieve() call.
        self.force_skip_rewrite: bool = False
        self.keyword_action_split: KeywordActionSplit | None = None
        self.split_request_needs_context: bool | None = None
        self.resolved_subject_query: str | None = None
        self.final_prompt_check_md: str = ""
        self.final_answer_check_md: str = ""
        self.final_query_compliance_blocked: bool = False
        # An inherited subject skips redundant rewriting, not fresh retrieval.
        self.subject_reuse_eligible: bool = False
        # Query IDs are zero-based positions in split.retrieval_queries.
        # For ["Where do hedgehogs live?", "What do hedgehogs eat?"],
        # query ID 0 is the habitat query; query ID 1 is the diet query.
        # Keys are stable chunk identities from OrchestratorHelper.doc_identity.
        # Example: {"id:chunk-A": [0, 1]} means the chunk was found for both needs.
        self.keyword_action_query_ids: dict[str, list[int]] = {}
        # Raw cross-encoder scores per chunk AND need, rather than one score
        # against the entire compound request: {"id:chunk-A": {0: 4.2, 1: 0.3}}.
        # These associations do not reserve context slots or change selection.
        self.keyword_action_scores: dict[str, dict[int, float]] = {}
        # Each need's indexed query variants by document-language bucket.
        # Example: {0: {"de": "Lebensraum Igel", "en": "hedgehog habitat"}}.
        self.keyword_action_language_queries: dict[int, dict[str, str]] = {}
        self.keyword_action_status: str = "not_run"
        self.keyword_action_local_needs: int = 0
        self.keyword_action_keyword_leg: bool = False
        self.summarize: bool = False
        self.summary_grounding: bool = False
        self.grounding_language = ""
        self.browser_answer_content: str = ""
        self.summary_statements: list[SummaryStatement] = []
        # Set by RAGChatImpl to the effective (translated / rewritten) retrieval
        # query when it differs from the user's original input.  Chatter uses
        # this to show a notice at the top of the answer.
        self.effective_query: str | None = None
        # Why the query changed: "translated", "rewritten", or
        # "translated+rewritten".  Chatter uses this to pick the notice label.
        self.effective_query_reason: str | None = None
        # Distinct completed query forms, including shaped and alternate queries.
        self.retrieval_queries_used: list[str] = []
        self.retriever_best_scores: dict[str, RetrieverScoreSummary] = {}
        self.retriever_language_scores: dict[str, dict[str, RetrieverScoreSummary]] = {}
        self.vector_hyde_search_queries: set[str] | None = None
        self.vector_hyde_search_languages: set[str] | None = None
        self.fusion_summary: FusionSummary | None = None
        self.reranker_summary: RerankerSummary | None = None
        self.reranker_requested: bool | None = None
        self.referent_resolution: dict[str, Any] | None = None
        self.referent_expanded_query: str | None = None
        self.active_query_rewrite_mode: str | None = None
        self.indexed_query_notices: list[str] = []
        self.indexed_query_error: str | None = None
        self.indexed_query_warning_keys: set[tuple[str, str | None]] = set()
        self.orchestration_step_confidence: dict[str, str] = {}
        self.answer_confidence_result: AnswerConfidenceResult | None = None
        self.rerank_low_confidence_fallback_triggered: bool = False
        # Language contract fields for the query-normalisation pipeline.
        # user_language: language detected on the raw user turn (response side)
        # retrieval_language: target language used for retrieval queries
        # History rewrite inputs may already contain resolved references.
        # Split turns store each need's input/output pair separately.
        self.user_language: str | None = None
        # Interim (query_text, language) from this turn's first detection so
        # later pipeline stages reuse it instead of re-detecting the same text.
        self.interim_query_language: tuple[str, str] | None = None
        self.retrieval_language: str | None = retrieval_language
        self.history_rewrite_input_query: str | None = None
        self.history_rewrite_output_query: str | None = None
        self.history_rewrite_query_pairs: list[tuple[str | None, str | None]] = []
        self.rewrite_language: str | None = None
        self.final_retrieval_query: str | None = None
        # Query the cross-encoder scores against; None => use self.query.
        self.reranking_query: str | None = None
        # Summed per-search hits before fusion; not unique document counts.
        self.guardrail_retrieval_hit_count: int | None = None
        self.main_retrieval_hit_count: int | None = None
        # Raw user query after topic-prefix stripping, captured before
        # translation/rewrite normalization.
        self.user_query_original: str | None = None
        # Original-language retrieval leg diagnostics.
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
        # Rewrite failure and its specific cause, consumed by RetrievalGate.
        self.rewrite_was_underspecified: bool = False
        self.rewrite_underspecified_reason: str = ""
        self.rewrite_failure_kind: str = ""
