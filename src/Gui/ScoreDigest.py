"""Format the answer confidence digest for Markdown and terminal output."""

import re
from html import escape
from itertools import zip_longest
from typing import TYPE_CHECKING

from Config.Config import Config
from Gui.Colors import GREEN, ORANGE, RESET, YELLOW
from Gui.Symbols import Symbols
from Helpers.QualityDimensionEvaluator import QualityDimensionEvaluator

if TYPE_CHECKING:
    from Chat.ConfidenceEvaluator import AnswerConfidenceResult
    from Orchestrator.OrchestratorTypes import (FusionSummary, RerankerSummary,
                                                RetrieverScoreSummary)


class ScoreDigest:
    """Present retrieval heuristics and optional answer-text review."""

    @staticmethod
    def _table_cell(value: str) -> str:
        return re.sub(
            r"([\\`*_~\[\]|])",
            r"\\\1",
            escape(re.sub(r"[\r\n]+", " ", value), quote=False),
        )

    def __init__(self, cfg: Config) -> None:
        self.cfg = cfg

    def build_confidence_summary(
        self,
        *,
        level: str,
        score: float,
        c_top: float,
        c_mean_top3: float,
        c_coverage: float,
        c_local: float,
        c_fallback_penalty: float,
        top_score: float,
        mean_top3: float,
        coverage: float,
        local_share: float,
        evidence_chunks: int,
        fallback_triggered: bool,
        note: str = "",
        quality_dimensions: dict[str, dict[str, float]] | None = None,
        judge_model: str | None = None,
        retriever_scores: dict[str, "RetrieverScoreSummary"] | None = None,
        retriever_language_scores: (
            dict[str, dict[str, "RetrieverScoreSummary"]] | None
        ) = None,
        fusion_summary: "FusionSummary | None" = None,
        reranker_summary: "RerankerSummary | None" = None,
        reranker_requested: bool | None = None,
    ) -> str:
        """Return the confidence metrics and any quality reviews as Markdown."""
        normalized_level = str(level or "LOW").strip().upper()
        icon = Symbols.sym_icon(
            normalized_level
            if normalized_level in {"HIGH", "MEDIUM", "LOW"}
            else "INFO"
        )
        cfg = self.cfg
        has_retrieval_details = bool(
            retriever_scores
            or retriever_language_scores
            or fusion_summary is not None
            or reranker_requested is not None
        )
        lines: list[str] = [
            f"{icon}{normalized_level}",
            "",
            (
                "### Retrieval and heuristic confidence:"
                if has_retrieval_details
                else "### Heuristic Confidence:"
            ),
        ]

        metrics: list[tuple[str, str, str]] = [
            (
                "C_heuristic",
                f"{score:.2f}",
                "uncalibrated retrieval heuristic in [0,1], not a probability.",
            ),
            (
                "C_top_score",
                f"{c_top:.2f}",
                "weighted best-chunk signal "
                f"({cfg.get_float('_CONFIDENCE_EVALUATOR.weight_top'):.2f} x top_score).",
            ),
            (
                "C_mean_top3",
                f"{c_mean_top3:.2f}",
                "weighted top-3 stability "
                f"({cfg.get_float('_CONFIDENCE_EVALUATOR.weight_mean_top'):.2f} x mean_top3).",
            ),
            (
                "C_slot_utilization",
                f"{c_coverage:.2f}",
                "weighted evidence-slot utilization "
                f"({cfg.get_float('_CONFIDENCE_EVALUATOR.weight_coverage'):.2f} x slot_utilization).",
            ),
            (
                "C_local_share",
                f"{c_local:.2f}",
                "weighted local-source share "
                f"({cfg.get_float('_CONFIDENCE_EVALUATOR.weight_local'):.2f} x local_share).",
            ),
            (
                "C_fallback_penalty",
                f"{c_fallback_penalty:.2f}",
                "subtraction when low-confidence rerank fallback was used.",
            ),
            (
                "top_score",
                f"{top_score:.2f}",
                "best normalized selected-chunk retrieval score.",
            ),
            (
                "mean_top3",
                f"{mean_top3:.2f}",
                "average normalized score of the first 3 selected chunks.",
            ),
            (
                "slot_utilization",
                f"{coverage:.2f}",
                "selected_chunks / final_chunks_to_llm, capped at 1.00.",
            ),
            (
                "local_share",
                f"{local_share:.2f}",
                "fraction of selected chunks not marked as web.",
            ),
            (
                "selected_chunks",
                str(evidence_chunks),
                "number of selected evidence chunks.",
            ),
            (
                "rerank_fallback",
                "on" if fallback_triggered else "off",
                "whether fallback rerank logic was triggered.",
            ),
        ]

        if note:
            lines.extend(("", f"Note: {note}"))
        if has_retrieval_details:
            lines.extend(
                (
                    "",
                    "| Retriever → | Lang | Hits | Best | Fusion → | Result | Reranker → | Result | Heuristic | Value | Meaning |",
                    "| --- | --- | ---: | ---: | --- | ---: | --- | ---: | --- | ---: | --- |",
                )
            )
            retriever_rows: list[tuple[str, str, str, str]] = []
            for label in ("Vector", "HyDE", "BM25", "Graph", "Regex", "Web"):
                groups = (retriever_language_scores or {}).get(label)
                if groups is None:
                    aggregate = (retriever_scores or {}).get(label)
                    groups = {"all": aggregate} if aggregate is not None else {}
                for language, result in sorted(
                    groups.items(), key=lambda item: (item[0] == "unknown", item[0])
                ):
                    value = (
                        f"{result.best:.3f}"
                        if result.best is not None
                        else "no hits" if result.hits == 0 else "unavailable"
                    )
                    if result.best is not None and result.missing_scores:
                        value += " (partial)"
                    safe_language = self._table_cell(
                        "?" if language == "unknown" else language or "n/a"
                    )
                    retriever_rows.append(
                        (label, safe_language, str(result.hits), value)
                    )
            fusion_rows = (
                [
                    ("Mode", fusion_summary.mode),
                    (
                        "Candidates",
                        (
                            str(fusion_summary.candidates)
                            if fusion_summary.candidates is not None
                            else "not run"
                        ),
                    ),
                    ("After cap", str(fusion_summary.after_cap)),
                    (
                        "Best RRF",
                        (
                            f"{fusion_summary.best_rrf:.4f}"
                            if fusion_summary.best_rrf is not None
                            else "n/a"
                        ),
                    ),
                ]
                if fusion_summary is not None
                else [("Status", "unavailable")]
            )
            status = (
                "skipped"
                if reranker_requested is False
                else (
                    "unavailable"
                    if reranker_summary is None
                    else (
                        "no valid scores"
                        if reranker_summary.scored == 0 and reranker_summary.nonfinite
                        else (
                            "no candidates"
                            if reranker_summary.scored == 0
                            else "executed"
                        )
                    )
                )
            )
            rerank_rows = [
                ("Status", status),
                ("Scored", str(reranker_summary.scored) if reranker_summary else "n/a"),
                (
                    "Best logit",
                    (
                        f"{reranker_summary.best_logit:.3f}"
                        if reranker_summary and reranker_summary.best_logit is not None
                        else "n/a"
                    ),
                ),
                (
                    "Mean top 3",
                    (
                        f"{reranker_summary.mean_top3:.3f}"
                        if reranker_summary and reranker_summary.mean_top3 is not None
                        else "n/a"
                    ),
                ),
                ("Selected", str(evidence_chunks)),
            ]
            for retriever, fusion, rerank, metric in zip_longest(
                retriever_rows, fusion_rows, rerank_rows, metrics
            ):
                name, language, hits, best = retriever or ("", "", "", "")
                fusion_name, fusion_value = fusion or ("", "")
                rerank_name, rerank_value = rerank or ("", "")
                metric_name, metric_value, meaning = metric or ("", "", "")
                lines.append(
                    f"| {name} | {language} | {hits} | {best} | {fusion_name} | {fusion_value} | "
                    f"{rerank_name} | {rerank_value} | {metric_name} | {metric_value} | {meaning} |"
                )
            if any(row[1] == "?" for row in retriever_rows):
                lines.extend(("", "Lang: ? = unknown language."))
            if reranker_summary is not None and reranker_summary.nonfinite:
                lines.extend(
                    (
                        "",
                        f"Reranker: {reranker_summary.nonfinite} non-finite score(s) "
                        "excluded from the score statistics.",
                    )
                )
        else:
            lines.extend(("", "| Metric | Value | Meaning |", "| --- | ---: | --- |"))
            lines.extend(
                f"| {name} | {value} | {meaning} |" for name, value, meaning in metrics
            )
        if quality_dimensions:
            has_heuristic = any(
                "heuristic" in scores for scores in quality_dimensions.values()
            )
            has_judge = any("llm" in scores for scores in quality_dimensions.values())

            def quality_rows(
                scorer: str, dimensions: dict[str, tuple[str, str]]
            ) -> list[tuple[str, str, str]]:
                rows: list[tuple[str, str, str]] = []
                for key, (label, explanation) in dimensions.items():
                    value = quality_dimensions.get(key, {}).get(scorer)
                    rows.append(
                        (
                            label,
                            f"{value:.2f}" if value is not None else "not assessed",
                            explanation,
                        )
                    )
                return rows

            heuristic_rows = (
                quality_rows("heuristic", QualityDimensionEvaluator.HEURISTIC_METRICS)
                if has_heuristic
                else []
            )
            judge_rows = (
                quality_rows("llm", QualityDimensionEvaluator.JUDGE_METRICS)
                if has_judge
                else []
            )
            heuristic_header = "Heuristic metric<br>(no answer quality verification)"
            judge_header = f"Judge: {self._table_cell(judge_model or 'unspecified')}<br>(answer text only)"
            if has_heuristic and has_judge:
                lines.extend(
                    (
                        "",
                        f"| {heuristic_header} | Value | Meaning | {judge_header} | Value | Meaning |",
                        "| --- | ---: | --- | --- | ---: | --- |",
                    )
                )
                for heuristic, judge in zip_longest(heuristic_rows, judge_rows):
                    name, value, meaning = heuristic or ("", "", "")
                    judge_name, judge_value, judge_meaning = judge or ("", "", "")
                    lines.append(
                        f"| {name} | {value} | {meaning} | "
                        f"{judge_name} | {judge_value} | {judge_meaning} |"
                    )
            elif has_heuristic or has_judge:
                header = heuristic_header if has_heuristic else judge_header
                lines.extend(
                    ("", f"| {header} | Value | Meaning |", "| --- | ---: | --- |")
                )
                for name, value, meaning in heuristic_rows or judge_rows:
                    lines.append(f"| {name} | {value} | {meaning} |")
            if has_judge:
                lines.extend(
                    (
                        "",
                        "Subjective ratings, not probabilities. The judge sees neither "
                        "the question nor source evidence and may share the generator's blind spots. "
                        "Accuracy, answer completeness, reasoning validity, and citation "
                        "support: not assessed.",
                    )
                )
        return "\n".join(lines)

    @staticmethod
    def resolve_confidence_payload(
        confidence: "AnswerConfidenceResult | None",
    ) -> tuple[str, str]:
        """Return the level and content for an answer confidence notice."""
        if confidence is None:
            return "", ""
        summary = confidence.summary.strip()
        level = confidence.level.strip().upper()
        if summary:
            return level, summary
        if level:
            return (
                level,
                f"{Symbols.sym_icon(level)}{level}\n"
                f"- C_heuristic={float(confidence.score):.2f}: uncalibrated retrieval heuristic in [0,1].",
            )
        return "", ""

    @staticmethod
    def build_confidence_notice(confidence: "AnswerConfidenceResult | None") -> str:
        """Wrap the digest in its Markdown answer section."""
        _, payload = ScoreDigest.resolve_confidence_payload(confidence)
        if not payload:
            return ""
        return f"\n\n---\n\n**Answer confidence:**\n{payload}"

    @staticmethod
    def build_confidence_notice_cli(confidence: "AnswerConfidenceResult | None") -> str:
        """Wrap the digest and color only its terminal status."""
        level, payload = ScoreDigest.resolve_confidence_payload(confidence)
        if not payload:
            return ""
        color = ORANGE
        if level == "HIGH":
            color = GREEN
        elif level == "MEDIUM":
            color = YELLOW
        status, newline, details = payload.partition("\n")
        return f"\n\n---\n\n**Answer confidence:**\n{color}{status}{RESET}{newline}{details}"
