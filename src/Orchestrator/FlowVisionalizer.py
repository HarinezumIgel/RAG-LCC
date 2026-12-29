"""Turn-scoped, searchable view of the configured retrieval flow."""

from __future__ import annotations

import os
import shutil
import sys
import textwrap
from contextlib import contextmanager
from dataclasses import dataclass
from itertools import zip_longest
from typing import TYPE_CHECKING, Callable, Generator, Iterable, Sequence

from Chat.Query.QueryCommandMetadata import COMMAND_SPECS, FRIENDLY_TOKEN_MAP
from Chat.Query.QueryRewriteMode import resolve_rewrite_mode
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
_CONFIG_SWITCHES = {
    "indexed_queries_alternatives": "_INDEXED_QUERY.use_alternates",
    "rerank_low_score_fallback": "_RERANK_LOW_SCORE_FALLBACK.enabled",
}
# Configuration values that apply while the session setting is unset.
_CONFIG_DEFAULTS: dict[str, tuple[str, object]] = {
    "referent_confidence_threshold": (
        "_REFERENT_RESOLUTION.confidence_threshold",
        "unset",
    ),
    "referent_ambiguity_margin": ("_REFERENT_RESOLUTION.ambiguity_margin", "unset"),
    "web_fetch_k": ("_WEB_SEARCH.max_results", 5),
    "web_weight": ("_WEB_SEARCH.default_web_weight", 0.5),
    "web_rerank_threshold": ("_WEB_SEARCH.rerank_threshold", 0.0),
}
_QUERY_SOURCES = {
    "main_retrieval_query_source",
    "secondary_guardrail_query_source",
    "reranking_query_source",
}
# Unset values that are determined while the query runs.
_AUTOMATIC = {"max_output_tokens", "context_size", "preferred_response_language"}
_Controls = tuple[tuple[str, tuple[str, ...]], ...]


def _session(*names: str) -> _Controls:
    return (("session", names),)


def _config(name: str) -> _Controls:
    return (("config", (name,)),)


def _env(name: str) -> _Controls:
    return (("env", (name,)),)


_CONTROLS: dict[str, _Controls] = {
    "F03": _session(
        "query_rewrite",
        "pronoun_subst",
        "use_chat_context",
        "rewrite_context",
        "referent_confidence_threshold",
        "referent_ambiguity_margin",
    ),
    "F04": _session("keyword_action_splitter", "pronoun_subst", "use_chat_context"),
    "F05": _session("retrieval_language"),
    "F06": _session(
        "query_rewrite", "pronoun_subst", "use_chat_context", "rewrite_context"
    ),
    "F07": _session("query_rewrite", "use_chat_context"),
    "F15": _session("retrieval_language"),
    "F08": _config("_MULTI_QUERY.enabled") + _session("keyword_action_splitter"),
    "F20": _session("indexed_wordnet", "per_language_indexed_query"),
    "F21": _session("indexed_translate", "per_language_indexed_query"),
    "F22": _session(
        "vector", "vector_weight", "fetch_k", "main_retrieval_query_source"
    ),
    "F23": _session("bm25", "bm25_weight", "fetch_k", "main_retrieval_query_source"),
    "F24": _session("graph", "graph_weight", "fetch_k", "main_retrieval_query_source"),
    "F25": _session("regex", "regex_weight", "fetch_k", "main_retrieval_query_source"),
    "F26": _session("secondary_query"),
    "F27": _session("orig_lang_vector"),
    "F28": _session(
        "per_language_indexed_query",
        "keyword_action_splitter",
        "indexed_queries_alternatives",
    ),
    "F29": _session("keyword_action_splitter"),
    "F30": _session("hyde", "hyde_weight"),
    "F31": _session("hyde", "hyde_weight", "fetch_k"),
    "F32": _session(
        "hyde", "hyde_weight", "indexed_translate", "per_language_indexed_query"
    ),
    "F33": _session("hyde", "hyde_weight"),
    "F34": _session("web_search")
    + _env("WEB_SEARCH_MODE")
    + _session("web_fetch_k", "fetch_page_content"),
    "F35": _config("_WEB_SEARCH.bm25_pre_filter"),
    "F36": _config("_WEB_SEARCH.cosine_pre_filter"),
    "F47": _session("fetch_k"),
    "F48": _session("web_search") + _env("WEB_SEARCH_MODE"),
    "F41": _config("_CHUNK_DEDUP.enabled"),
    "F42": _session("rerank", "reranking_query_source", "web_weight"),
    "F43": _session("low_score_fallback", "rerank", "rerank_low_score_fallback"),
    "F44": _session("low_recall_rescue", "rerank", "fetch_k", "context_chunks"),
    "F45": _session(
        "strategy", "context_chunks", "threshold", "file_cap", "web_rerank_threshold"
    ),
    "F50": _session(
        "temperature",
        "top_p",
        "top_k",
        "max_output_tokens",
        "context_size",
        "preferred_response_language",
    ),
    "F52": _session("grounding", "mark_text"),
    "F53": _session("confidence_evaluation"),
    "F54": _session("grounding", "mark_text"),
    "F55": _session("confidence_evaluation"),
    "F56": _session("grounding", "mark_text"),
}


def _variant_controls(step: _Step, variant: str) -> _Controls:
    """Return the full controls for one chart row, including variant additions."""
    controls = _CONTROLS.get(step.marker, ())
    added: tuple[str, ...] = ()
    if step.marker in {"F20", "F21", "F22", "F23", "F24", "F25"}:
        if variant == "secondary":
            added = ("secondary_query",)
            if step.marker not in {"F20", "F21"}:
                added += ("secondary_guardrail_query_source",)
        elif variant == "original":
            added = ("orig_lang_vector",)
        elif variant == "keyword":
            added = ("keyword_action_splitter",)
        elif variant == "alternate":
            if step.marker == "F22":
                added = ("vector_alternates", "keyword_action_splitter")
            elif step.marker in {"F20", "F21"}:
                added = ("keyword_action_splitter", "indexed_queries_alternatives")
            else:
                return controls + _session(
                    "per_language_indexed_query",
                    "keyword_action_splitter",
                    "indexed_queries_alternatives",
                )
    elif step.marker == "F31" and variant == "translated":
        return controls + _session("indexed_translate", "per_language_indexed_query")
    elif step.marker == "F26" and variant in {"Vector", "BM25", "Graph", "Regex"}:
        added = (variant.lower(), f"{variant.lower()}_weight")
    elif step.marker == "F27":
        added = (
            ("vector", "vector_weight")
            if variant == "Vector"
            else ("bm25", "graph", "regex")
        )
    elif step.marker == "F40" and variant == "per-language":
        return _session("rerank")
    elif step.marker == "F42" and variant == "per-question":
        added = ("keyword_action_splitter",)
    if not added:
        return controls
    source, names = controls[-1]
    return (*controls[:-1], (source, names + added))


def _config_switch(session: Session, name: str) -> bool:
    """Resolve a session switch that inherits its default from the configuration."""
    value = getattr(session, name, None)
    if value is not None:
        return bool(value)
    cfg = getattr(session, "cfg", None)
    return (
        cfg.get_bool(_CONFIG_SWITCHES[name], True, silent=True)
        if cfg is not None
        else True
    )


def _setting_value(
    name: str, profile: OrchestrationFlowProfile, session: Session
) -> object:
    """Return the effective value of a session setting for this flow."""
    if name == "query_rewrite":
        if not profile.enable_query_rewrite:
            return "off"
        return resolve_rewrite_mode(getattr(session, "cfg", None), session)
    if name == "rerank":
        return profile.enable_rerank
    if name == "retrieval_language":
        return profile.retrieval_language_mode.lower()
    if name == "confidence_evaluation":
        return getattr(session, name, None) or profile.confidence_evaluation
    if name == "web_search":
        if getattr(session, "retrieve_mode", None) == "WEB":
            return "web_only"
        return (
            "local_and_web" if getattr(session, "web_search", False) else "local_only"
        )
    if name in _CONFIG_SWITCHES:
        return _config_switch(session, name)
    if name in _QUERY_SOURCES:
        return getattr(profile, name)
    if name == "fetch_page_content":
        return "fetch pages" if getattr(session, name, False) else "snippets only"
    if name in FRIENDLY_TOKEN_MAP:
        return getattr(profile, FRIENDLY_TOKEN_MAP[name])
    value = getattr(session, str(COMMAND_SPECS.get(name, {}).get("attr") or name), None)
    if value is None and name in _CONFIG_DEFAULTS:
        path, default = _CONFIG_DEFAULTS[name]
        cfg = getattr(session, "cfg", None)
        return cfg.get(path, default, silent=True) if cfg is not None else default
    return "auto" if value is None and name in _AUTOMATIC else value


def _value_text(value: object) -> str:
    return (
        str(value).lower() if value is None or isinstance(value, bool) else str(value)
    )


def _settings(
    step: _Step,
    variant: str,
    profile: OrchestrationFlowProfile,
    session: Session,
) -> tuple[str, ...]:
    """Return one ``name=value`` entry per control; only fixed sources are labelled."""
    cfg = getattr(session, "cfg", None)
    entries: list[str] = []
    for source, names in _variant_controls(step, variant):
        for name in names:
            if source == "session":
                value = _setting_value(name, profile, session)
            elif source == "env":
                value = os.environ.get(name, "0")
            else:
                value = (
                    cfg.get(name, "unset", silent=True) if cfg is not None else "unset"
                )
            label = "" if source == "session" else f"{source}: "
            entries.append(f"{label}{name}={_value_text(value)}")
    return tuple(entries)


def _session_names(controls: _Controls) -> tuple[str, ...]:
    return tuple(
        name for source, names in controls if source == "session" for name in names
    )


def _build_setting_steps() -> dict[str, tuple[str, ...]]:
    """Map each session setting to the steps it directly controls.

    Variant-only dependencies are used when a step or a setting would
    otherwise have no link; the chart's Control column lists all of them.
    """
    found: dict[str, list[str]] = {}
    variant_only: dict[str, list[str]] = {}
    for step in _STEPS:
        base = _session_names(_CONTROLS.get(step.marker, ()))
        extra = [
            name
            for variant in _VARIANTS.get(step.marker, ())
            for name in _session_names(_variant_controls(step, variant))
        ]
        direct = base or (() if step.marker in _CONTROLS else tuple(extra))
        for target, names in ((found, direct), (variant_only, extra)):
            for name in names:
                markers = target.setdefault(name, [])
                if step.marker not in markers:
                    markers.append(step.marker)
    return {
        name: tuple(sorted(markers))
        for name, markers in {**variant_only, **found}.items()
    }


_SETTING_STEPS = _build_setting_steps()
# Steps that a setting can switch off although their rows do not list it.
_INDIRECT_STEPS: dict[str, tuple[str, ...]] = {
    **dict.fromkeys(
        ("bm25", "bm25_weight", "graph", "graph_weight", "regex", "regex_weight"),
        ("F20", "F21", "F27", "F28"),
    ),
    "web_search": (*(f"F{number}" for number in range(20, 34)), "F35", "F36", "F42"),
}


def _build_affected_steps() -> dict[str, tuple[str, ...]]:
    """Map each session setting to the steps it can change without controlling them."""
    found = {name: set(_INDIRECT_STEPS.get(name, ())) for name in _SETTING_STEPS}
    for step in _STEPS:
        for variant in _VARIANTS.get(step.marker, ("",)):
            for name in _session_names(_variant_controls(step, variant)):
                found[name].add(step.marker)
    return {
        name: tuple(sorted(markers.difference(_SETTING_STEPS[name])))
        for name, markers in found.items()
    }


_AFFECTED_STEPS = _build_affected_steps()


def compact_markers(markers: Iterable[str]) -> str:
    """Join markers, collapsing three or more consecutive numbers to a range."""
    runs: list[list[int]] = []
    for number in sorted({int(marker[1:]) for marker in markers}):
        if runs and number == runs[-1][-1] + 1:
            runs[-1].append(number)
        else:
            runs.append([number])
    return ",".join(
        (
            f"F{run[0]:02d}-F{run[-1]:02d}"
            if len(run) > 2
            else ",".join(f"F{number:02d}" for number in run)
        )
        for run in runs
    )


def _join_settings(entries: Iterable[str]) -> str:
    """Join entries, keeping a reference next to what follows it."""
    text = ""
    for entry in entries:
        separator = " " if text.endswith("+") else "  "
        text = f"{text}{separator}{entry}" if text else entry
    return text


def _compact_settings(
    settings: tuple[str, ...],
    bases: dict[tuple[str, ...], str],
) -> tuple[str, ...]:
    """Replace settings already shown in another row with a reference to it."""
    candidates = [settings]
    for base, reference in bases.items():
        if settings[: len(base)] == base:
            added = settings[len(base) :]
            candidates.append((f"= {reference}{' +' if added else ''}", *added))
    return min(candidates, key=lambda entries: len(_join_settings(entries)))


def _align_settings(rows: Sequence[tuple[str, ...]], width: int) -> list[list[str]]:
    """Return the lines of each row, with all rows sharing the same columns.

    An entry that does not fit moves to the next line; it is never split. Settings
    added to a reference (``= F22/main +``) continue below each other if they fit.
    """
    tables = [[list(entries)] for entries in rows]
    while True:
        lines = [line for table in tables for line in table]
        # The last entry of a line may extend past its column.
        widths = [0] * max(map(len, lines))
        for line in lines:
            for column, entry in enumerate(line[:-1]):
                widths[column] = max(widths[column], len(entry) - entry.endswith(" +"))
        starts = [sum(widths[:column]) + 2 * column for column in range(len(widths))]
        too_long = [
            (len(text), table, index)
            for table in tables
            for index, line in enumerate(table)
            if len(text := _place(line, starts)) > width and len(line) > 1
        ]
        if not too_long:
            return [[_place(line, starts) for line in table] for table in tables]
        _, table, index = max(too_long, key=lambda item: item[0])
        line = table[index]
        if len(line) == 2 and not line[0]:
            del line[0]
            continue
        if index + 1 == len(table):
            table.append([""] if table[0][0].endswith(" +") else [])
        following = table[index + 1]
        following.insert(1 if following and not following[0] else 0, line.pop())


def _place(entries: Iterable[str], starts: Iterable[int]) -> str:
    text = ""
    for entry, start in zip(entries, starts):
        text = text.ljust(start) + entry
    return text


@dataclass(frozen=True)
class FlowRow:
    """One chart row, comparable across settings changes."""

    step: _Step
    variant: str
    status: str
    message: str
    settings: tuple[str, ...]
    depth: int
    iterative: bool

    @property
    def reference(self) -> str:
        """Return the name other rows use to refer to this row's settings."""
        return (
            f"{self.step.marker}/{self.variant}" if self.variant else self.step.marker
        )


@dataclass(frozen=True)
class FlowLine:
    """One laid-out chart line; ``colored`` is the part styled as the row's status."""

    text: str
    row: FlowRow | None = None
    colored: str = ""


_HEADINGS: dict[str, tuple[tuple[int, str], ...]] = {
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
_CHART_STEP_WIDTH = max(
    _INDENT_WIDTH
    * (2 if step.marker == "F31" and variant == "translated" else step.depth)
    + len(f"[{step.marker}] * {variant} {step.label}")
    for step in _STEPS
    for variant in _VARIANTS.get(step.marker, ("",))
)
# Narrowest columns that still hold the longest status word and setting.
_MIN_STATUS_WIDTH = 24
_MIN_SETTINGS_WIDTH = 50
# Chat clients scroll code blocks horizontally instead of using a window width.
_TEXT_CLIENT_WIDTH = 200


class FlowVisionalizer:
    """Render a planned flow and record its actual operation boundaries."""

    def __init__(
        self,
        pretty: PrettyWriter,
        *,
        include_answer: bool,
        line_sink: Callable[[str], None] | None = None,
        width: int | None = None,
    ) -> None:
        self.pretty = pretty
        self.width = width
        self.line_sink = line_sink
        self.include_answer = include_answer
        self.rendered = False
        self.charted = False
        self.finished = False
        self.reason: str | None = None
        self.fields: dict[str, str] = {}
        self.use_color = bool(sys.stdout.isatty() and "NO_COLOR" not in os.environ)

    def _emit(
        self,
        message: str,
        formatter: Callable[[str], str] | None = None,
        *,
        labelled: bool = False,
    ) -> None:
        """Write one line; chart lines omit the log label to use the full width."""
        if self.line_sink is not None:
            self.line_sink(message)
        elif labelled:
            self.pretty.write(
                "I",
                "Flow",
                message,
                force=True,
                display_formatter=formatter,
                wrap=False,
            )
        else:
            self.pretty.write_plain("I", "Flow", message, display_formatter=formatter)

    def _line_width(self) -> int:
        """Return the space for one chart line, following the window when it is narrower."""
        if self.width is not None:
            return self.width
        if self.line_sink is not None:
            return _TEXT_CLIENT_WIDTH
        limit = self.pretty.terminal_line_size
        # The last column stays free: some consoles wrap a completely filled line.
        return min(limit, shutil.get_terminal_size((limit + 1, 24)).columns - 1)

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
    def setting_steps(setting: str) -> tuple[str, ...]:
        """Return the step markers a session setting directly controls."""
        return _SETTING_STEPS.get(setting, ())

    @staticmethod
    def affected_steps(setting: str) -> tuple[str, ...]:
        """Return further steps the setting can change, such as single variants."""
        return _AFFECTED_STEPS.get(setting, ())

    @staticmethod
    def setting_text(
        name: str, profile: OrchestrationFlowProfile, session: Session
    ) -> str:
        """Return a setting's effective value as the chart shows it."""
        return _value_text(_setting_value(name, profile, session))

    @staticmethod
    def shows_setting(name: str) -> bool:
        """Return whether the chart shows this session or configuration value."""
        return name in _SETTING_STEPS or any(
            source == "config" and path.endswith(f".{name}")
            for controls in _CONTROLS.values()
            for source, paths in controls
            for path in paths
        )

    @staticmethod
    def step_fixed_controls(marker: str) -> str:
        """Describe config/environment controls, which the session cannot change."""
        return "; ".join(
            f"{source}: {', '.join(names)}"
            for source, names in _CONTROLS.get(marker, ())
            if source != "session"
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

    @staticmethod
    def _step_text(
        step: _Step,
        variant: str,
        depth: int | None = None,
        iterative: bool | None = None,
    ) -> str:
        indentation = _INDENT_WIDTH * (step.depth if depth is None else depth)
        is_iterative = step.iterative if iterative is None else iterative
        return (
            f"{' ' * indentation}[{step.marker}]{' *' if is_iterative else ''}"
            f"{' ' + variant if variant else ''} {step.label}"
        )

    def _style_marker(self, step: _Step, text: str) -> str:
        if not self.use_color:
            return text
        marker = f"[{step.marker}]"
        return text.replace(
            marker, f"{RESET}{FLOW_MARKER_BACKGROUNDS[step.group]}{marker}{RESET}", 1
        )

    def style(self, line: FlowLine, text: str | None = None) -> str:
        """Color the step marker and status of a line, or of ``text`` printed for it."""
        text = line.text if text is None else text
        if line.row is None or not self.use_color:
            return text
        text = self._style_marker(line.row.step, text)
        if line.colored:
            color = FLOW_STATUS_COLORS[line.row.status]
            text = text.replace(line.colored, f"{color}{line.colored}{RESET}", 1)
        return text

    def _emit_line(self, line: FlowLine) -> None:
        self._emit(line.text, lambda text: self.style(line, text))

    def _write(
        self,
        step: _Step,
        message: str,
        *,
        variant: str = "",
        depth: int | None = None,
        iterative: bool | None = None,
    ) -> None:
        self._emit(
            f"{self._step_text(step, variant, depth, iterative)}: {message}",
            lambda text: self._style_marker(step, text),
            labelled=True,
        )

    def rows(
        self, profile: OrchestrationFlowProfile, session: Session
    ) -> list[FlowRow]:
        """Return the chart rows in display order for the given effective flow."""
        order: list[tuple[_Step, str]] = []
        for step in _STEPS:
            if step.answer and not self.include_answer:
                continue
            variants = _VARIANTS.get(step.marker, ("",))
            order.extend(
                (step, variant) for variant in variants if variant != "translated"
            )
            if step.marker == "F32":
                # The translated HyDE search uses the passages that F32 produces.
                order.append((_BY_ID["F31"], "translated"))

        rows: list[FlowRow] = []
        bases: dict[tuple[str, ...], str] = {}
        for step, variant in order:
            per_question = step.marker == "F42" and variant == "per-question"
            reason = self._disabled_reason(step, variant, profile, session)
            scheduled = (step.marker in _SCHEDULED and not per_question) or (
                step.marker == "F22" and variant == "main"
            )
            status = (
                "– off" if reason else "✓ scheduled" if scheduled else "? conditional"
            )
            detail = reason or (
                "if split and local candidates" if per_question else step.condition
            )
            settings = _settings(step, variant, profile, session)
            shown = _compact_settings(settings, bases)
            row = FlowRow(
                step,
                variant,
                status,
                f"{status}: {detail}" if detail else status,
                shown,
                depth=2 if variant == "translated" else step.depth,
                iterative=(
                    step.iterative
                    or per_question
                    or variant in {"translated", "per-language"}
                ),
            )
            if settings and shown == settings:
                bases.setdefault(settings, row.reference)
            rows.append(row)
        return rows

    def header(self, rows: list[FlowRow]) -> str:
        """Return the column titles, or an empty string if the window is too narrow."""
        columns = self._columns(rows)
        if columns is None:
            return ""
        return f"{'Step':<{_CHART_STEP_WIDTH}} | {'Status':<{columns[0]}} | Settings"

    def lines(self, rows: list[FlowRow]) -> list[FlowLine]:
        """Lay out all rows with their section headings."""
        columns = self._columns(rows)
        headings = dict(_HEADINGS)
        lines: list[FlowLine] = []
        for row in rows:
            lines.extend(
                FlowLine(f"{' ' * (_INDENT_WIDTH * depth)}{heading}")
                for depth, heading in headings.pop(row.step.marker, ())
            )
            lines.extend(self._row_lines(row, columns, rows))
        return lines

    def chart(self, profile: OrchestrationFlowProfile, session: Session) -> None:
        self.charted = True
        rows = self.rows(profile, session)

        def style_legend(text: str) -> str:
            if self.use_color:
                for token, color in FLOW_STATUS_COLORS.items():
                    text = text.replace(token, f"{color}{token}{RESET}", 1)
            return text

        self._emit(
            f"Flow {profile.name}: ✓ scheduled if reached; ? conditional; – off",
            style_legend,
        )
        self._emit(
            "Settings: = row reuses its settings; + adds settings; config and env values are fixed."
        )
        header = self.header(rows)
        if header:
            self._emit(header)
        for line in self.lines(rows):
            self._emit_line(line)
        self.rendered = True

    def show_changes(self, before: list[FlowRow], after: list[FlowRow]) -> None:
        """Print the rows whose status or values differ, laid out as in the chart."""
        changed = [
            row for previous, row in zip(before, after, strict=True) if row != previous
        ]
        if not changed:
            return
        self._emit("Updated flow steps:")
        columns = self._columns(after)
        for row in changed:
            for line in self._row_lines(row, columns, after):
                self._emit_line(line)

    def _columns(self, rows: list[FlowRow]) -> tuple[int, int] | None:
        """Return status and settings widths, or None if columns do not fit."""
        available = self._line_width() - _CHART_STEP_WIDTH - 2 * len(" | ")
        status_width = min(
            max(len(row.message) for row in rows), available - _MIN_SETTINGS_WIDTH
        )
        if status_width < _MIN_STATUS_WIDTH:
            return None
        return status_width, available - status_width

    @staticmethod
    def _settings_lines(row: FlowRow, rows: list[FlowRow], width: int) -> list[str]:
        """Lay out a row's settings in the columns shared by all rows of its step."""
        group = [other for other in rows if other.step is row.step]
        return _align_settings([other.settings or ("–",) for other in group], width)[
            group.index(row)
        ]

    def _row_lines(
        self,
        row: FlowRow,
        columns: tuple[int, int] | None,
        rows: list[FlowRow],
    ) -> list[FlowLine]:
        step_text = self._step_text(row.step, row.variant, row.depth, row.iterative)
        # An off reason is colored completely, other states only by their name.
        off = row.status == "– off"
        lines: list[FlowLine] = []
        if columns is None:
            width = self._line_width()
            indent = " " * (_INDENT_WIDTH * row.depth + 6)
            colored = row.message if off else row.status
            line = f"{step_text} | {row.message}"
            if len(line) <= width:
                lines.append(FlowLine(line, row, colored))
            else:
                lines.append(FlowLine(step_text, row))
                lines.append(FlowLine(f"{indent}{row.message}", row, colored))
            if row.settings:
                lines.extend(
                    FlowLine(f"{indent}{entry}", row)
                    for entry in self._settings_lines(row, rows, width - len(indent))
                )
            return lines

        status_width, settings_width = columns
        messages = textwrap.wrap(row.message, status_width, subsequent_indent="  ")
        settings = self._settings_lines(row, rows, settings_width)
        for index, (message, entry) in enumerate(
            zip_longest(messages, settings, fillvalue="")
        ):
            first = index == 0
            line = f"{step_text if first else '':<{_CHART_STEP_WIDTH}} | {message:<{status_width}} | {entry}"
            colored = message.strip() if off else row.status if first else ""
            lines.append(FlowLine(line.rstrip(), row, colored))
        return lines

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
            indexed_alternatives = _config_switch(
                session, "indexed_queries_alternatives"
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
            marker in {"F06", "F07"}
            and getattr(session, "use_chat_context", None) is False
        ):
            return "chat history disabled"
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
        if marker == "F43" and not _config_switch(session, "rerank_low_score_fallback"):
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
            self._emit("Flow: finished", labelled=True)
