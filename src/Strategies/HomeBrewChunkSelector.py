# Local module imports
import math
import os
import re
# Standard library includes
from abc import ABC, abstractmethod
from collections import Counter, defaultdict
from typing import Any, cast

from Globals.Session import Session
from Gui.Colors import BRIGHT_YELLOW, CYAN, ORANGE, YELLOW
from Gui.FileList import FileList
from Gui.Symbols import Symbols
from Helpers.DebugHelper import DebugHelper
from Helpers.Helpers import (RETRIEVAL_TEXT_PREVIEW_LENGTH,
                             RETRIEVER_SOURCES_COLUMN_WIDTH,
                             align_retriever_sources_for_print,
                             chunk_id_for_print, colorize_retriever_sources,
                             retrieval_text_preview, truncate_for_print,
                             write_retriever_legend)
from Orchestrator.FlowVisionalizer import FlowVisionalizer

_QUERY_TOKEN_RE = re.compile(r"[a-z0-9]{3,}", re.IGNORECASE)


class ChunkSelector(ABC):
    """Abstract base for chunk-selection strategies applied after reranking."""

    def __init__(self, session: Session) -> None:
        self.session: Session = session
        self.threshold: float = self.session.chroma_threshold or 0.0
        self.per_file_limit: int = self.session.per_file_limit or 10
        # Set by filter_threshold: True when no chunk cleared the confidence
        # threshold and the cross-encoder ranking was skipped in favour of the
        # retrieval (RRF) order.  Consulted by _rank_key during selection.
        self._rerank_skipped: bool = False
        self.pretty: Any = self.session.pretty
        self.cfg: Any = self.session.cfg
        self.fileHist: FileList = FileList()
        self._file_utils: Any | None = None
        web_thr = getattr(self.session, "web_rerank_threshold", None)
        if web_thr is None and self.cfg is not None:
            web_thr = self.cfg.get_float("_WEB_SEARCH.rerank_threshold")
        self.web_rerank_threshold: float = web_thr if web_thr is not None else 0.0
        boost_raw = (
            self.cfg.get_float("SINGLE_CHUNK_SCORE_BOOST", 1.0, silent=True)
            if self.cfg is not None
            else 1.0
        )
        self.single_chunk_boost: float = (
            float(boost_raw) if boost_raw is not None else 1.0
        )
        fallback_raw = (
            self.cfg.get_bool("_RERANK_LOW_SCORE_FALLBACK.enabled", True)
            if self.cfg is not None
            else True
        )
        fallback_override = getattr(self.session, "rerank_low_score_fallback", None)
        self.rerank_low_score_fallback_option_enabled: bool = bool(
            fallback_raw if fallback_override is None else fallback_override
        )
        fallback_flow_raw = getattr(self.session, "enable_low_score_fallback", None)
        self.rerank_low_score_fallback_flow_enabled: bool = (
            True if fallback_flow_raw is None else bool(fallback_flow_raw)
        )
        rerank_raw = getattr(self.session, "rerank", None)
        rerank_enabled = True if rerank_raw is None else bool(rerank_raw)
        self.rerank_low_score_fallback_enabled: bool = bool(
            rerank_enabled
            and self.rerank_low_score_fallback_option_enabled
            and self.rerank_low_score_fallback_flow_enabled
        )
        rescue_flow_raw = getattr(self.session, "enable_low_recall_rescue", None)
        self.rerank_low_recall_rescue_enabled: bool = rerank_enabled and (
            True if rescue_flow_raw is None else bool(rescue_flow_raw)
        )

    def _get_score(self, c: Any) -> float:
        if hasattr(c, "score"):
            return float(c.score)
        return float(
            c.metadata.get("rerank_score", c.metadata.get("chroma_score", 0.0))
        )

    def _get_raw_score(self, c: Any) -> float:
        """Raw cross-encoder logit; falls back to rerank_score when absent."""
        if hasattr(c, "metadata"):
            raw = c.metadata.get("raw_rerank_score")
            if raw is not None:
                return float(raw)
        return self._get_score(c)

    def _get_retrieval_score(self, c: Any) -> float:
        """Retrieval fusion score (higher = better) used to order chunks when the
        cross-encoder rerank is skipped.  Prefers the fused RRF score, then the
        individual retriever scores, and finally the rerank/chroma score."""
        if hasattr(c, "metadata"):
            # These are fallbacks, not scores to combine: RRF already fuses
            # retriever ranks, while raw scores have different scales/meanings.
            for key in (
                "rrf_score",
                "chroma_score",
                "bm25_score",
                "graph_score",
                "regex_score",
            ):
                v = c.metadata.get(key)
                if v is not None:
                    return float(v)
        return self._get_score(c)

    def _rank_key(self, c: Any) -> float:
        """Selection sort key.  When reranking was skipped (no chunk reached the
        confidence threshold) chunks are ordered by their retrieval score;
        otherwise the cross-encoder rerank score is used."""
        return (
            self._get_retrieval_score(c) if self._rerank_skipped else self._get_score(c)
        )

    def _get_path(self, c: Any) -> str:
        if hasattr(c, "file_path"):
            return c.file_path
        return c.metadata.get("FilePath", c.metadata.get("file_path", ""))

    def _get_filename(self, c: Any) -> str:
        if hasattr(c, "file_name"):
            return c.file_name
        return c.metadata.get("FileName", c.metadata.get("file_name", ""))

    def _is_web_chunk(self, c: Any) -> bool:
        sources = str(
            c.metadata.get("retriever_sources", "") if hasattr(c, "metadata") else ""
        )
        return "web" in sources.lower()

    @staticmethod
    def _is_table_chunk(c: Any) -> bool:
        metadata = getattr(c, "metadata", {}) or {}
        if any(
            key in metadata for key in ("TableIndex", "TableHeader", "TableContext")
        ):
            return True
        return bool(
            re.match(
                r"\s*Table\s+\d+\b",
                str(getattr(c, "page_content", "") or ""),
                re.IGNORECASE,
            )
        )

    def _query_terms(self) -> set[str]:
        query_text = str(
            getattr(self.session, "final_retrieval_query", "")
            or getattr(self.session, "history_rewrite_input_query", "")
            or ""
        ).lower()
        if not query_text:
            return set()
        stopwords_set = self._query_stopwords(query_text)
        tokens = {
            tok
            for tok in _QUERY_TOKEN_RE.findall(query_text)
            if tok and tok not in stopwords_set
        }
        return tokens

    def _query_stopwords(self, query_text: str) -> set[str]:
        """Return per-query stopwords using shared NLTK implementation.

        Uses FileUtils.get_stopwords so this selector reuses the same language
        detection + NLTK caching pipeline used elsewhere.
        """
        if not query_text:
            return set()

        try:
            if self._file_utils is None:
                from Helpers.FileUtils import FileUtils

                self._file_utils = FileUtils(cfg=self.cfg, pretty=self.pretty)
            stop_words_obj = self._file_utils.get_stopwords(query_text)
        except Exception:
            return set()

        stop_words: list[str]
        if isinstance(stop_words_obj, list):
            stop_words = cast(list[str], stop_words_obj)
        else:
            stop_words = []

        resolved = {
            str(word).strip().lower()
            for word in (stop_words or [])
            if str(word).strip()
        }
        return resolved

    def _query_overlap_count(self, c: Any, query_terms: set[str]) -> int:
        if not query_terms:
            return 0
        content = str(getattr(c, "page_content", "") or "").lower()
        if not content:
            return 0
        terms_in_content = set(_QUERY_TOKEN_RE.findall(content))
        if not terms_in_content:
            return 0
        return len(query_terms.intersection(terms_in_content))

    @staticmethod
    def _coerce_positive_int(value: Any) -> int | None:
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            return None
        return parsed if parsed > 0 else None

    def _resolve_low_recall_rescue_params(
        self,
    ) -> tuple[int | None, int | None, int, int, int, int]:
        """Compute rescue guardrail parameters from session retrieval knobs.

        The returned ``fixed_k`` is local-only and must not be persisted to
        session state, preserving user intent across turns.
        """
        configured_fetch_k = self._coerce_positive_int(
            getattr(self.session, "retriever_k", None)
        )
        configured_context_chunks = self._coerce_positive_int(
            getattr(self.session, "final_chunks_to_llm", None)
        )

        # Dynamic base from fetch_k/retriever_k. Preserve legacy behavior when
        # no explicit user preference is present.
        fixed_k = configured_fetch_k or 100
        fixed_k = max(20, fixed_k)

        # Bound rescue by the effective context budget.
        context_cap = configured_context_chunks or 50
        context_cap = max(8, context_cap)

        min_local_pool = max(20, int(round(fixed_k * 0.40)))
        target_min_local_hits = min(
            context_cap,
            max(8, int(round(fixed_k * 0.24))),
        )
        max_additional = min(
            target_min_local_hits,
            max(4, int(round(fixed_k * 0.24))),
        )

        return (
            configured_fetch_k,
            configured_context_chunks,
            fixed_k,
            min_local_pool,
            target_min_local_hits,
            max_additional,
        )

    def _rescue_low_recall_local_hits(
        self,
        hits: list[tuple[Any, float, float, float]],
        misses: list[tuple[Any, float, float, float]],
    ) -> tuple[
        list[tuple[Any, float, float, float]],
        list[tuple[Any, float, float, float]],
        int,
    ]:
        """Recover likely-relevant local chunks rejected by the score threshold.

        Cross-encoder logits can under-rank tabular hardware specs. When a large
        local pool yields very few hits after thresholding, re-introduce a small
        set of local misses ranked by lexical overlap and retrieval score.
        When no table survived, reserve one slot for the best retrieval-ranked
        table fragment from the represented files, even without lexical overlap.

        Each input item is ``(chunk, raw_score, threshold, effective_score)``.
        The rescue is deliberately limited to local chunks; web results and
        non-table chunks without query overlap keep their strict threshold path.
        Returns updated hit/miss lists and the number of rescued chunks.
        """

        # Keep web results on their normal threshold path; this fallback is for
        # local document content such as tables that cross-encoders may underrank.
        local_hits = [item for item in hits if not self._is_web_chunk(item[0])]
        local_misses = [item for item in misses if not self._is_web_chunk(item[0])]

        local_pool = len(local_hits) + len(local_misses)
        if not local_hits or not local_misses:
            return hits, misses, 0

        # Guardrails: run only on large local pools and sparse hit sets, sized
        # dynamically from fetch_k/context_chunks preferences.
        (
            configured_fetch_k,
            configured_context_chunks,
            fixed_k,
            min_local_pool,
            target_min_local_hits,
            max_additional,
        ) = self._resolve_low_recall_rescue_params()
        if local_pool < min_local_pool or len(local_hits) >= target_min_local_hits:
            return hits, misses, 0

        query_terms = self._query_terms()
        if not query_terms:
            return hits, misses, 0

        hit_paths = {
            self._get_path(item[0]) for item in local_hits if self._get_path(item[0])
        }
        # Prefer misses from files already represented among the hits, avoiding
        # a rescue that broadens the answer context to unrelated documents.
        scoped_misses = [
            item
            for item in local_misses
            if (not hit_paths) or (self._get_path(item[0]) in hit_paths)
        ]
        if not scoped_misses:
            return hits, misses, 0

        ranked_candidates: list[tuple[int, float, tuple[Any, float, float, float]]] = []
        table_candidates: list[tuple[float, tuple[Any, float, float, float]]] = []
        for item in scoped_misses:
            chunk = item[0]
            # Query overlap is a keyword match against the chunk text;
            # _get_retrieval_score supplies the tie-breaker, not the search.
            retrieval_score = self._get_retrieval_score(chunk)
            if self._is_table_chunk(chunk):
                table_candidates.append((retrieval_score, item))
            overlap = self._query_overlap_count(chunk, query_terms)
            if overlap <= 0:
                continue
            ranked_candidates.append((overlap, retrieval_score, item))

        if not ranked_candidates and not table_candidates:
            return hits, misses, 0

        ranked_candidates.sort(key=lambda row: (row[0], row[1]), reverse=True)
        best_table: tuple[Any, float, float, float] | None = None
        if table_candidates and not any(
            self._is_table_chunk(item[0]) for item in local_hits
        ):
            best_table = max(table_candidates, key=lambda row: row[0])[1]
            ranked_candidates = [
                row for row in ranked_candidates if row[2] is not best_table
            ]
            ranked_candidates.insert(
                0,
                (
                    self._query_overlap_count(best_table[0], query_terms),
                    self._get_retrieval_score(best_table[0]),
                    best_table,
                ),
            )
        need = target_min_local_hits - len(local_hits)
        add_count = min(max_additional, need, len(ranked_candidates))
        if add_count <= 0:
            return hits, misses, 0

        rescued_items = [row[2] for row in ranked_candidates[:add_count]]
        rescued_ids = {id(item[0]) for item in rescued_items}

        new_hits = list(hits)
        new_hits.extend(rescued_items)
        # Restore the normal effective-logit order, not the candidate ranking.
        new_hits.sort(key=lambda item: item[3], reverse=True)
        new_misses = [item for item in misses if id(item[0]) not in rescued_ids]

        overlap_count = sum(
            self._query_overlap_count(item[0], query_terms) > 0
            for item in rescued_items
        )
        self.pretty.write(
            "I",
            "Rerank fallback",
            (
                "Low-recall rescue action: Added "
                f"{add_count} local chunk(s) ({overlap_count} with query overlap) "
                f"(input_fetch_k={configured_fetch_k!r} "
                f"input_context_chunks={configured_context_chunks!r} "
                f"fixed_k={fixed_k} "
                f"min_local_pool={min_local_pool} "
                f"target_min_local_hits={target_min_local_hits} "
                f"max_additional={max_additional}; "
                f"local hits {len(local_hits)}->{len(local_hits) + add_count}, "
                f"pool={local_pool})."
            ),
            color=BRIGHT_YELLOW,
        )
        if best_table is not None:
            chunk = best_table[0]
            context = str(getattr(chunk, "page_content", "") or "").splitlines()
            table_reference = context[0] if context else "table chunk"
            self.pretty.write(
                "I",
                "Rerank fallback",
                "Low-recall rescue: Kept the best retrieval-ranked table chunk "
                f"in a reserved rescue slot: {self._get_filename(chunk)} | "
                f"{table_reference} "
                f"(retrieval score={self._get_retrieval_score(chunk):.4f}).",
                color=BRIGHT_YELLOW,
            )

        return new_hits, new_misses, add_count

    @staticmethod
    def _sigmoid(x: float) -> float:
        return 1.0 / (1.0 + math.exp(-x))

    def _print_final_score(
        self,
        misses: list[tuple[Any, float, float, float]],
        hits: list[tuple[Any, float, float, float]],
    ) -> None:
        """Threshold is sigmoid-probability [0, 1]; raw logit and sigmoid are shown side by side."""
        # Keep a fixed retriever column width so long labels (for example
        # regex fusion labels) cannot push the File column to the right.
        sources_width = RETRIEVER_SOURCES_COLUMN_WIDTH
        header = (
            f"{{:>3}}  {{:>16}}  {{:>8}}  {{:>9}}  "
            f"{{:<{sources_width}}}  {{:<40}}  {{:<{RETRIEVAL_TEXT_PREVIEW_LENGTH}}}  {{}}"
        )
        row = (
            f"{{:>2}}  {{:>8.4f}} [{{:.3f}}]  ({{:>6.4f}})  "
            f"{{:>+9.4f}}  {{:<{sources_width}}}  {{:<40}}  {{:<{RETRIEVAL_TEXT_PREVIEW_LENGTH}}}  {{}}"
        )
        row_b = (
            f"{{:>2}}  {{:>8.4f}}+[{{:.3f}}]  ({{:>6.4f}})  "
            f"{{:>+9.4f}}  {{:<{sources_width}}}  {{:<40}}  {{:<{RETRIEVAL_TEXT_PREVIEW_LENGTH}}}  {{}}"
        )
        stage_label = "Score select"

        has_boosted = any(eff != sc for _, sc, _, eff in misses + hits)
        if has_boosted:
            self.pretty.write(
                "I",
                stage_label,
                "logit+ = effective logit after single-chunk boost (raw in raw_rerank_score)",
                color=CYAN,
            )
        write_retriever_legend(self.pretty, stage_label, "A")
        self.pretty.write(
            "A",
            stage_label,
            header.format(
                "",
                "Logit [Sigmoid]",
                "Thr",
                "ΔProb",
                "Retrievers",
                "File",
                "Text",
                "Chunk ID",
            ),
            color=CYAN,
            wrap=False,
        )
        divider_len = len(
            header.format(
                "",
                "Logit [Sigmoid]",
                "Thr",
                "ΔProb",
                "Retrievers",
                "File",
                "Text",
                "Chunk ID",
            )
        )
        self.pretty.write("A", stage_label, "-" * divider_len, color=CYAN, wrap=False)

        for c, sc, thr, eff in misses:
            dev = self._sigmoid(eff) - thr
            fn = truncate_for_print(self._get_filename(c) or "<unknown>", 40)
            sources: str = align_retriever_sources_for_print(
                str(
                    c.metadata.get("retriever_sources", "")
                    if hasattr(c, "metadata")
                    else ""
                ),
                sources_width,
            )
            text = retrieval_text_preview(getattr(c, "page_content", ""))
            if eff != sc:
                self.pretty.write(
                    "A",
                    stage_label,
                    row_b.format(
                        Symbols.sym_fail(),
                        eff,
                        self._sigmoid(eff),
                        thr,
                        dev,
                        sources,
                        fn,
                        text,
                        chunk_id_for_print(c),
                    ),
                    display_formatter=colorize_retriever_sources,
                    wrap=False,
                )
            else:
                self.pretty.write(
                    "A",
                    stage_label,
                    row.format(
                        Symbols.sym_fail(),
                        sc,
                        self._sigmoid(eff),
                        thr,
                        dev,
                        sources,
                        fn,
                        text,
                        chunk_id_for_print(c),
                    ),
                    display_formatter=colorize_retriever_sources,
                    wrap=False,
                )
            if DebugHelper.check_session(self.session, 3200):
                full_text: str = str(getattr(c, "page_content", "") or "")
                self.pretty.write("A", "Chunk content", full_text)

        for c, sc, thr, eff in hits:
            dev = self._sigmoid(eff) - thr
            fn = truncate_for_print(self._get_filename(c) or "<unknown>", 40)
            sources = align_retriever_sources_for_print(
                str(
                    c.metadata.get("retriever_sources", "")
                    if hasattr(c, "metadata")
                    else ""
                ),
                sources_width,
            )
            text = retrieval_text_preview(getattr(c, "page_content", ""))
            sym = ("⬆" + Symbols.sym_ok()) if eff != sc else Symbols.sym_ok()
            if eff != sc:
                self.pretty.write(
                    "A",
                    stage_label,
                    row_b.format(
                        sym,
                        eff,
                        self._sigmoid(eff),
                        thr,
                        dev,
                        sources,
                        fn,
                        text,
                        chunk_id_for_print(c),
                    ),
                    display_formatter=colorize_retriever_sources,
                    wrap=False,
                )
            else:
                self.pretty.write(
                    "A",
                    stage_label,
                    row.format(
                        sym,
                        sc,
                        self._sigmoid(eff),
                        thr,
                        dev,
                        sources,
                        fn,
                        text,
                        chunk_id_for_print(c),
                    ),
                    display_formatter=colorize_retriever_sources,
                    wrap=False,
                )
            if DebugHelper.check_session(self.session, 3200):
                full_text = str(getattr(c, "page_content", "") or "")
                self.pretty.write("A", "Chunk content", full_text)

    def filter_threshold(self, chunks: list[Any]) -> list[Any]:
        # Local files with exactly one chunk in the pool get a logit boost so they
        # are not penalised relative to multi-chunk documents.  Web chunks are
        # excluded from the boost — their web_rerank_threshold is the gate.
        file_counts: Counter[str] = Counter(self._get_path(c) for c in chunks)
        boost = self.single_chunk_boost
        logit_boost = math.log(boost) if boost > 1.0 else 0.0

        # When no local chunk clears the confidence threshold the cross-encoder
        # is unconfident about the whole pool (common with mmarco-style rerankers
        # on technical/tabular content, where the correct answer can be demoted
        # to last).  In that case skip reranking entirely: keep every chunk and
        # let the selector order them by retrieval (RRF) score instead.
        local_raw_scores = [
            self._get_raw_score(c)
            for c in chunks
            if "Web"
            not in str(
                c.metadata.get("retriever_sources", "")
                if hasattr(c, "metadata")
                else ""
            )
        ]
        max_local_raw = max(local_raw_scores, default=0.0)
        below_local_threshold = bool(local_raw_scores) and (
            self._sigmoid(max_local_raw) < self.threshold
        )
        if below_local_threshold:
            if self.rerank_low_score_fallback_enabled:
                self.pretty.write(
                    "I",
                    "Rerank fallback",
                    "Low-score fallback action: Running because "
                    "the configuration/session fallback switch is on "
                    f"(best final score {self._sigmoid(max_local_raw):.3f} < threshold {self.threshold:.2f}).",
                    color=BRIGHT_YELLOW,
                )
            else:
                skip_reasons: list[str] = []
                if not self.rerank_low_score_fallback_option_enabled:
                    skip_reasons.append("configuration/session fallback switch is off")
                if not self.rerank_low_score_fallback_flow_enabled:
                    skip_reasons.append("run_low_score_fallback is off")
                reason_text = (
                    " and ".join(skip_reasons)
                    if skip_reasons
                    else "fallback toggle is off"
                )
                self.pretty.write(
                    "I",
                    "Rerank fallback",
                    "Low-score fallback action: Skipped because "
                    f"{reason_text} "
                    f"(best final score {self._sigmoid(max_local_raw):.3f} < threshold {self.threshold:.2f}).",
                    color=YELLOW,
                )
        self._rerank_skipped = (
            self.rerank_low_score_fallback_enabled and below_local_threshold
        )
        if self._rerank_skipped:
            FlowVisionalizer.print_label(
                self.session, "F43", "triggered: all local scores below threshold"
            )
        elif below_local_threshold:
            FlowVisionalizer.print_label(
                self.session, "F43", "skipped: fallback disabled"
            )
        else:
            FlowVisionalizer.print_label(
                self.session, "F43", "skipped: threshold condition not met"
            )
        self.session.rerank_low_confidence_fallback_triggered = bool(
            self._rerank_skipped
        )
        self.session.rerank_partial_recall_rescue_triggered = False
        if self._rerank_skipped:
            self.pretty.write(
                "W",
                "Rerank skipped",
                f"No chunk reached the confidence threshold "
                f"(best sigmoid {self._sigmoid(max_local_raw):.3f} < {self.threshold:.2f}) — "
                f"ranking by retrieval score instead of the cross-encoder.",
                color=ORANGE,
            )
            return list(chunks)
        if (
            not self.rerank_low_score_fallback_enabled
            and below_local_threshold
            and DebugHelper.check_session(self.session, 1000)
        ):
            self.pretty.write(
                "I",
                "Rerank fallback",
                "Low-score fallback is disabled; applying strict threshold filtering.",
                color=CYAN,
            )

        hits: list[tuple[Any, float, float, float]] = []
        misses: list[tuple[Any, float, float, float]] = []

        for c in chunks:
            raw = self._get_raw_score(c)
            sources = str(
                c.metadata.get("retriever_sources", "")
                if hasattr(c, "metadata")
                else ""
            )
            is_web = "web" in sources.lower()
            thr = self.web_rerank_threshold if is_web else self.threshold
            path = self._get_path(c)
            eff = (
                raw + logit_boost
                if (logit_boost > 0 and not is_web and file_counts[path] == 1)
                else raw
            )
            (hits if self._sigmoid(eff) >= thr else misses).append((c, raw, thr, eff))

        misses.sort(key=lambda x: x[3])
        hits.sort(key=lambda x: x[3], reverse=True)

        if DebugHelper.check_session(self.session, 1000):
            self._print_final_score(misses, hits)

        rescued_count = 0
        if self.rerank_low_recall_rescue_enabled:
            FlowVisionalizer.print_label(self.session, "F44", "started")
            hits, misses, rescued_count = self._rescue_low_recall_local_hits(
                hits,
                misses,
            )
            FlowVisionalizer.print_label(
                self.session, "F44", f"rescued={rescued_count}"
            )
        self.session.rerank_partial_recall_rescue_triggered = rescued_count > 0

        strategy: str = self.session.strategy or "m"
        thr_info = (
            f"local={self.threshold:.4f}  web={self.web_rerank_threshold:.4f}"
            if self.web_rerank_threshold != self.threshold
            else f"{self.threshold:.4f}"
        )
        boost_info = f"  single-chunk boost ×{boost:.2f}" if boost > 1.0 else ""
        rescue_info = (
            f"  low-recall rescue +{rescued_count}" if rescued_count > 0 else ""
        )
        self.pretty.write(
            "I",
            f"Strategy: {strategy.lower()}",
            f"{len(hits)} chunks selected after thresholding  {thr_info}{boost_info}{rescue_info}",
            color=CYAN,
        )
        return [c for c, _, _, _ in hits]

    def _debugPrint(self, selected: list[Any]):
        if not selected:
            return
        cap = self.session.final_chunks_to_llm or len(selected)
        self.pretty.write(
            "I", "Selected", f"{min(len(selected), cap)} chunks selected", color=CYAN
        )
        header = "{:>2}  {:>16}  {:<40}  {:<70}  {}"
        row = "{:>2}  {:>8.4f} [{:.3f}]  {:<40}  {:<70}  {}"
        self.pretty.write(
            "D",
            "Selected",
            header.format("#", "Score [Sigmoid]", "File", "Text", "Chunk ID"),
            color=CYAN,
            wrap=False,
        )
        self.pretty.write(
            "D",
            "Selected",
            "-"
            * len(header.format("#", "Score [Sigmoid]", "File", "Text", "Chunk ID")),
            color=CYAN,
            wrap=False,
        )
        for idx, doc in enumerate(
            selected[: self.session.final_chunks_to_llm], start=1
        ):
            fn = truncate_for_print(self._get_filename(doc) or "<unknown>", 40)
            sc = self._get_score(doc)
            sig = self._sigmoid(self._get_raw_score(doc))
            text = retrieval_text_preview(getattr(doc, "page_content", ""), 70)
            self.pretty.write(
                "D",
                "Selected",
                row.format(idx, sc, sig, fn, text, chunk_id_for_print(doc)),
                wrap=False,
            )

    def _print_chunk_content(self, chunks: list[Any]) -> None:
        """Print full chunk text and metadata for each chunk (debug level 3200).

        Emits one block per chunk with:
          - file name, file type, language
          - full file path
          - chunk_id, FileHash
          - all available scores (final, chroma, rerank, rrf) + retriever sources
          - stored metadata (fields not shown via dedicated lines above)
          - the raw page_content text
        """
        _SHOWN_KEYS: frozenset[str] = frozenset(
            {
                "FileName",
                "file_name",
                "FilePath",
                "file_path",
                "chunk_id",
                "id",
                "FileHash",
                "FileType",
                "Language",
                "retriever_sources",
                "chroma_score",
                "chroma_sim",
                "dist",
                "rerank_score",
                "raw_rerank_score",
                "rrf_score",
                "bm25_score",
                "graph_score",
                "regex_score",
                "position",
                "snippet",  # web docs: printed on its own line below, not in extra_meta
            }
        )
        div = "─" * 90
        if not chunks:
            return
        self.pretty.write("D", "Chunk content", div, color=CYAN)
        for idx, c in enumerate(chunks, start=1):
            meta: dict[str, Any] = getattr(c, "metadata", {}) or {}
            fn = self._get_filename(c) or "<unknown>"
            fp = self._get_path(c) or "<unknown>"
            chunk_id = chunk_id_for_print(c)
            file_hash = str(meta.get("FileHash") or "<none>")
            file_type = str(meta.get("FileType") or "")
            lang = str(meta.get("Language") or "")
            sources = str(meta.get("retriever_sources") or "")
            content = str(getattr(c, "page_content", "") or "")

            sc = self._get_score(c)
            scores_parts: list[str] = [f"score={sc:.4f}"]
            chroma_sc = meta.get("chroma_score")
            rerank_sc = meta.get("rerank_score")
            rrf_sc = meta.get("rrf_score")
            regex_sc = meta.get("regex_score")
            if chroma_sc is not None:
                scores_parts.append(f"chroma={float(chroma_sc):.4f}")
            if rerank_sc is not None:
                scores_parts.append(f"rerank={float(rerank_sc):.4f}")
            if rrf_sc is not None:
                scores_parts.append(f"rrf={float(rrf_sc):.4f}")
            if regex_sc is not None:
                scores_parts.append(f"regex={float(regex_sc):.4f}")

            extra_meta = {k: v for k, v in meta.items() if k not in _SHOWN_KEYS}

            label = f"#{idx}"
            self.pretty.write("D", label, div, color=CYAN)
            self.pretty.write("D", label, f"file={fn}  type={file_type}  lang={lang}")
            self.pretty.write("D", label, f"path={fp}")
            self.pretty.write("D", label, f"chunk_id={chunk_id}  file_hash={file_hash}")
            self.pretty.write(
                "D", label, f"{' '.join(scores_parts)}  sources={sources}"
            )
            if extra_meta:
                self.pretty.write(
                    "D", label, "  ".join(f"{k}={v}" for k, v in extra_meta.items())
                )
            # For web docs: show the snippet that was fed to the cross-encoder
            # for scoring (separate from the full page_content sent to the LLM).
            if meta.get("snippet"):
                self.pretty.write("D", label, f"[scored on snippet] {meta['snippet']}")
            self.pretty.write("D", label, content)
        self.pretty.write("D", "Chunk content", div, color=CYAN)

    @abstractmethod
    def select(self, chunks: list[Any]) -> list[Any]: ...


class ScoreRankedSelector(ChunkSelector):
    """Score-ranked selection. Fills the context window with the highest-scoring
    chunks regardless of source file. Used by DEFAULT, WIDE, and ULTRA_WIDE."""

    def select(self, chunks: list[Any]) -> list[Any]:
        filtered = self.filter_threshold(chunks)
        ordered = sorted(filtered, key=lambda c: self._rank_key(c), reverse=True)
        selected = ordered[: self.session.final_chunks_to_llm]
        for c in selected:
            path = self._get_path(c)
            if path:
                self.fileHist.set(
                    f"{self.session.collection_name}_{self.session.chat_name}",
                    "File",
                    os.path.basename(path),
                    path,
                )
        self.pretty.write(
            "I",
            "Chunk selector: Score",
            f"Ranked     Selected {len(selected)} chunks.",
        )
        if DebugHelper.check_session(self.session, 1000):
            self._debugPrint(ordered)
        if DebugHelper.check_session(self.session, 3200):
            self._print_chunk_content(selected)
        return selected


class PerFileCapSelector(ChunkSelector):
    """Per-file capped selection. Groups chunks by source file, ranks files by
    chunk count, then takes up to ``filelim`` top-scored chunks per file.
    Prevents a single large document from monopolising the context window."""

    def select(self, chunks: list[Any]) -> list[Any]:
        self.per_file_limit = (
            self.session.per_file_limit or self.session.final_chunks_to_llm or 10
        )
        filtered = self.filter_threshold(chunks)
        counts = Counter(self._get_path(c) for c in filtered)
        selected: list[Any] = []
        final_chunks_to_llm: int = self.session.final_chunks_to_llm or 10
        for path, _ in counts.most_common():
            # print(f"Len selected: {len(selected)} vs. window {self.session.final_chunks_to_llm}")
            if len(selected) >= final_chunks_to_llm:
                break

            base = os.path.basename(path)
            self.fileHist.set(
                f"{self.session.collection_name}_{self.session.chat_name}",
                "File",
                base,
                path,
            )
            if self.session.debug_level == 3000:
                self.pretty.write(
                    "D", "Per File Cap", f"Promising file path is: {path}"
                )

            group = [c for c in filtered if self._get_path(c) == path]
            group.sort(key=lambda c: self._rank_key(c), reverse=True)

            take = min(self.per_file_limit, final_chunks_to_llm - len(selected))
            if self.session.debug_level == 3000:
                msg = "Chat Context" if path == "Chat Context" else "Path"
                self.pretty.write(
                    "D",
                    "Chunk selector: Per File Cap",
                    f"Selected {len(group[:take])} chunks from {msg}: {path}",
                )
            selected.extend(group[:take])

        if DebugHelper.check_session(self.session, 1000):
            self._debugPrint(selected)
        if DebugHelper.check_session(self.session, 3200):
            self._print_chunk_content(selected[: self.session.final_chunks_to_llm])
        return selected[: self.session.final_chunks_to_llm]


class SingleDocumentSelector(ChunkSelector):
    """Single-document focused selection. Compares the file with the highest
    individual chunk score against the file with the most chunks; the winner
    supplies all context. Best for questions targeting a specific document."""

    def select(self, chunks: list[Any]) -> list[Any]:
        filtered = self.filter_threshold(chunks)
        if not filtered:
            return []

        by_path: defaultdict[str, list[Any]] = defaultdict(list)
        for c in filtered:
            by_path[self._get_path(c)].append(c)

        def _best_score(path: str) -> float:
            return max(self._rank_key(c) for c in by_path[path])

        # find highest‐score path vs. highest‐count path
        top_path = max(by_path, key=_best_score)
        count_path = max(by_path.items(), key=lambda kv: len(kv[1]))[0]

        if top_path == count_path:
            doc0 = by_path[top_path][0]
            _name = self._get_filename(doc0)
            self.pretty.write(
                "A",
                "Chunk selector: Single Document",
                f"Path with highest score {_best_score(top_path):.4f} "
                f"matches most chunks. Full path: {top_path}",
            )
            chosen = top_path
        else:
            self.pretty.write(
                "I",
                "Chunk selector: Single Document",
                f"Choosing most\u2010chunks path {count_path} "
                f"over highest\u2010score path {top_path}.",
            )
            self.pretty.write(
                "I",
                "Chunk selector: Single Document",
                f"over highest‐score path {top_path}.",
            )
            chosen = count_path

        best_chunks = sorted(
            by_path[chosen], key=lambda c: self._rank_key(c), reverse=True
        )
        base = os.path.basename(chosen)
        self.fileHist.set(
            f"{self.session.collection_name}_{self.session.chat_name}",
            "File",
            base,
            chosen,
        )
        self.pretty.write(
            "I",
            "Chunk selector: Single Document",
            f"Final: Selected {len(best_chunks[:self.session.final_chunks_to_llm])} chunks.",
        )
        if DebugHelper.check_session(self.session, 1000):
            self._debugPrint(best_chunks)
        if DebugHelper.check_session(self.session, 3200):
            self._print_chunk_content(best_chunks[: self.session.final_chunks_to_llm])

        return best_chunks[: self.session.final_chunks_to_llm]


class ChunkSelectionService:
    """Factory that maps ``session.strategy`` to the appropriate selector."""

    def __init__(self, session: Session) -> None:
        self.session: Session = session

    def get_selector(self) -> ChunkSelector:
        strat: str = (self.session.strategy or "default").lower()
        if strat in ("wide", "ultra_wide", "default"):
            selector = ScoreRankedSelector(self.session)
        elif strat == "balanced_file_cap":
            selector = PerFileCapSelector(self.session)
        elif strat == "narrow":
            selector = SingleDocumentSelector(self.session)
        else:
            raise ValueError(f"Unknown strategy {self.session.strategy}")
        selector.pretty.write(
            "I",
            "Chunk selection",
            f"Strategy '{strat.upper()}' → {type(selector).__name__}",
            color=YELLOW,
        )
        return selector

    def select_chunks(self, chunks: list[Any]) -> list[Any]:
        return self.get_selector().select(chunks)
