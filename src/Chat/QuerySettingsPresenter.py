"""Presentation helpers for current query and session settings."""

import textwrap
from typing import Any

from AI.TokenBudget import TokenBudget
from Chat.Query.QueryRewriteMode import resolve_rewrite_mode
from Config.Config import Config
from Globals.Session import Session
from Gui.Colors import BOLD, CYAN, GREEN, ORANGE, RESET, YELLOW
from Gui.SettingsEditor import Cell, SettingsRow, fill_lines
from Helpers.FilterConditions import describe
from Helpers.QualityDimensionEvaluator import QualityDimensionEvaluator
from Orchestrator.FlowVisionalizer import FlowVisionalizer, compact_markers

SETTINGS_LINE_WIDTH = 100
_DISPLAY_NAMES = {
    "strategy": "retrieval strategy",
    "extra_ollama_options": "extraOllamaOptions",
    "ollama_top_level_params": "ollamaTopLevelParams",
}
# Only API requests can set these; no command changes them.
_API_ONLY = {"extra_ollama_options", "ollama_top_level_params"}


def _listed_in_chat(key: str) -> bool:
    """Return whether ``chat`` shows a setting; web search is shown there and in the flow."""
    return key == "web_search" or not (
        key in _API_ONLY
        or key == "orchestrator_flow"
        or FlowVisionalizer.shows_setting(key)
    )


class QuerySettingsPresenter:
    cfg: Config
    tokenBudget: TokenBudget
    session: Session
    prompt_map: dict[str, dict[str, str]]
    COMMAND_SPECS: dict[str, dict[str, Any]]
    _SETTINGS_LAYOUT: dict[str, dict[str, tuple[str, ...]]]
    _FRIENDLY_TOKEN_MAP: dict[str, str]

    def _setting_groups(
        self,
        content: dict[str, Any],
        *,
        once: bool = False,
        flow_settings: bool = True,
    ) -> list[tuple[str, list[tuple[str, list[str]]]]]:
        """Return the visible settings by section and group, optionally each only once."""
        layout = {
            section: dict(groups) for section, groups in self._SETTINGS_LAYOUT.items()
        }
        assigned = {
            key
            for groups in layout.values()
            for keys in groups.values()
            for key in keys
        }
        extra = tuple(
            key for key in self.prompt_map if key in content and key not in assigned
        )
        if extra:
            layout["Chat settings"]["Other commands"] = extra
        seen: set[str] = set()
        sections: list[tuple[str, list[tuple[str, list[str]]]]] = []
        for section, groups in layout.items():
            shown: list[tuple[str, list[str]]] = []
            for group, keys in groups.items():
                visible = [
                    key
                    for key in keys
                    if key in content
                    and (not once or key not in seen)
                    and (flow_settings or _listed_in_chat(key))
                ]
                if not visible and (keys or once):
                    continue
                seen.update(visible)
                shown.append((group, visible))
            if shown or not once:
                sections.append((section, shown))
        return sections

    def _format_settings(
        self,
        content: dict[str, Any],
        *,
        flow_settings: bool = True,
        line_width: int = SETTINGS_LINE_WIDTH,
    ) -> str:
        """Lay out settings by section, breaking lines only between settings.

        Without ``flow_settings``, those shown in the flow overview are left out,
        and so are repeated settings, empty groups and API-only parameters.
        """
        lines: list[str] = []
        width = max(
            len(group) for groups in self._SETTINGS_LAYOUT.values() for group in groups
        )
        for section, groups in self._setting_groups(
            content,
            once=not flow_settings,
            flow_settings=flow_settings,
        ):
            lines.append(f"\n  ▶ {GREEN}{section:<{width}}{RESET}")
            for group, keys in groups:
                color = (
                    YELLOW
                    if group in ("Retrieval strategy", "Orchestration strategy")
                    else CYAN
                )
                header = f"    ▶ {color}{group:<{width}}{RESET}: "
                entries: list[str] = []
                for key in keys:
                    steps = FlowVisionalizer.setting_steps(key) if flow_settings else ()
                    marker = f" [{compact_markers(steps)}]" if steps else ""
                    entries.append(
                        f"{_DISPLAY_NAMES.get(key, key)}={content[key]!r}{marker}"
                    )
                prefix = header
                indent = " " * (width + 8)  # as wide as the visible header
                for line in fill_lines(entries, line_width - len(indent)):
                    lines.append((prefix + line).rstrip())
                    prefix = indent
        if not flow_settings:
            lines.append("")
            for label, hint in (
                ("Change settings", "enter chat, or the name of a setting"),
                (
                    "Flow settings",
                    "enter flow for retrieval, reranking and answer settings",
                ),
            ):
                lines.append(f"  {BOLD}{ORANGE}▶ {label:<{width + 2}}: {hint}{RESET}")
        return "\n".join(lines)

    def _format_help(self, texts: dict[str, str], line_width: int) -> str:
        """Lay out the explanations of all settings by the editor that shows them."""
        lines: list[str] = []
        for title, in_chat in (("Settings in chat", True), ("Settings in flow", False)):
            lines.append(f"\n  ▶ {GREEN}{title}{RESET}")
            for _, groups in self._setting_groups(texts, once=True):
                for group, keys in groups:
                    listed = [key for key in keys if _listed_in_chat(key) is in_chat]
                    if listed:
                        lines.append(f"    ▶ {CYAN}{group}{RESET}")
                    for key in listed:
                        steps = () if in_chat else FlowVisionalizer.setting_steps(key)
                        marker = f" [{compact_markers(steps)}]" if steps else ""
                        lines.append(
                            textwrap.fill(
                                f"{key}{marker}: {texts[key]}",
                                line_width,
                                initial_indent=" " * 6,
                                subsequent_indent=" " * 8,
                            )
                        )
        return "\n".join(lines)

    def settings_rows(self) -> list[SettingsRow]:
        """Return the settings of the short list as rows for the ``chat`` editor."""
        values = self.session_values()
        rows: list[SettingsRow] = []
        for section, groups in self._setting_groups(
            values, once=True, flow_settings=False
        ):
            for group, keys in groups:
                cells: list[Cell] = []
                for key in keys:
                    value = values[key]
                    text = (
                        str(value).lower()
                        if value is None or isinstance(value, bool)
                        else str(value)
                    )
                    cells.append(
                        Cell(f"{_DISPLAY_NAMES.get(key, key)}={value!r}", key, text)
                    )
                rows.append(SettingsRow(section, group, tuple(cells)))
        rows.append(
            SettingsRow(
                "Flow settings",
                "Flow",
                (Cell("open the flow editor", reference="flow"),),
            )
        )
        return rows

    def session_values(self, session: Session | None = None) -> dict[str, Any]:
        """Return the explicit allowlist of user-configurable session settings."""
        s = session or self.session
        referent_config = self.cfg.get_dict("_REFERENT_RESOLUTION", {})
        referent_threshold = getattr(s, "referent_confidence_threshold", None)
        referent_margin = getattr(s, "referent_ambiguity_margin", None)

        # Build values dict based on known attributes
        values: dict[str, Any] = {
            "referent_confidence_threshold": (
                referent_threshold
                if referent_threshold is not None
                else referent_config.get("confidence_threshold")
            ),
            "referent_ambiguity_margin": (
                referent_margin
                if referent_margin is not None
                else referent_config.get("ambiguity_margin")
            ),
            "summary_length": (
                s.summary_length
                if s.summary_length is not None
                else self.cfg.get_str("SUMMARY_LENGTH")
            ),
            "summary_temperature": (
                s.summary_temperature
                if s.summary_temperature is not None
                else self.cfg.get_float("SUMMARY_TEMPERATURE")
            ),
            "chunk_overlap": (
                s.chunk_overlap
                if s.chunk_overlap is not None
                else self.cfg.get_int("CHUNK_OVERLAP")
            ),
            "collection": getattr(s, "collection_name", None),
            "chat_name": getattr(s, "chat_name", None),
            "strategy": getattr(s, "strategy", None),
            "orchestrator_flow": getattr(s, "orchestrator_flow", None),
            "flow_visualizer": getattr(s, "flow_visualizer", True),
            "indexed_queries_alternatives": (
                s.indexed_queries_alternatives
                if s.indexed_queries_alternatives is not None
                else self.cfg.get_bool("_INDEXED_QUERY.use_alternates", True)
            ),
            "rerank_low_score_fallback": (
                s.rerank_low_score_fallback
                if s.rerank_low_score_fallback is not None
                else self.cfg.get_bool("_RERANK_LOW_SCORE_FALLBACK.enabled", True)
            ),
            "confidence_evaluation": QualityDimensionEvaluator.resolve_mode(
                self.cfg, s
            ),
            "main_retrieval_query_source": getattr(
                s, "main_retrieval_query_source", None
            ),
            "secondary_guardrail_query_source": getattr(
                s, "secondary_guardrail_query_source", None
            ),
            "reranking_query_source": getattr(s, "reranking_query_source", None),
            "retrieval_language": getattr(s, "retrieval_language_override", None),
            "fetch_k": getattr(s, "retriever_k", None),
            "context_chunks": getattr(s, "final_chunks_to_llm", None),
            "threshold": getattr(s, "chroma_threshold", None),
            "max_output_tokens": (
                f"{getattr(s, 'max_output_tokens', None)}"
                + (
                    f"  [override(api: max_tokens)={s.max_output_tokens_override}]"
                    if getattr(s, "max_output_tokens_override", None) is not None
                    else ""
                )
            ),
            "context_size": (
                f"{self.tokenBudget.get_context_limit()}"
                if getattr(s, "context_size_override", None) is None
                else f"override(api: num_ctx)={s.context_size_override}"
            ),
            "terminal_line_size": self._resolve_terminal_line_size(s),
            "preferred_response_language": s.preferred_response_language,
            "temperature": getattr(s, "temperature", None),
            "top_p": getattr(s, "top_p", None),
            "top_k": getattr(s, "top_k", None),
            "rerank": getattr(s, "rerank", None),
            "vector_weight": getattr(s, "vector_weight", None),
            "hyde_weight": getattr(s, "hyde_weight", None),
            "bm25_weight": getattr(s, "bm25_weight", None),
            "graph_weight": getattr(s, "graph_weight", None),
            "regex_weight": getattr(s, "regex_weight", None),
            "web_search": (
                "web_only"
                if getattr(s, "retrieve_mode", None) == "WEB"
                else (
                    "local_and_web" if getattr(s, "web_search", False) else "local_only"
                )
            ),
            "web_weight": getattr(s, "web_weight", None),
            "web_fetch_k": getattr(s, "web_fetch_k", None),
            "fetch_page_content": (
                "fetch pages"
                if getattr(s, "fetch_page_content", False)
                else "snippets only"
            ),
            "file": getattr(s, "file_name", None),
            "path": getattr(s, "file_path", None),
            "metadata": (
                "  ".join(
                    describe(k, v)
                    for k, v in (getattr(s, "metadata_filters", {}) or {}).items()
                )
                or None
            ),
            "file_cap": getattr(s, "per_file_limit", None),
            "use_chat_context": getattr(s, "use_chat_context", None),
            "history_keep": getattr(s, "turns", None),
            "history_prune": getattr(s, "prune_batch", None),
            "rewrite_context": getattr(s, "max_history_turns", None),
            "debug_level": getattr(s, "debug_level", None),
            "mark_text": getattr(s, "mark_text", False),
            "extra_ollama_options": getattr(s, "extraOllamaOptions", None),
            "ollama_top_level_params": getattr(s, "ollamaTopLevelParams", None),
            "enable_query_rewrite": getattr(s, "enable_query_rewrite", None),
            "enable_keyword_action_splitter": getattr(
                s, "enable_keyword_action_splitter", None
            ),
            "enable_pronoun_substitution": getattr(
                s,
                "enable_pronoun_substitution",
                None,
            ),
            "enable_guardrail_leg": getattr(s, "enable_guardrail_leg", None),
            "enable_vector_alternate_queries": getattr(
                s,
                "enable_vector_alternate_queries",
                None,
            ),
            "enable_low_score_fallback": getattr(
                s,
                "enable_low_score_fallback",
                None,
            ),
            "enable_low_recall_rescue": getattr(
                s,
                "enable_low_recall_rescue",
                None,
            ),
            "enable_grounding": getattr(s, "enable_grounding", None),
            "enable_indexed_query_shaping": getattr(
                s,
                "enable_indexed_query_shaping",
                None,
            ),
            "enable_indexed_query_translation": getattr(
                s,
                "enable_indexed_query_translation",
                None,
            ),
            "enable_indexed_query_wordnet_expansion": getattr(
                s,
                "enable_indexed_query_wordnet_expansion",
                None,
            ),
            "enable_original_language_vector_leg": getattr(
                s,
                "enable_original_language_vector_leg",
                None,
            ),
            "enable_vector_retriever": getattr(s, "enable_vector_retriever", None),
            "enable_hyde_retriever": getattr(s, "enable_hyde_retriever", None),
            "enable_bm25_retriever": getattr(s, "enable_bm25_retriever", None),
            "enable_graph_retriever": getattr(s, "enable_graph_retriever", None),
            "enable_regex_retriever": getattr(s, "enable_regex_retriever", None),
        }

        values["debug_mode"] = getattr(s, "debug_mode", "le") or "le"
        values["bm25_pre_filter"] = (
            self.cfg.get_float("_WEB_SEARCH.bm25_pre_filter") or 0.0
        )
        values["cosine_pre_filter"] = (
            self.cfg.get_float("_WEB_SEARCH.cosine_pre_filter") or 0.0
        )
        if values["web_fetch_k"] is None:
            values["web_fetch_k"] = self.cfg.get_int("_WEB_SEARCH.max_results") or 5
        values["web_rerank_threshold"] = getattr(s, "web_rerank_threshold", None)
        if values["web_rerank_threshold"] is None:
            values["web_rerank_threshold"] = (
                self.cfg.get_float("_WEB_SEARCH.rerank_threshold") or 0.0
            )
        for alias, canonical in self._FRIENDLY_TOKEN_MAP.items():
            if canonical in values:
                values[alias] = values[canonical]
        values["query_rewrite"] = resolve_rewrite_mode(self.cfg, s)
        return values

    def _resolve_terminal_line_size(
        self, session: Session | None = None, *, raw: Any = None
    ) -> int:
        """Return the active terminal line size, resolving the debug/no_debug dict if needed.

        When TERMINAL_LINE_SIZE is a dict, the result is driven by the session's
        debug_level so that the width tracks the live session state rather than
        the config string (which may lag after a mid-session change). ``raw``
        resolves another configured value than the active one.
        """
        raw = self.cfg.get("TERMINAL_LINE_SIZE") if raw is None else raw
        if isinstance(raw, dict):
            if int(getattr(session or self.session, "debug_level", 0) or 0) != 0:
                return int(raw.get("debug", 180))  # type: ignore[reportUnknownArgumentType]
            return int(raw.get("no_debug", 100))  # type: ignore[reportUnknownArgumentType]
        return int(str(raw)) if raw is not None else 160
