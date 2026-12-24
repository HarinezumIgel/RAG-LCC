from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from Chat.Query.KeywordActionSplitter import KeywordActionSplit


@dataclass(frozen=True)
class RetrieverScoreSummary:
    """Best native score observed across a retriever's successful searches."""

    best: float | None = None
    hits: int = 0
    missing_scores: int = 0


@dataclass(frozen=True)
class FusionSummary:
    mode: str
    candidates: int | None
    after_cap: int
    best_rrf: float | None = None


@dataclass(frozen=True)
class RerankerSummary:
    scored: int
    best_logit: float | None = None
    mean_top3: float | None = None
    nonfinite: int = 0


@dataclass
class RetrievalPlan:
    user_query_original: str
    final_query: str
    alternate_queries: list[str]
    retrieve_mode: str
    main_retrieval_query: str
    flow_translation_source_query: str
    keyword_action_split: KeywordActionSplit | None = None


@dataclass
class LocalDocs:
    vector_docs: list[Any]
    bm25_docs: list[Any]
    graph_docs: list[Any]
    regex_docs: list[Any]
    hyde_docs: list[Any] = field(default_factory=list[Any])
    hyde_enabled: bool = False


@dataclass(frozen=True)
class GuardrailInputs:
    main_retrieval_query: str
    secondary_guardrail_query: str
    use_guardrail: bool


@dataclass(frozen=True)
class OriginalQueryLeg:
    enabled: bool
    query: str
    language_bucket: str | None
    reason: str


@dataclass(frozen=True)
class IndexedStageIteration:
    """One language-filtered query variant shared by BM25, Graph, and Regex."""

    language_bucket: str | None
    file_filter: dict[str, Any] | None
    main_retrieval_query: str
    secondary_guardrail_query: str
    is_alternate: bool = False


@dataclass
class IndexedStageState:
    """Indexed planning settings and temporary state owned by one orchestrator.

    Shares planned language/query iterations, flow switches, and alternate
    queries between the planner, executor, and local retrieval pipeline.
    Nested stages restore temporary fields after use; turn-specific settings
    are refreshed for each retrieval.
    """

    prepared_iterations: list[IndexedStageIteration] | None = None
    shape_queries: bool = True
    suppress_dispatch_trace: bool = False
    alternate_queries: list[str] = field(default_factory=lambda: [])
    flow_name: str = "N/A"
    main_retrieval_query_source: str = "REWRITTEN_QUERY"
    secondary_guardrail_query_source: str = "TRANSLATED_QUERY"
    guardrail_enabled: bool = True
    enable_translation: bool = True
    enable_wordnet_expansion: bool = True


@dataclass(frozen=True)
class IndexedStageResult:
    bm25_docs: list[Any]
    graph_docs: list[Any]
    regex_docs: list[Any]
    guardrail_retrieval_hit_count: int
    main_retrieval_hit_count: int


@dataclass(frozen=True)
class VectorStageResult:
    vector_docs: list[Any]
    guardrail_retrieval_hit_count: int
    main_retrieval_hit_count: int
    alternate_queries: list[str] | None = None


@dataclass(frozen=True)
class LocalStageInputs:
    vector_enabled: bool
    bm25_enabled: bool
    graph_enabled: bool
    regex_enabled: bool
    indexed_query_shaping: bool
    main_retrieval_query: str
    secondary_guardrail_query: str
    use_guardrail: bool
    alternate_queries: list[str]
    file_filter: dict[str, Any] | None
    original_language_retrieval_leg: OriginalQueryLeg


@dataclass(frozen=True)
class LocalStageResult:
    local_docs: LocalDocs
    guardrail_retrieval_hit_count: int
    main_retrieval_hit_count: int


@dataclass(frozen=True)
class PostGatePipelineInputs:
    flow_name: str
    main_retrieval_query_source: str
    secondary_guardrail_query_source: str
    enable_guardrail_leg: bool
    retrieve_mode: str
    main_retrieval_query: str
    alternate_queries: list[str]
    flow_translation_source_query: str
    user_query_original: str
    resolved_guardrail: GuardrailInputs
    enable_indexed_query_shaping: bool
    enable_indexed_query_translation: bool
    enable_indexed_query_wordnet_expansion: bool
    enable_original_language_vector_leg: bool
    enable_vector_retriever: bool
    enable_bm25_retriever: bool
    enable_graph_retriever: bool
    enable_regex_retriever: bool
    enable_hyde_retriever: bool = False


@dataclass(frozen=True)
class PreGatePipelineResult:
    should_abort: bool
    post_gate_inputs: PostGatePipelineInputs | None


@dataclass(frozen=True)
class StageExecutionGates:
    web_mode: str
    local_stage_enabled: bool
    web_stage_enabled: bool


@dataclass(frozen=True)
class OrchestrationFlowProfile:
    name: str
    main_retrieval_query_source: str
    secondary_guardrail_query_source: str
    enable_guardrail_leg: bool
    enable_original_language_vector_leg: bool
    enable_indexed_query_shaping: bool
    enable_indexed_query_translation: bool
    enable_indexed_query_wordnet_expansion: bool
    enable_vector_alternate_queries: bool
    enable_query_rewrite: bool
    enable_pronoun_substitution: bool
    enable_vector_retriever: bool
    enable_bm25_retriever: bool
    enable_graph_retriever: bool
    enable_regex_retriever: bool
    enable_rerank: bool
    enable_low_score_fallback: bool
    enable_low_recall_rescue: bool
    enable_grounding: bool
    confidence_evaluation: str = "both"
    # REWRITTEN_QUERY uses the normalized query as the reranking fallback.
    reranking_query_source: str = "REWRITTEN_QUERY"
    # ENGLISH: normalize the query to English (legacy). NATIVE: keep the query
    # in the user's language through rewrite, retrieval and rerank.
    retrieval_language_mode: str = "ENGLISH"
    enable_keyword_action_splitter: bool = False
    enable_hyde_retriever: bool = False
    explanation: str = ""


IndexedSpec = tuple[str, bool, float, Any, int, Any]
INDEXED_RETRIEVER_LABELS = ("BM25", "Graph", "Regex")
