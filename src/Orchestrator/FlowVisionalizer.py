"""Turn-scoped, searchable view of the configured retrieval flow."""

from __future__ import annotations

import os
import sys
from contextlib import contextmanager
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable, Generator

from Gui.Colors import FLOW_MARKER_BACKGROUNDS, FLOW_STATUS_COLORS, RESET
from Helpers.DebugHelper import DebugHelper

if TYPE_CHECKING:
    from Globals.Session import Session
    from Gui.PrettyWriter import PrettyWriter
    from Orchestrator.OrchestratorTypes import OrchestrationFlowProfile


@dataclass(frozen=True)
class _Step:
    marker: str
    label: str
    group: str
    depth: int = 0
    switch: str | None = None
    condition: str = ""
    answer: bool = False
    iterative: bool = False


_STEPS: tuple[_Step, ...] = (
    _Step("F01", "Prepare turn", "query"),
    _Step("F02", "Detect input language", "query"),
    _Step(
        "F03", "Resolve references", "query", condition="if rewrite mode is eligible"
    ),
    _Step("F04", "Split request", "query", switch="enable_keyword_action_splitter"),
    _Step(
        "F05",
        "Translate input query",
        "query",
        1,
        condition="if needed",
        iterative=True,
    ),
    _Step(
        "F06",
        "Contextual query rewrite",
        "query",
        1,
        "enable_query_rewrite",
        "if eligible",
        iterative=True,
    ),
    _Step(
        "F07",
        "Retry native-language rewrite",
        "query",
        1,
        condition="if needed",
        iterative=True,
    ),
    _Step(
        "F15",
        "Translate rewritten query",
        "query",
        1,
        condition="if needed",
        iterative=True,
    ),
    _Step("F08", "Generate alternate queries", "query", condition="if eligible"),
    _Step("F09", "Query compliance filter chain", "gate", 1, iterative=True),
    _Step("F10", "Query guard model", "gate", 1, iterative=True),
    _Step(
        "F11",
        "Service intent check",
        "gate",
        1,
        condition="service only",
        iterative=True,
    ),
    _Step("F12", "Pronoun-resolution gate", "gate", 1, iterative=True),
    _Step("F13", "Local intent check", "gate", 1, iterative=True),
    _Step("F14", "Select vector store", "gate"),
    _Step(
        "F20",
        "Indexed WordNet expansion",
        "indexed",
        2,
        "enable_indexed_query_wordnet_expansion",
        "if eligible",
        iterative=True,
    ),
    _Step(
        "F21",
        "Indexed query translation",
        "indexed",
        2,
        "enable_indexed_query_translation",
        "if needed",
        iterative=True,
    ),
    _Step(
        "F22", "Vector search", "vector", 1, "enable_vector_retriever", iterative=True
    ),
    _Step(
        "F23",
        "BM25 search",
        "bm25",
        2,
        "enable_bm25_retriever",
        "per language / query",
        iterative=True,
    ),
    _Step(
        "F24",
        "Graph search",
        "indexed",
        2,
        "enable_graph_retriever",
        "per language / query",
        iterative=True,
    ),
    _Step(
        "F25",
        "Regex search",
        "indexed",
        2,
        "enable_regex_retriever",
        "per language / query",
        iterative=True,
    ),
    _Step(
        "F26",
        "Fuse main and secondary results",
        "fusion",
        1,
        "enable_guardrail_leg",
        "if secondary hits",
        iterative=True,
    ),
    _Step(
        "F27",
        "Merge original-query results",
        "fusion",
        1,
        "enable_original_language_vector_leg",
        "if eligible",
        iterative=True,
    ),
    _Step(
        "F28",
        "Merge indexed alternate variants",
        "fusion",
        1,
        condition="if alternatives exist",
        iterative=True,
    ),
    _Step(
        "F29",
        "Merge split-question results",
        "fusion",
        switch="enable_keyword_action_splitter",
        condition="if split",
    ),
    _Step("F30", "Generate hypothetical passage", "hyde", 0, "enable_hyde_retriever"),
    _Step("F31", "HyDE vector search", "hyde", 1, "enable_hyde_retriever"),
    _Step(
        "F32",
        "Translate hypothetical passage",
        "hyde",
        2,
        "enable_hyde_retriever",
        "per eligible language",
        iterative=True,
    ),
    _Step("F33", "Merge HyDE variants", "hyde", 1, "enable_hyde_retriever"),
    _Step("F34", "Web search", "web", condition="if enabled and permitted"),
    _Step("F35", "Web BM25 prefilter", "web", 1, condition="if enabled and hits"),
    _Step("F36", "Web cosine prefilter", "web", 1, condition="if enabled and hits"),
    _Step("F40", "Local candidate fusion", "fusion"),
    _Step("F47", "Cap local candidates", "assembly"),
    _Step("F48", "Append web candidates", "assembly", condition="if web hits"),
    _Step("F41", "Chunk deduplication", "dedup", condition="if enabled and candidates"),
    _Step("F42", "Reranking", "rerank", switch="enable_rerank"),
    _Step("F45", "Chunk selection", "selection"),
    _Step(
        "F43",
        "Low-score fallback",
        "selection",
        1,
        "enable_low_score_fallback",
        "if threshold conditions hold",
    ),
    _Step(
        "F44",
        "Low-recall rescue",
        "selection",
        1,
        "enable_low_recall_rescue",
        "if eligible",
    ),
    _Step("F46", "Build context", "context"),
    _Step("F49", "Compute retrieval confidence", "confidence", 1),
    _Step("F50", "Generate answer", "answer", answer=True),
    _Step("F51", "Answer compliance", "answer", answer=True),
    _Step(
        "F52",
        "Verify grounding",
        "answer",
        switch="enable_grounding",
        condition="if mark_text and eligible",
        answer=True,
    ),
    _Step(
        "F55", "LLM answer-text review", "answer", condition="if enabled", answer=True
    ),
    _Step(
        "F53", "Heuristic diagnostics", "answer", condition="if enabled", answer=True
    ),
    _Step(
        "F54",
        "Mark answer evidence",
        "answer",
        switch="enable_grounding",
        condition="if eligible",
        answer=True,
    ),
    _Step(
        "F56",
        "Mark source documents",
        "answer",
        switch="enable_grounding",
        condition="if eligible",
        answer=True,
    ),
)
_BY_ID = {step.marker: step for step in _STEPS}
_VARIANTS: dict[str, tuple[str, ...]] = {
    "F20": ("main", "secondary", "alternate", "keyword"),
    "F21": ("main", "secondary", "alternate", "keyword"),
    "F22": ("main", "secondary", "alternate", "original"),
    "F23": ("main", "secondary", "alternate", "original", "keyword"),
    "F24": ("main", "secondary", "alternate", "original"),
    "F25": ("main", "secondary", "alternate", "original"),
    "F26": ("Vector", "BM25", "Graph", "Regex"),
    "F27": ("Vector", "indexed"),
    "F31": ("primary", "translated"),
    "F40": ("overall", "per-language"),
    "F42": ("overall", "per-question"),
}
_SCHEDULED = {
    "F01",
    "F02",
    "F04",
    "F09",
    "F10",
    "F12",
    "F13",
    "F14",
    "F42",
    "F45",
    "F46",
    "F49",
}
_INDENT_WIDTH = 4
_CONTROLS = {
    "F03": "session: query_rewrite",
    "F04": "session: keyword_action_splitter",
    "F05": "session: retrieval_language",
    "F06": "session: query_rewrite",
    "F07": "session: query_rewrite",
    "F15": "session: retrieval_language",
    "F08": "config: _MULTI_QUERY.enabled; session: keyword_action_splitter",
    "F20": "session: indexed_wordnet, per_language_indexed_query",
    "F21": "session: indexed_translate, per_language_indexed_query",
    "F22": "session: vector, vector_weight",
    "F23": "session: bm25, bm25_weight",
    "F24": "session: graph, graph_weight",
    "F25": "session: regex, regex_weight",
    "F26": "session: secondary_query",
    "F27": "session: orig_lang_vector",
    "F28": "session: per_language_indexed_query, keyword_action_splitter, indexed_queries_alternatives",
    "F29": "session: keyword_action_splitter",
    "F30": "session: hyde, hyde_weight",
    "F31": "session: hyde, hyde_weight",
    "F32": "session: hyde, hyde_weight, indexed_translate, per_language_indexed_query",
    "F33": "session: hyde, hyde_weight",
    "F34": "session: web_search; env: WEB_SEARCH_MODE",
    "F35": "config: _WEB_SEARCH.bm25_pre_filter",
    "F36": "config: _WEB_SEARCH.cosine_pre_filter",
    "F48": "session: web_search; env: WEB_SEARCH_MODE",
    "F41": "config: _CHUNK_DEDUP.enabled",
    "F42": "session: rerank",
    "F43": "session: low_score_fallback, rerank, rerank_low_score_fallback",
    "F44": "session: low_recall_rescue, rerank",
    "F52": "session: grounding, mark_text",
    "F53": "session: confidence_evaluation",
    "F54": "session: grounding, mark_text",
    "F55": "session: confidence_evaluation",
    "F56": "session: grounding, mark_text",
}


def _control(step: _Step, variant: str) -> str:
    control = _CONTROLS.get(step.marker, "–")
    if step.marker in {"F20", "F21", "F22", "F23", "F24", "F25"}:
        if variant == "secondary":
            control += ", secondary_query"
        elif variant == "original":
            control += ", orig_lang_vector"
        elif variant == "keyword":
            control += ", keyword_action_splitter"
        elif variant == "alternate":
            if step.marker == "F22":
                control += ", vector_alternates, keyword_action_splitter"
            else:
                control += (
                    ", keyword_action_splitter"
                    if step.marker in {"F20", "F21"}
                    else "; session: per_language_indexed_query, keyword_action_splitter"
                )
                control += ", indexed_queries_alternatives"
    if step.marker == "F31" and variant == "translated":
        control += "; session: indexed_translate, per_language_indexed_query"
    if step.marker == "F26" and variant in {"Vector", "BM25", "Graph", "Regex"}:
        retriever = variant.lower()
        control += f", {retriever}, {retriever}_weight"
    if step.marker == "F27":
        control += (
            ", vector, vector_weight" if variant == "Vector" else ", bm25, graph, regex"
        )
    if step.marker == "F40" and variant == "per-language":
        return "session: rerank"
    if step.marker == "F42" and variant == "per-question":
        return "session: rerank, keyword_action_splitter"
    return control


def _compact_control(control: str, bases: dict[str, str]) -> str:
    if control == "–":
        return control
    candidates: list[str] = []
    for base, reference in bases.items():
        suffix = control[len(base) :]
        if control == base:
            candidates.append(f"= {reference}")
        elif control.startswith(base) and suffix.startswith((", ", "; ")):
            candidates.append(f"= {reference} + {suffix[2:]}")
    return min((control, *candidates), key=len)


_CHART_STEP_WIDTH = max(
    _INDENT_WIDTH
    * (2 if step.marker == "F31" and variant == "translated" else step.depth)
    + len(f"[{step.marker}] * {variant} {step.label}")
    for step in _STEPS
    for variant in _VARIANTS.get(step.marker, ("",))
)


class FlowVisionalizer:
    """Render a planned flow and record its actual operation boundaries."""

    def __init__(
        self,
        pretty: PrettyWriter,
        *,
        include_answer: bool,
        line_sink: Callable[[str], None] | None = None,
    ) -> None:
        self.pretty = pretty
        self.line_sink = line_sink
        self.include_answer = include_answer
        self.rendered = False
        self.charted = False
        self.finished = False
        self.reason: str | None = None
        self.fields: dict[str, str] = {}
        self.use_color = bool(sys.stdout.isatty() and "NO_COLOR" not in os.environ)

    def _emit(self, message: str, **kwargs: Any) -> None:
        if self.line_sink is not None:
            self.line_sink(message)
        else:
            self.pretty.write("I", "Flow", message, **kwargs)

    @classmethod
    @contextmanager
    def scope(
        cls,
        session: Session,
        pretty: PrettyWriter,
        *,
        include_answer: bool,
    ) -> Generator[FlowVisionalizer | None, None, None]:
        existing = getattr(session, "_flow_visualizer", None)
        if existing is not None:
            yield existing
            return
        if not getattr(
            session, "flow_visualizer", True
        ) or not DebugHelper.check_session(session, 3000):
            yield None
            return
        tracker: FlowVisionalizer = cls(pretty, include_answer=include_answer)
        session._flow_visualizer = tracker  # pyright: ignore[reportPrivateUsage]
        try:
            yield tracker
        except BaseException:
            tracker.reason = tracker.reason or "flow interrupted by an error"
            raise
        finally:
            try:
                tracker.finish()
            finally:
                session._flow_visualizer = None  # pyright: ignore[reportPrivateUsage]

    @staticmethod
    def print_label(
        session: Session | None,
        marker: str | None,
        message: str,
        *,
        variant: str = "",
    ) -> None:
        tracker = getattr(session, "_flow_visualizer", None)
        if (
            marker is not None
            and tracker is not None
            and tracker.rendered
            and not tracker.finished
        ):
            context = tracker.fields
            if not variant and marker in {"F20", "F21", "F22", "F23", "F24", "F25"}:
                variant = (
                    context.get("leg")
                    if context.get("leg") in {"original", "keyword"}
                    else context.get("variant", "main")
                )
            elif not variant and marker == "F31":
                variant = context.get("leg", "primary")
            elif not variant and marker == "F42":
                variant = "overall"
            fields = " ".join(
                f"{key}={value}"
                for key, value in context.items()
                if key not in {"leg", "variant"}
                and not (
                    key == "question"
                    and (
                        variant in {"secondary", "original", "keyword"}
                        or marker in {"F26", "F27"}
                    )
                )
            )
            translated_hyde = marker == "F31" and variant == "translated"
            language_fusion = marker == "F40" and variant == "per-language"
            question_rerank = marker == "F42" and variant == "per-question"
            tracker._write(
                _BY_ID[marker],
                f"{fields} {message}".strip(),
                variant=variant,
                depth=2 if translated_hyde else None,
                iterative=(
                    True
                    if translated_hyde or language_fusion or question_rerank
                    else None
                ),
            )

    @staticmethod
    def abort(session: Session, reason: str) -> None:
        tracker = getattr(session, "_flow_visualizer", None)
        if isinstance(tracker, FlowVisionalizer):
            tracker.reason = reason

    @staticmethod
    def finish_session(session: Session) -> None:
        tracker = getattr(session, "_flow_visualizer", None)
        if isinstance(tracker, FlowVisionalizer):
            tracker.finish()

    @staticmethod
    def set_context(session: Session, **fields: str) -> dict[str, str] | None:
        tracker = getattr(session, "_flow_visualizer", None)
        if tracker is None or not tracker.rendered:
            return None
        previous = tracker.fields
        tracker.fields = {**previous, **fields}
        return previous

    @staticmethod
    def restore_context(session: Session, previous: dict[str, str] | None) -> None:
        tracker = getattr(session, "_flow_visualizer", None)
        if tracker is not None and previous is not None:
            tracker.fields = previous

    def _write(
        self,
        step: _Step,
        message: str,
        *,
        variant: str = "",
        status: str = "",
        control: str | None = None,
        status_width: int = 0,
        depth: int | None = None,
        iterative: bool | None = None,
    ) -> None:
        marker = f"[{step.marker}]"
        indentation = _INDENT_WIDTH * (step.depth if depth is None else depth)
        is_iterative = step.iterative if iterative is None else iterative
        prefix = f"{' ' * indentation}{marker}{' *' if is_iterative else ''}{' ' + variant if variant else ''} {step.label}"
        line = (
            f"{prefix:<{_CHART_STEP_WIDTH}} | {message:<{status_width}} | {control}"
            if control is not None
            else f"{prefix}: {message}"
        )
        color = FLOW_MARKER_BACKGROUNDS[step.group]

        def style(text: str) -> str:
            if not self.use_color:
                return text
            text = text.replace(marker, f"{RESET}{color}{marker}{RESET}", 1)
            status_color = FLOW_STATUS_COLORS.get(status)
            colored_status = message if status == "– off" else status
            return (
                text.replace(
                    colored_status, f"{status_color}{colored_status}{RESET}", 1
                )
                if status_color
                else text
            )

        self._emit(line, force=True, display_formatter=style, wrap=False)

    def chart(self, profile: OrchestrationFlowProfile, session: Session) -> None:
        self.charted = True
        rows: dict[tuple[str, str], tuple[str, str, str]] = {}
        for step in _STEPS:
            if step.answer and not self.include_answer:
                continue
            for variant in _VARIANTS.get(step.marker, ("",)):
                reason = self._disabled_reason(step, variant, profile, session)
                scheduled = (
                    step.marker in _SCHEDULED
                    and not (step.marker == "F42" and variant == "per-question")
                ) or (step.marker == "F22" and variant == "main")
                status = (
                    "– off"
                    if reason
                    else "✓ scheduled" if scheduled else "? conditional"
                )
                detail = reason or (
                    "if split and local candidates"
                    if step.marker == "F42" and variant == "per-question"
                    else step.condition
                )
                rows[(step.marker, variant)] = (
                    status,
                    f"{status}: {detail}" if detail else status,
                    reason,
                )
        status_width = max(len(row[1]) for row in rows.values())

        def style_legend(text: str) -> str:
            if self.use_color:
                for token, color in FLOW_STATUS_COLORS.items():
                    text = text.replace(token, f"{color}{token}{RESET}", 1)
            return text

        self._emit(
            f"Flow {profile.name}: ✓ scheduled if reached; ? conditional; – off",
            force=True,
            display_formatter=style_legend,
        )
        self._emit(
            "Control: = row reuses its controls; + adds controls (unqualified names use the last source).",
            force=True,
        )
        self._emit(
            f"{'Step':<{_CHART_STEP_WIDTH}} | {'Status':<{status_width}} | Control",
            force=True,
            wrap=False,
        )
        headings: dict[str, tuple[tuple[int, str], ...]] = {
            "F05": ((0, "For each question (if split; otherwise once):"),),
            "F09": ((0, "For each final query:"),),
            "F20": (
                (0, "For each question (if split; otherwise once):"),
                (1, "For each indexed language (xy), before local searches:"),
            ),
            "F23": ((1, "For each BM25 language and query variant (xy):"),),
            "F24": ((1, "For each Graph/Regex language and query variant (xy):"),),
            "F32": ((1, "For each additional HyDE language (xy):"),),
        }
        control_bases: dict[str, str] = {}
        for step in _STEPS:
            if step.answer and not self.include_answer:
                continue
            if step.marker in headings:
                for depth, heading in headings[step.marker]:
                    self._emit(
                        f"{' ' * (_INDENT_WIDTH * depth)}{heading}",
                        force=True,
                        wrap=False,
                    )
            if step.marker == "F31":
                variants = ("primary",)
            else:
                variants = _VARIANTS.get(step.marker, ("",))
            for variant in variants:
                self._chart_row(
                    step,
                    variant,
                    rows[(step.marker, variant)],
                    status_width,
                    control_bases,
                    iterative=(
                        True
                        if (
                            (step.marker == "F40" and variant == "per-language")
                            or (step.marker == "F42" and variant == "per-question")
                        )
                        else None
                    ),
                )
            if step.marker == "F32":
                self._chart_row(
                    _BY_ID["F31"],
                    "translated",
                    rows[("F31", "translated")],
                    status_width,
                    control_bases,
                    depth=2,
                    iterative=True,
                )
        self.rendered = True

    def _chart_row(
        self,
        step: _Step,
        variant: str,
        row: tuple[str, str, str],
        status_width: int,
        control_bases: dict[str, str],
        *,
        depth: int | None = None,
        iterative: bool | None = None,
    ) -> None:
        status, message, _ = row
        control = _control(step, variant)
        compact_control = _compact_control(control, control_bases)
        if compact_control == control and control != "–":
            control_bases.setdefault(
                control, f"{step.marker}/{variant}" if variant else step.marker
            )
        self._write(
            step,
            message,
            variant=variant,
            status=status,
            control=compact_control,
            status_width=status_width,
            depth=depth,
            iterative=iterative,
        )

    @staticmethod
    def _disabled_reason(
        step: _Step,
        variant: str,
        profile: OrchestrationFlowProfile,
        session: Session,
    ) -> str:
        marker = step.marker
        cfg = getattr(session, "cfg", None)
        indexed_alternatives = True
        if marker == "F28" or (
            variant == "alternate" and marker in {"F20", "F21", "F23", "F24", "F25"}
        ):
            indexed_alternatives = getattr(
                session, "indexed_queries_alternatives", None
            )
            if indexed_alternatives is None:
                indexed_alternatives = (
                    cfg.get("_INDEXED_QUERY.use_alternates", True, silent=True)
                    if cfg is not None
                    else True
                )
        if marker == "F08" and profile.enable_keyword_action_splitter:
            return "alternates disabled for split requests"
        if (
            marker == "F08"
            and cfg is not None
            and not cfg.get_bool("_MULTI_QUERY.enabled", silent=True)
        ):
            return "alternate query generation disabled"
        if step.switch and not getattr(profile, step.switch):
            return "disabled by flow or session"
        if (
            marker == "F42"
            and variant == "per-question"
            and not profile.enable_keyword_action_splitter
        ):
            return "request splitting disabled"
        if marker in {"F20", "F21"} and not profile.enable_indexed_query_shaping:
            return "indexed query shaping disabled"
        weights = {
            "F22": "vector_weight",
            "F23": "bm25_weight",
            "F24": "graph_weight",
            "F25": "regex_weight",
        }
        if marker in weights and getattr(session, weights[marker], None) == 0:
            return "retriever weight is zero"
        if marker in {"F52", "F54", "F56"} and not getattr(session, "mark_text", False):
            return "answer marking disabled"
        if marker in {"F20", "F21", "F22", "F23", "F24", "F25"}:
            if variant == "secondary" and not profile.enable_guardrail_leg:
                return "secondary query disabled"
            if (
                variant == "original"
                and not profile.enable_original_language_vector_leg
            ):
                return "original query disabled"
            if (
                variant == "alternate"
                and marker == "F22"
                and not profile.enable_vector_alternate_queries
            ):
                return "vector alternates disabled"
            if variant == "alternate" and profile.enable_keyword_action_splitter:
                return "alternates disabled for split requests"
            if (
                variant == "alternate"
                and marker != "F22"
                and (
                    not profile.enable_indexed_query_shaping
                    or indexed_alternatives is False
                )
            ):
                return "indexed alternates disabled"
            if variant == "keyword" and not profile.enable_keyword_action_splitter:
                return "request splitting disabled"
        if (marker == "F32" or (marker == "F31" and variant == "translated")) and (
            not profile.enable_indexed_query_shaping
            or not profile.enable_indexed_query_translation
        ):
            return "HyDE translation disabled"
        indexed_enabled = any(
            enabled and getattr(session, weight, None) != 0
            for enabled, weight in (
                (profile.enable_bm25_retriever, "bm25_weight"),
                (profile.enable_graph_retriever, "graph_weight"),
                (profile.enable_regex_retriever, "regex_weight"),
            )
        )
        vector_enabled = (
            profile.enable_vector_retriever
            and getattr(session, "vector_weight", None) != 0
        )
        if marker in {"F20", "F21", "F28"} and not indexed_enabled:
            return "indexed retrievers disabled"
        if marker == "F28" and (
            not profile.enable_indexed_query_shaping
            or profile.enable_keyword_action_splitter
            or indexed_alternatives is False
        ):
            return "indexed alternates disabled"
        if marker in {"F26", "F27"}:
            if variant == "Vector" and not vector_enabled:
                return "vector retriever disabled"
            if variant == "indexed" and not indexed_enabled:
                return "indexed retrievers disabled"
            switches = {
                "BM25": (
                    profile.enable_bm25_retriever,
                    getattr(session, "bm25_weight", None),
                ),
                "Graph": (
                    profile.enable_graph_retriever,
                    getattr(session, "graph_weight", None),
                ),
                "Regex": (
                    profile.enable_regex_retriever,
                    getattr(session, "regex_weight", None),
                ),
            }
            if variant in switches and (
                not switches[variant][0] or switches[variant][1] == 0
            ):
                return f"{variant} retriever disabled"
        if marker == "F40" and variant == "per-language" and not profile.enable_rerank:
            return "language-scoped fusion requires reranking"
        if (
            marker in {"F30", "F31", "F32", "F33"}
            and getattr(session, "hyde_weight", None) == 0
        ):
            return "HyDE weight is zero"
        if (
            marker == "F41"
            and cfg is not None
            and not cfg.get_bool("_CHUNK_DEDUP.enabled", silent=True)
        ):
            return "chunk deduplication disabled"
        if marker in {"F43", "F44"} and not profile.enable_rerank:
            return "reranking disabled"
        if marker == "F43":
            fallback = getattr(session, "rerank_low_score_fallback", None)
            if fallback is None:
                fallback = (
                    cfg.get_bool(
                        "_RERANK_LOW_SCORE_FALLBACK.enabled", True, silent=True
                    )
                    if cfg is not None
                    else True
                )
            if not fallback:
                return "low-score fallback disabled by config or session"
        quality_mode = (
            getattr(session, "confidence_evaluation", None)
            or profile.confidence_evaluation
        )
        if marker == "F53" and quality_mode not in {"heuristic", "both"}:
            return "heuristic diagnostics disabled"
        if marker == "F55" and quality_mode not in {"llm", "both"}:
            return "answer-text review disabled"
        mode = (getattr(session, "retrieve_mode", None) or "VECTOR").upper()
        if marker == "F42" and variant == "per-question" and mode == "WEB":
            return "local retrieval disabled in web-only mode"
        if (
            marker
            in {
                "F20",
                "F21",
                "F22",
                "F23",
                "F24",
                "F25",
                "F26",
                "F27",
                "F28",
                "F29",
                "F30",
                "F31",
                "F32",
                "F33",
            }
            and mode == "WEB"
        ):
            return "local retrieval disabled in web-only mode"
        if marker in {"F34", "F35", "F36", "F48"}:
            if mode != "WEB" and not getattr(session, "web_search", False):
                return "web search disabled"
            if os.environ.get("WEB_SEARCH_MODE", "0").strip().lower() != "1":
                return "web search not permitted"
        if marker in {"F35", "F36"} and cfg is not None:
            key = (
                "_WEB_SEARCH.bm25_pre_filter"
                if marker == "F35"
                else "_WEB_SEARCH.cosine_pre_filter"
            )
            value = cfg.get(key, 0.0, silent=True)
            if isinstance(value, (int, float)) and value <= 0:
                return "web prefilter disabled"
        return ""

    def finish(self) -> None:
        if not self.rendered or self.finished:
            return
        self.finished = True
        if not self.charted:
            self._emit("Flow: finished", force=True)
