"""Typed shared-state contract for RAGChatImpl responsibility classes."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from typing import Sequence, Tuple

    from langchain_chroma import Chroma
    from langchain_core.documents import Document

    from AI.AIHelpers import AIHelpers
    from AI.TokenBudget import TokenBudget
    from Chat.ChatContext import ChatContext
    from Chat.ConfidenceEvaluator import ConfidenceEvaluator
    from Chat.Query.PromptRewrite import PromptRewrite
    from Chat.RetrievalGate import RetrievalGate
    from chromadb import Collection
    from Compliance.SharedHelpers import SharedHelpers
    from Config.Config import Config
    from Globals.Session import Session
    from Gui.PrettyWriter import PrettyWriter
    from Helpers.ConfidenceLogger import ConfidenceLogger
    from Helpers.FileUtils import FileUtils
    from Helpers.Helpers import Helpers
    from Helpers.PerfLogger import PerfLogger
    from Orchestrator.Orchestrator import Orchestrator
    from Orchestrator.OrchestratorTypes import VectorStageResult
    from Retrievers.BM25Retriever import BM25Retriever
    from Retrievers.GraphRetriever import GraphRetriever
    from Retrievers.HyDE import HyDE
    from Retrievers.RegexRetriever import RegexRetriever
    from Retrievers.WebPreFilter import WebPreFilter
    from Retrievers.WebRetriever import WebRetriever
    from Retrievers.WebSearchFilter import WebSearchFilter


class RagRetrievalContext(Protocol):
    aiHelpers: AIHelpers

    _fileUtils: FileUtils

    _shared: SharedHelpers

    _translation_backend: str

    bm25_retriever: BM25Retriever

    cfg: Config

    chatContext: ChatContext

    collection: Collection | None

    collection_name: str

    confidenceEvaluator: ConfidenceEvaluator

    confidence_logger: ConfidenceLogger

    cross_encoder_model_name: str

    cross_encoder_query_instruction: str

    embedder: Any

    graph_retriever: GraphRetriever

    hyde_retriever: HyDE

    helperInstance: Helpers

    intent_filter: WebSearchFilter

    orchestrator: Orchestrator

    perf_logger: PerfLogger

    persist_directory: str | None

    pretty: PrettyWriter

    promptRewrite: PromptRewrite

    regex_retriever: RegexRetriever

    retrievalGate: RetrievalGate

    tokenBudget: TokenBudget

    vector_store: Chroma | None

    web_pre_filter: WebPreFilter

    web_retriever: WebRetriever

    x_encoder: Any

    def set_vector_store(self, mySession: Session) -> bool: ...

    def set_vector_store_for_retrieval(self, mySession: Session) -> bool:
        """Select the session's vector store during an active retrieval."""
        ...

    def prepare_session(self, mySession: Session) -> str:
        """Prepare per-turn state and return the original user query."""
        ...

    def normalize_query(
        self, mySession: Session, user_query_original: str
    ) -> tuple[str, list[str]]:
        """Normalize the user query and return its retrieval variants."""
        ...

    def check_gates(self, mySession: Session, final_query: str) -> bool:
        """Apply query gates and indicate whether retrieval may continue."""
        ...

    def build_context(self, mySession: Session, chosen: list[Any]) -> Tuple[str, int]:
        """Format selected documents as the grounded model context."""
        ...

    def print_web_debug(self, docs: list[Any]) -> None:
        """Print diagnostic scores and source details for web results."""
        ...

    @staticmethod
    def _chroma_where(flt: "dict[str, Any] | None") -> "dict[str, Any] | None": ...

    def _vector_kwargs(self, mySession: Session) -> "dict[str, Any]": ...

    def _set_vector_store(self, mySession: Session) -> bool: ...

    def _get_rerank_language_queries(self) -> dict[str, str]:
        """Return rerank queries keyed by detected language."""
        ...

    def _predict_rerank_scores(
        self,
        candidates: list[Any],
        pairs: list[tuple[str, str]],
        queries_by_language: dict[str, str] | None = None,
    ) -> list[float]: ...

    def _select_best_rerank_language(
        self, candidates: list[Any], raw_scores: list[float]
    ) -> tuple[list[Any], list[float], str | None]: ...

    def _predict_keyword_action_scores(
        self, mySession: Session, candidates: list[Any], pairs: list[tuple[str, str]]
    ) -> list[float]:
        """Score split-query candidates against their associated information needs."""
        ...

    def _rerank(self, mySession: Session, all_docs: list[Any]) -> list[Any]:
        """Rerank retrieved documents against the active session query."""
        ...

    def _print_chroma_debug(
        self, docs: Sequence[Any], *, channel: str = "Chroma"
    ) -> None: ...

    def _get_translator(self, backend: str) -> Any: ...

    def retrieve(self, mySession: Session) -> Tuple[str, int]: ...

    def _retrieve(self, mySession: Session) -> Tuple[str, int]: ...

    @staticmethod
    def parse_chat_command(query: str) -> tuple[str, str]:
        """Separate an in-chat command prefix from its argument."""
        ...

    @staticmethod
    def summary_selection_warning(session: Session, target: str = "") -> str | None: ...

    def retrieve_summary_documents(
        self, session: Session, target: str = ""
    ) -> list[Document]: ...

    def indexed_file_metadata(
        self, session: Session, file_names: list[str]
    ) -> list[dict[str, Any]]: ...

    def _prepare_session(self, mySession: Session) -> str: ...

    def _drain_lang_detection_confidence_events(self, mySession: Session) -> None: ...

    def _resolve_turn_translation_backend(
        self, mySession: Session
    ) -> tuple[str, Any]: ...

    def _resolve_referents(self, mySession: Session, query: str) -> str:
        """Expand or clarify references using the current conversation history."""
        ...

    def _detect_raw_query_language(self, mySession: Session, raw_query: str) -> str:
        """Detect and store the language of the unnormalized user query."""
        ...

    @staticmethod
    def _is_native_retrieval(mySession: Session) -> bool: ...

    def _translate_query_to_english(
        self,
        query_text: str,
        source_language: str,
        translator: Any,
        backend: str,
        log_prefix: str,
    ) -> tuple[str, bool]: ...

    def _rewrite_query(
        self, mySession: Session, *, original_subject: str | None = None
    ) -> tuple[str, bool]: ...

    def _retry_native_rewrite_language(
        self, mySession: Session, rewrite_language: str
    ) -> None: ...

    def _rewrite_subject_query(
        self, mySession: Session, subject: str, *, original_subject: str | None = None
    ) -> tuple[str, bool]: ...

    def _apply_post_rewrite_translation(
        self, mySession: Session, rewrite_language: str, translator: Any, backend: str
    ) -> bool: ...

    def _log_query_language_drift(
        self,
        mySession: Session,
        raw_query_language: str,
        history_rewrite_input_query: str,
    ) -> None: ...

    def _set_effective_query_metadata(
        self,
        mySession: Session,
        final_query: str,
        user_query_original: str,
        was_translated: bool,
        was_rewritten: bool,
    ) -> None: ...

    def _normalize_query(
        self, mySession: Session, user_query_original: str
    ) -> tuple[str, list[str]]: ...

    def _check_gates(self, mySession: Session, final_query: str) -> bool: ...

    @staticmethod
    def resolve_file_filter(mySession: Session) -> dict[str, Any] | None:
        """Build a retrieval filter from the file or path selected in the session."""
        ...

    def _query_language_label(
        self, mySession: Session, *, file_filter: dict[str, Any] | None = None
    ) -> str: ...

    def normalize_language_bucket(self, language: Any) -> str | None:
        """Normalize a language label to the retrieval pipeline's language bucket."""
        ...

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
        """Shape primary and guardrail queries for indexed retrieval stages."""
        ...

    def _expand_indexed_query_with_synonyms(self, query: str) -> str: ...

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
    ) -> tuple[list[Any], int, int]: ...

    def run_vector_retriever_with_guardrail(
        self,
        *,
        mySession: Session,
        main_retrieval_query: str,
        secondary_guardrail_query: str,
        use_guardrail: bool,
        alternate_queries: list[str],
    ) -> VectorStageResult:
        """Run vector retrieval for primary, guardrail, and alternate queries."""
        ...

    @staticmethod
    def mode_flags_for_local_retrievers(
        retrieve_mode: str,
    ) -> tuple[bool, bool, bool, bool]:
        """Resolve which local retrievers a retrieval mode enables."""
        ...

    @staticmethod
    def _is_guardrail_query_active(
        main_retrieval_query: str, secondary_guardrail_query: str
    ) -> bool:
        """Return whether the guardrail query adds a distinct retrieval leg."""
        ...

    def _resolve_guardrail_queries(
        self, *, main_retrieval_query: str, flow_translation_source_query: str
    ) -> tuple[str, str, bool]:
        """Select the primary and guardrail queries for the active turn."""
        ...

    @staticmethod
    def accumulate_retrieval_hit_counts(
        current_guardrail_hits: int,
        current_main_hits: int,
        additional_guardrail_hits: int,
        additional_main_hits: int,
    ) -> tuple[int, int]:
        """Add returned hits separately for main and guardrail searches."""
        ...

    def indexed_retriever_specs(
        self,
        mySession: Session,
        *,
        bm25_enabled: bool,
        graph_enabled: bool,
        regex_enabled: bool,
    ) -> list[tuple[str, bool, float, Any, int, Any]]:
        """Build configured indexed-retriever invocations for this flow."""
        ...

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
        """Run enabled indexed retrievers and collect their stage results."""
        ...

    def store_guardrail_retrieval_hit_counts(
        self,
        mySession: Session,
        *,
        guardrail_retrieval_hit_count: int,
        main_retrieval_hit_count: int,
    ) -> None:
        """Store top-k counts for the primary and guardrail retrieval legs."""
        ...

    def _fetch_local_docs(
        self,
        mySession: Session,
        retrieve_mode: str,
        main_retrieval_query: str,
        alternate_queries: list[str],
        flow_translation_source_query: str = "",
    ) -> tuple[list[Any], list[Any], list[Any], list[Any]]: ...

    def _fetch_web_docs(
        self, mySession: Session, retrieve_mode: str, user_query_original: str
    ) -> list[Any]: ...

    def _merge_local_docs_by_language(
        self,
        local_active: list[list[Any]],
        labels: list[str],
        weights: list[float],
        *,
        rrf_k: int,
        limit: int | None,
        session: Session | None = None,
    ) -> tuple[list[Any], int | None, float | None] | None: ...

    def _merge_and_select(
        self,
        mySession: Session,
        vector_docs: list[Any],
        bm25_docs: list[Any],
        graph_docs: list[Any],
        regex_docs: list[Any],
        web_docs: list[Any],
        hyde_docs: list[Any] | None = None,
    ) -> list[Any]:
        """Merge retriever results, rerank candidates, and select final chunks."""
        ...

    def _build_context(
        self, mySession: Session, chosen: list[Any]
    ) -> Tuple[str, int]: ...

    def _mark_sources(
        self, mySession: Session, chosen: list[Any], *, summary: bool = False
    ) -> None: ...

    def _group_chunks_by_file(self, chosen: list[Any]) -> "dict[str, list[Any]]": ...

    def _resolve_mark_colors(self) -> "tuple[str, str]": ...

    def _produce_marked_bytes(
        self,
        grouped: "dict[str, list[Any]]",
        grounded_snippets: "dict[str, list[Any]]",
        highlight_color: str,
    ) -> "list[tuple[str, bytes]]": ...

    def _mark_pdfs_in_parallel(
        self, jobs: "list[tuple[str, Any, list[Any]]]", highlight_color: str
    ) -> "dict[str, bytes]": ...

    def _print_bm25_debug(self, docs: list[Any]) -> None: ...

    def _print_graph_debug(self, docs: list[Any]) -> None: ...

    def _print_single_score_retriever_debug(
        self,
        docs: list[Any],
        *,
        channel: str,
        score_header: str,
        score_key: str,
        file_header: str,
        file_key: str,
    ) -> None: ...

    def _print_regex_debug(self, docs: list[Any]) -> None: ...

    def _print_web_prefilter_debug(
        self, kept: list[Any], dropped: list[Any], filter_name: str, threshold: float
    ) -> None:
        """Report which web results passed or failed the configured prefilter."""
        ...

    def _print_web_debug(self, docs: list[Any]) -> None: ...

    def _print_merged_debug(self, docs: list[Any]) -> None: ...

    def _generate_alternate_queries(
        self, query: str, mySession: "Session"
    ) -> list[str]: ...

    def _remove_similar_chunks(
        self, docs: list[Any], threshold: float
    ) -> list[Any]: ...
