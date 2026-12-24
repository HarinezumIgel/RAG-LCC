from __future__ import annotations

import io
import re

import pytest
from rich.cells import cell_len
from rich.color import Color
from rich.console import Console
from rich.text import Text

from Grounding.Grounder import Grounder
from Gui.Colors import BRIGHT_CYAN, ORANGE, TURQUOISE, YELLOW
from Gui.RichAnswerRenderer import (
    ANSWER_META_SEPARATOR,
    RichAnswerRenderer,
    format_compliance_checks,
)
from Gui.Symbols import Symbols


def _plain(text: str) -> str:
    return re.sub(r"\033\[[0-9;]*m", "", text)


def _compliance_check(label: str, *, failed: bool = False) -> str:
    icon = "⚠️" if failed else "✅"
    return (
        f"**{label}**\n\n"
        "| | | |\n|---|---|---|\n"
        f"| {icon} **Depth** | 🟢 0 algos passed threshold | vs. required 2 |\n"
        "| ✅ **Breadth** | 🟢 1 algos had a score | vs. required 3 |"
    )


@pytest.mark.parametrize("width", [80, 160])
@pytest.mark.parametrize("failed", [False, True])
def test_source_and_filter_headings_have_one_rendered_blank_line(
    width: int, failed: bool
):
    from types import SimpleNamespace

    from Helpers.Helpers import Helpers

    source = Helpers().build_document_metadata_md(
        [
            SimpleNamespace(
                metadata={"FileName": "doc.pdf", "FilePath": "D:\\docs\\doc.pdf"}
            ),
        ]
    )
    checks = format_compliance_checks(
        _compliance_check("Query compliance check", failed=failed),
        _compliance_check("Answer compliance check"),
    )
    markup = source + "\n\n---\n### Filter chain algo results\n\n" + checks
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=width)).render(markup, width)
    lines = output.getvalue().splitlines()
    for heading, following in (
        ("Grounded docs, sources and metadata", "File/Path"),
        ("Filter chain algo results", "Query compliance check"),
    ):
        index = next(i for i, line in enumerate(lines) if heading in line)
        assert not lines[index + 1].strip()
        assert following in lines[index + 2]


@pytest.mark.parametrize("width", [80, 160])
@pytest.mark.parametrize("with_retriever", [False, True])
@pytest.mark.parametrize("with_note", [False, True])
def test_confidence_has_one_heading_and_one_rendered_blank_line(
    width: int,
    with_retriever: bool,
    with_note: bool,
):
    from markdown_it import MarkdownIt

    from Config.Config import Config
    from Gui.ScoreDigest import ScoreDigest
    from Orchestrator.OrchestratorTypes import RetrieverScoreSummary

    digest = ScoreDigest(Config())
    summary = digest.build_confidence_summary(
        level="HIGH",
        score=0.8,
        c_top=0.1,
        c_mean_top3=0.1,
        c_coverage=0.1,
        c_local=0.1,
        c_fallback_penalty=0,
        top_score=0.8,
        mean_top3=0.8,
        coverage=1,
        local_share=1,
        evidence_chunks=1,
        fallback_triggered=False,
        note="confidence note" if with_note else "",
        retriever_scores=(
            {"Vector": RetrieverScoreSummary(best=0.1, hits=1)}
            if with_retriever
            else None
        ),
    )
    heading = (
        "Retrieval and heuristic confidence:"
        if with_retriever
        else "Heuristic Confidence:"
    )
    assert summary.count(heading) == 1
    if with_retriever:
        assert "Heuristic Confidence:" not in summary
    html = MarkdownIt().enable("table").render(summary)
    assert f"<h3>{heading}</h3>" in html and "<table>" in html and "C_heuristic" in html
    if with_note:
        assert "Note: confidence note" in html

    output = io.StringIO()
    console = Console(
        file=output, width=width, force_terminal=True, color_system="truecolor"
    )
    RichAnswerRenderer(console).render(
        "### Grounded docs, sources and metadata\n\n" + summary,
        width,
        background="\033[48;5;238m",
        foreground="\033[38;5;252m",
    )
    styled_lines = [Text.from_ansi(line) for line in output.getvalue().splitlines()]
    lines = [line.plain for line in styled_lines]
    source = next(
        line
        for line in styled_lines
        if "Grounded docs, sources and metadata" in line.plain
    )
    confidence = next(line for line in styled_lines if heading in line.plain)
    source_style = source.get_style_at_offset(
        console, source.plain.index("Grounded docs, sources and metadata")
    )
    confidence_style = confidence.get_style_at_offset(
        console, confidence.plain.index(heading)
    )
    assert confidence_style.color == source_style.color == Color.from_ansi(5)
    assert confidence_style.bold
    index = next(i for i, line in enumerate(lines) if heading in line)
    assert not lines[index + 1].strip()
    assert (
        "Note: confidence note"
        if with_note
        else "Retriever →" if with_retriever else "Metric"
    ) in lines[index + 2]
    if with_note:
        assert not lines[index + 3].strip()
        assert ("Retriever →" if with_retriever else "Metric") in lines[index + 4]


@pytest.mark.parametrize("width", [80, 160])
def test_passing_compliance_summaries_are_side_by_side(width: int):
    query = _compliance_check("Query compliance check")
    answer = _compliance_check("Answer compliance check")
    combined = format_compliance_checks(query, answer)
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=width)).render(combined, width)
    lines = output.getvalue().splitlines()
    header = next(i for i, line in enumerate(lines) if "Query compliance check" in line)
    assert "Answer compliance check" in lines[header]
    assert "─" in lines[header + 1]
    assert sum(line.count("compliance") for line in lines) == 2
    assert sum(line.count("Depth") for line in lines) == 2
    assert sum(line.count("Breadth") for line in lines) == 2
    assert "…" not in output.getvalue()


@pytest.mark.parametrize("failed_check", ["query", "answer"])
def test_failed_compliance_summaries_remain_stacked(failed_check: str):
    query = _compliance_check("Query compliance check", failed=failed_check == "query")
    answer = _compliance_check(
        "Answer compliance check", failed=failed_check == "answer"
    )
    combined = format_compliance_checks(query, answer)
    assert combined.index("Query compliance check") < combined.index(
        "Answer compliance check"
    )
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=160)).render(combined, 160)
    lines = output.getvalue().splitlines()
    query_header = next(i for i, line in enumerate(lines) if "Query compliance" in line)
    answer_header = next(
        i for i, line in enumerate(lines) if "Answer compliance" in line
    )
    assert query_header < answer_header
    assert "─" in lines[query_header + 1]
    assert "─" in lines[answer_header + 1]
    assert not any(
        "Query compliance" in line and "Answer compliance" in line for line in lines
    )


def test_compliance_layout_preserves_detailed_or_missing_checks():
    query = _compliance_check("Query compliance check")
    answer = _compliance_check("Answer compliance check")
    detailed = query.replace(
        "| | | |", "| Phrase | Score |\n| --- | --- |\n| example | 0.1 |\n\n| | | |"
    )
    combined = format_compliance_checks(detailed, answer)
    assert "| example | 0.1 |" in combined
    assert "| **Query compliance check** | | | **Answer compliance check**" in combined
    assert "| **Query compliance check** | | |" in format_compliance_checks(query, "")
    with_notice = query + "\n✅ **IntentFilter:** score 0"
    assert "✅ **IntentFilter:** score 0" in format_compliance_checks(
        with_notice, answer
    )


@pytest.mark.parametrize("width", [80, 160])
def test_confidence_metrics_render_as_a_terminal_table(width: int):
    from Chat.Chatter import Chatter
    from Chat.ConfidenceEvaluator import ConfidenceEvaluator
    from types import SimpleNamespace

    evaluator = ConfidenceEvaluator()
    session = SimpleNamespace(final_chunks_to_llm=1)
    confidence = evaluator.store_answer_confidence(
        session,
        [SimpleNamespace(metadata={"rerank_score": 0.8})],
        emit=False,
    )
    notice = Chatter._build_answer_confidence_notice_cli(confidence)
    output = io.StringIO()
    console = Console(file=output, width=width, force_terminal=False)
    RichAnswerRenderer(console).render(notice, width)

    text = output.getvalue()
    assert "Metric" in text and "Value" in text and "Meaning" in text
    assert "C_heuristic" in text and "0.84" in text
    assert "selected_chunks" in text
    assert "─" in text


@pytest.mark.parametrize("width", [80, 125, 160, 240])
def test_retriever_scores_render_next_to_confidence_metrics(width: int):
    from types import SimpleNamespace

    from Chat.ConfidenceEvaluator import ConfidenceEvaluator
    from Orchestrator.OrchestratorTypes import (
        FusionSummary,
        RerankerSummary,
        RetrieverScoreSummary,
    )

    session = SimpleNamespace(
        final_chunks_to_llm=1,
        retriever_best_scores={
            "Vector": RetrieverScoreSummary(best=0.123, hits=1),
            "BM25": RetrieverScoreSummary(best=7.5, hits=1),
        },
        retriever_language_scores={
            "Vector": {"en": RetrieverScoreSummary(best=0.123, hits=1)},
            "BM25": {"de": RetrieverScoreSummary(best=7.5, hits=1)},
        },
        fusion_summary=FusionSummary("RRF", 120, 100, 0.0482),
        reranker_summary=RerankerSummary(100, 1.8, 1.25),
        reranker_requested=True,
    )
    result = ConfidenceEvaluator().store_answer_confidence(
        session,
        [SimpleNamespace(metadata={"rerank_score": 0.8})],
        emit=False,
    )
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=width)).render(result.summary, width)

    text = output.getvalue()
    assert (
        "Retriever →" in text
        and "Lang" in text
        and "Fusion →" in text
        and "Reranker →" in text
    )
    assert any(
        "Vector" in line and "0.123" in line and "RRF" in line
        for line in text.splitlines()
    )
    assert any(
        "BM25" in line and "7.500" in line and "120" in line
        for line in text.splitlines()
    )
    assert "C_heuristic" in text and "1.800" in text and "1.250" in text
    lines = text.splitlines()
    meaning_column = next(line.index("Meaning") for line in lines if "Meaning" in line)
    first_metric = next(i for i, line in enumerate(lines) if "C_heuristic" in line)
    next_metric = next(i for i, line in enumerate(lines) if "C_top_score" in line)
    meaning = " ".join(
        line[meaning_column:].strip() for line in lines[first_metric:next_metric]
    )
    assert meaning == "uncalibrated retrieval heuristic in [0,1], not a probability."
    if width >= 160:
        assert any(
            "Vector" in line and "C_heuristic" in line for line in text.splitlines()
        )
    assert "Meaning" in text
    assert "selected_chunks" in text
    assert "…" not in text


@pytest.mark.parametrize("width", [80, 160])
def test_retrieval_language_column_is_narrow_without_losing_long_codes(width: int):
    from types import SimpleNamespace

    from Chat.ConfidenceEvaluator import ConfidenceEvaluator
    from Orchestrator.OrchestratorTypes import RetrieverScoreSummary

    session = SimpleNamespace(
        final_chunks_to_llm=1,
        retriever_language_scores={
            "Vector": {"zh-Hant": RetrieverScoreSummary(best=0.1, hits=1)},
            "Web": {"unknown": RetrieverScoreSummary(best=1.0, hits=1)},
        },
    )
    result = ConfidenceEvaluator().store_answer_confidence(session, [], emit=False)
    assert "| Vector | zh-Hant |" in result.summary
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=width)).render(result.summary, width)
    lines = output.getvalue().splitlines()
    header = next(line for line in lines if "Retriever →" in line and "Lang" in line)
    start, end = header.index("Lang"), header.index("Hits")
    assert end - start <= 6
    vector_index = next(i for i, line in enumerate(lines) if "Vector" in line)
    language = "".join(
        line[start:end].strip() for line in lines[vector_index : vector_index + 2]
    )
    assert language == "zh-Hant"
    assert any("Lang: ? = unknown language." in line for line in lines)


@pytest.mark.parametrize("width", [60, 80, 125, 160, 240])
@pytest.mark.parametrize("with_retriever", [False, True])
def test_quality_tables_render_and_align_at_terminal_widths(
    width: int, with_retriever: bool
):
    from types import SimpleNamespace

    from Chat.ConfidenceEvaluator import ConfidenceEvaluator
    from Helpers.QualityDimensionEvaluator import QualityDimensionEvaluator
    from Orchestrator.OrchestratorTypes import RetrieverScoreSummary

    session = SimpleNamespace(final_chunks_to_llm=1)
    if with_retriever:
        session.retriever_best_scores = {
            "Vector": RetrieverScoreSummary(best=0.2, hits=1)
        }
    evaluator = ConfidenceEvaluator()
    result = evaluator.store_answer_confidence(
        session,
        [SimpleNamespace(metadata={"rerank_score": 0.8})],
        emit=False,
    )
    result.judge_model = "judge-model"
    evaluator.add_quality_dimensions(
        result,
        {
            "evidence_relevance": {"heuristic": 0.74},
            "retrieval_coverage": {"heuristic": 1.0},
            "evidence_availability": {"heuristic": 0.79},
            "internal_consistency": {"llm": 1.0},
        },
    )
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=width)).render(result.summary, width)
    text = output.getvalue()
    lines = text.splitlines()
    assert "0.74" in text and "1.00" in text and "0.79" in text
    assert "not assessed" in text and "judge-model" in text
    assert "Subjective ratings, not probabilities." in text
    assert "…" not in text

    heuristic_start = next(
        i for i, line in enumerate(lines) if "Heuristic metric" in line
    )
    judge_start = next(
        i for i, line in enumerate(lines) if "Judge: judge-model" in line
    )
    if width >= 80:
        assert "(no answer quality verification)" in lines[heuristic_start + 1]
    else:
        assert "(no answer quality" in lines[heuristic_start + 1]
        assert "verification)" in lines[heuristic_start + 2]
    assert "(answer text only)" in lines[judge_start + 1]
    meanings: list[str]
    if width >= 150:
        assert heuristic_start == judge_start
        assert any(
            "Evidence relevance" in line and "Internal consistency" in line
            for line in lines
        )
        judge_column = lines[judge_start].index("Judge:")
        header_index = next(
            i
            for i in range(heuristic_start, len(lines))
            if lines[i].count("Meaning") == 2
        )
        first_meaning = lines[header_index].index("Meaning")
        second_meaning = lines[header_index].index("Meaning", judge_column)
        end = next(
            i for i in range(header_index + 2, len(lines)) if not lines[i].strip()
        )
        meanings = [
            " ".join(
                " ".join(line[first_meaning:judge_column].split())
                for line in lines[header_index + 2 : end]
            ),
            " ".join(
                " ".join(line[second_meaning:].split())
                for line in lines[header_index + 2 : end]
            ),
        ]
    else:
        assert heuristic_start < judge_start
        meanings = []
        for start in (heuristic_start, judge_start):
            header_index = next(
                i
                for i in range(start, len(lines))
                if "Value" in lines[i] and "Meaning" in lines[i]
            )
            meaning_column = lines[header_index].index("Meaning")
            end = next(
                i for i in range(header_index + 2, len(lines)) if not lines[i].strip()
            )
            meanings.append(
                " ".join(
                    " ".join(line[meaning_column:].split())
                    for line in lines[header_index + 2 : end]
                )
            )
    for meaning, metrics in zip(
        meanings,
        (
            QualityDimensionEvaluator.HEURISTIC_METRICS,
            QualityDimensionEvaluator.JUDGE_METRICS,
        ),
    ):
        meaning = " ".join(meaning.split())
        for _, explanation in metrics.values():
            assert explanation in meaning


@pytest.mark.parametrize("width", [60, 160])
@pytest.mark.parametrize("scorer", ["heuristic", "llm"])
def test_single_quality_table_has_two_line_header(width: int, scorer: str):
    from types import SimpleNamespace

    from Chat.ConfidenceEvaluator import ConfidenceEvaluator

    evaluator = ConfidenceEvaluator()
    result = evaluator.store_answer_confidence(
        SimpleNamespace(final_chunks_to_llm=1),
        [],
        emit=False,
    )
    result.judge_model = "judge-model"
    key = "evidence_relevance" if scorer == "heuristic" else "internal_consistency"
    evaluator.add_quality_dimensions(result, {key: {scorer: 0.0}})
    output = io.StringIO()
    RichAnswerRenderer(Console(file=output, width=width)).render(result.summary, width)
    lines = output.getvalue().splitlines()
    heading, subtitle = (
        ("Heuristic metric", "(no answer quality verification)")
        if scorer == "heuristic"
        else ("Judge: judge-model", "(answer text only)")
    )
    start = next(i for i, line in enumerate(lines) if heading in line)
    if scorer == "heuristic" and width < 80:
        assert "(no answer quality" in lines[start + 1]
        assert "verification)" in lines[start + 2]
    else:
        assert subtitle in lines[start + 1]
    assert "not assessed" in output.getvalue()


@pytest.mark.parametrize("background", ["", "\033[48;5;238m"])
def test_query_notice_is_compact_colored_and_does_not_color_the_answer(background: str):
    from Chat.Chatter import Chatter
    from Chat.Query.KeywordActionSplitter import KeywordActionSplit
    from Globals.Session import Session

    session = Session()
    session.query = "Do they eat meat?"
    session.history_rewrite_output_query = session.final_retrieval_query = (
        "Do cats and fish eat meat?"
    )
    session.retrieval_queries_used = [
        session.final_retrieval_query,
        "cats fish meat diet",
        "Katzen Fische Fleisch",
    ]
    session.keyword_action_split = KeywordActionSplit(
        retrieval_queries=[session.final_retrieval_query],
        subject_query=session.final_retrieval_query,
        action_part="Create a table.",
        answer_instruction="Using only the retrieved context, create a table.",
        entities=[],
        key_words=[],
    )
    session.resolved_subject_query = session.final_retrieval_query
    rendered_query = (
        "Complete user request:\nDo they eat meat?\n\n"
        "Self-contained answer instruction:\nCreate a table.\n\n"
        "Resolved information subject:\nDo cats and fish eat meat?"
    )
    notice = Chatter._build_query_notice(
        object.__new__(Chatter),
        session,
        session.query,
        rendered_query=rendered_query,
    )
    assert "\033" not in notice
    output = io.StringIO()
    console = Console(
        file=output,
        width=120,
        force_terminal=True,
        color_system="truecolor",
    )
    foreground = "\033[38;2;220;220;220m" if background else ""

    RichAnswerRenderer(console).render(
        notice + "Answer body.",
        120,
        background=background,
        foreground=foreground,
    )

    lines = output.getvalue().splitlines()
    expected_colors = [
        ("Original query:", Color.from_rgb(64, 224, 208)),
        ("Rewritten query:", Color.from_rgb(64, 224, 208)),
        ("Expanded / alternate", Color.from_ansi(252)),
        ("cats fish meat diet", Color.from_ansi(252)),
        ("Katzen Fische Fleisch", Color.from_ansi(252)),
        ("Action:", Color.from_ansi(14)),
        ("Answer body.", Color.from_rgb(220, 220, 220) if background else None),
    ]
    notice_rows: list[int] = []
    for label, expected_color in expected_colors:
        index = next(i for i, line in enumerate(lines) if label in _plain(line))
        decoded = Text.from_ansi(lines[index])
        style = decoded.get_style_at_offset(console, decoded.plain.index(label))
        assert style.color == expected_color
        if label in {"Original query:", "Rewritten query:"}:
            assert style.bold
        if label != "Answer body.":
            notice_rows.append(index)
    assert notice_rows == sorted(notice_rows)
    assert notice_rows[2] > notice_rows[1] + 1
    assert notice_rows[5] > notice_rows[4] + 1
    plain_output = _plain(output.getvalue())
    assert "```" not in plain_output
    assert "Complete user request:" not in plain_output
    assert (
        plain_output.index("Self-contained answer instruction:")
        < plain_output.index(
            "Requested operation to execute on the retrieved evidence:"
        )
        < plain_output.index("Resolved information subject:")
    )
    for label, icon in (
        ("Expanded / alternate", Symbols.sym_icon("RETRIEVAL")),
        ("Action:", Symbols.sym_icon("ACTION")),
        ("Self-contained answer instruction:", Symbols.sym_icon("INSTRUCTION")),
        ("Requested operation to execute", Symbols.sym_icon("OPERATION")),
        ("Resolved information subject:", Symbols.sym_icon("SUBJECT")),
    ):
        line = next(_plain(line) for line in lines if label in _plain(line))
        assert line.lstrip().startswith(icon)


@pytest.mark.parametrize("partial", [False, True])
def test_unverified_answer_label_colour_in_cli(partial: bool):
    output = io.StringIO()
    renderer = RichAnswerRenderer(
        Console(file=output, width=100, force_terminal=True, color_system="truecolor")
    )
    renderer.render(
        Grounder.unverified_answer_notice(cli=True, partial=partial)
        + "Generated prose.",
        100,
        foreground="\033[38;2;220;220;220m",
    )
    rendered = output.getvalue()
    expected_label = (
        "Answer not completely verified." if partial else "Answer not verified."
    )
    label_line = next(line for line in rendered.splitlines() if expected_label in line)
    assert (ORANGE if partial else TURQUOISE)[2:-1] in label_line
    icon = Symbols.sym_icon("WARNING" if partial else "EXCLAMATION")
    assert icon.replace("\ufe0f", "").strip() in _plain(label_line)
    assert "Generated prose." in _plain(rendered)


@pytest.mark.parametrize("terminal_emoji", [False, True])
def test_partial_warning_preserves_emoji_presentation_for_openwebui(
    monkeypatch: pytest.MonkeyPatch,
    terminal_emoji: bool,
) -> None:
    monkeypatch.setattr(
        Symbols,
        "sym_icon",
        lambda _name: "\u26a0\ufe0f " if terminal_emoji else "\u26a0 ",
    )

    notice = Grounder.unverified_answer_notice(partial=True)
    assert notice.startswith("\u26a0\ufe0f **Answer not completely verified.**")
    cli_notice = Grounder.unverified_answer_notice(partial=True, cli=True)
    assert cli_notice.startswith(ORANGE + "\u26a0 **Answer not completely verified.**")
    assert "\ufe0f" not in cli_notice


def test_rich_renderer_displays_markdown_table_list_and_mermaid_source():
    output = io.StringIO()
    renderer = RichAnswerRenderer(
        Console(file=output, width=100, force_terminal=True, color_system="standard")
    )
    answer = (
        "## Results\n\n"
        "| Animal | Habitat |\n| --- | --- |\n| Hedgehogs | gardens |\n\n"
        "- Small mammals\n"
        "  - Hedgehogs\n\n"
        "```mermaid\n"
        "flowchart LR\n"
        "  A[Hedgehogs] --> B[Gardens]\n"
        "```"
    )

    renderer.render(answer, 100, prefix="> ")

    rendered = _plain(output.getvalue())
    assert "Results" in rendered
    assert "Animal" in rendered and "Habitat" in rendered
    assert "Hedgehogs" in rendered and "gardens" in rendered
    assert rendered.count("•") >= 2
    assert "flowchart LR" in rendered
    assert "A[Hedgehogs] --> B[Gardens]" in rendered


def test_terminal_answer_is_bright_cyan_with_configured_background():
    from Chat.Chatter import Chatter
    from Config.Config import Config
    from unittest.mock import MagicMock

    output = io.StringIO()
    console = Console(file=output, width=80, force_terminal=True, color_system="256")
    chatter = object.__new__(Chatter)
    chatter.cfg = MagicMock(spec=Config)
    chatter.cfg.get.return_value = {"bg": "ANSWER_BG", "fg": "ANSWER_FG"}
    chatter.answer_renderer = RichAnswerRenderer(console)
    Chatter.print_llm_answer(chatter, "Answer text.", 80, color=BRIGHT_CYAN)
    line = next(
        line for line in output.getvalue().splitlines() if "Answer text." in line
    )
    text = Text.from_ansi(line)
    style = text.get_style_at_offset(console, text.plain.index("Answer text."))
    assert style.color == Color.from_ansi(14)
    assert style.bgcolor == Color.from_ansi(238)


def test_terminal_sections_keep_first_icon_and_use_blank_separators():
    from Chat.Chatter import Chatter
    from Config.Config import Config
    from unittest.mock import MagicMock

    output = io.StringIO()
    console = Console(
        file=output, width=60, force_terminal=True, color_system="truecolor"
    )
    chatter = object.__new__(Chatter)
    chatter.cfg = MagicMock(spec=Config)
    chatter.cfg.get.return_value = {"bg": "ANSWER_BG", "fg": "ANSWER_FG"}
    chatter.answer_renderer = RichAnswerRenderer(console)
    Chatter.print_llm_answer(chatter, "Query details", 40)
    Chatter.print_llm_answer(chatter, "Answer", 40, section_separator=True)
    Chatter.print_llm_answer(chatter, "Confidence", 40, section_separator=True)

    lines = [Text.from_ansi(line) for line in output.getvalue().splitlines()]
    assert sum(Symbols.sym_icon("CHAT").strip() in line.plain for line in lines) == 1
    for label in ("Answer", "Confidence"):
        index = next(i for i, line in enumerate(lines) if label in line.plain)
        assert not lines[index - 1].plain.strip()
        assert lines[index - 2].plain.strip()
    assert "\033[48;2;198;168;137m" not in output.getvalue()


@pytest.mark.parametrize("width", [80, 160])
@pytest.mark.parametrize(
    "notice",
    [
        "📚 **Local-only search** — web search is off; only local sources are searched.",
        "🚫 **Web search unavailable** — disabled by the administrator.",
    ],
)
def test_terminal_answer_notice_and_topics_have_single_blank_lines(
    width: int, notice: str
):
    from Chat.Chatter import Chatter
    from Config.Config import Config
    from unittest.mock import MagicMock

    output = io.StringIO()
    console = Console(
        file=output, width=width, force_terminal=True, color_system="truecolor"
    )
    chatter = object.__new__(Chatter)
    chatter.cfg = MagicMock(spec=Config)
    chatter.cfg.get.return_value = {"bg": "ANSWER_BG", "fg": "ANSWER_FG"}
    chatter.answer_renderer = RichAnswerRenderer(console)
    chatter.print_llm_answer("Query details", width)
    chatter.print_llm_answer(
        "**Answer:**\n\n" + notice + "\n\n---\n\nAnswer body.",
        width,
        section_separator=True,
    )
    chatter.print_llm_answer(
        "\n\n---\n### Grounded docs, sources and metadata\n\n"
        "| File/Path | Metadata |\n| --- | --- |\n| Source: doc.pdf | Author: A |",
        width,
        section_separator=True,
    )
    chatter.print_llm_answer(
        "\n\n---\n### Filter chain algo results\n\n"
        + format_compliance_checks(
            _compliance_check("Query compliance check"),
            _compliance_check("Answer compliance check"),
        ),
        width,
        section_separator=True,
    )
    chatter.print_llm_answer(
        "\n\n---\n\n**Answer confidence:**\n\nHIGH",
        width,
        section_separator=True,
    )

    rendered = _plain(output.getvalue())
    lines = rendered.splitlines()
    answer_index = next(i for i, line in enumerate(lines) if "Answer:" in line)
    assert notice.split("**")[1] in lines[answer_index]
    assert not lines[answer_index - 1].strip()
    assert "Query details" in lines[answer_index - 2]
    for heading in (
        "Grounded docs, sources and metadata",
        "Filter chain algo results",
        "Answer confidence:",
    ):
        index = next(i for i, line in enumerate(lines) if heading in line)
        assert not lines[index - 1].strip()
        assert lines[index - 2].strip()
    assert "\033[48;2;198;168;137m" not in output.getvalue()


@pytest.mark.parametrize(
    "body",
    [
        "| Animal | Mammal |\n| --- | --- |\n| Cat | Yes |",
        "```mermaid\nflowchart LR\nA --> B\n```",
    ],
)
def test_terminal_topic_separator_follows_answer_table_or_code_with_one_blank_line(
    body: str,
):
    output = io.StringIO()
    renderer = RichAnswerRenderer(Console(file=output, width=80))
    renderer.render(body, 80)
    renderer.render("Grounded docs, sources and metadata", 80, section_separator=True)
    lines = output.getvalue().splitlines()
    index = next(
        i
        for i, line in enumerate(lines)
        if "Grounded docs, sources and metadata" in line
    )
    assert not lines[index - 1].strip()
    assert lines[index - 2].strip()


def test_original_query_is_separated_from_answer(monkeypatch: pytest.MonkeyPatch):
    import sys

    output = io.StringIO()
    monkeypatch.setattr(sys, "stdout", output)
    renderer = RichAnswerRenderer(Console(file=output, width=80))
    renderer.render("**Answer:** text", 80, original_query="animals")
    lines = _plain(output.getvalue()).splitlines()
    assert "Original query: animals" in lines[0]
    assert not lines[1].strip()
    assert "Answer: text" in lines[2]


def test_terminal_keeps_horizontal_rules_in_generated_answer():
    from Chat.Chatter import Chatter
    from Config.Config import Config
    from unittest.mock import MagicMock

    output = io.StringIO()
    chatter = object.__new__(Chatter)
    chatter.cfg = MagicMock(spec=Config)
    chatter.cfg.get.return_value = {}
    chatter.answer_renderer = RichAnswerRenderer(Console(file=output, width=80))
    chatter.print_llm_answer("**Answer:**\n\nFirst.\n\n---\n\nSecond.", 80)
    assert re.search(r"[-─]{10,}", output.getvalue())


@pytest.mark.parametrize("marked", [False, True])
@pytest.mark.parametrize("table", [False, True])
def test_grounding_preserves_table_cells_and_separate_bullets(
    marked: bool, table: bool
):
    from Config.Config import Config
    from Grounding.Grounder import Grounder

    evidence = [
        "Cats have lived alongside humans for thousands of years.",
        "Dogs need training, exercise, and responsible ownership.",
        "Hedgehogs are small nocturnal mammals with distinctive coats of spines.",
    ]
    animals = ["Cats", "Dogs", "Hedgehogs"]
    if table:
        answer = "| Animal | Mammal Status | Evidence Phrase |\n| --- | --- | --- |\n"
        answer += "\n".join(
            f'| {animal} | Yes | "{quote}" |'
            for animal, quote in zip(animals, evidence)
        )
    else:
        answer = "\n".join(
            f'- **{animal}** - Mammal: Yes - Evidence: "{quote}"'
            for animal, quote in zip(animals, evidence)
        )

    output = io.StringIO()
    console = Console(file=output, width=120, force_terminal=True, color_system="256")
    display = (
        Grounder(cfg=Config()).ground_answer_cli(
            answer,
            [evidence[0], evidence[2]],
            ansi_codes="48;5;214",
        )
        if marked
        else answer
    )
    assert _plain(display) == answer
    RichAnswerRenderer(console).render(display, 120, background="\033[48;5;238m")

    rendered = _plain(output.getvalue())
    if not table:
        assert rendered.count("•") == len(animals)
    for animal, quote in zip(animals, evidence):
        assert " ".join(quote.split()) in " ".join(rendered.split())
        line = next(line for line in rendered.splitlines() if quote in line)
        assert re.search(rf"\b{animal}\b\s+(?:-\s+Mammal:\s+)?Yes\b", line)
    if marked:
        assert "48;5;214" in output.getvalue()


@pytest.mark.parametrize("background", ["", "\033[48;5;238m"])
def test_rich_renderer_preserves_grounding_ansi_marks_across_color_systems(
    background: str,
):
    for color_system in ("standard", "256", "truecolor", "standard", "256"):
        output = io.StringIO()
        console = Console(
            file=output,
            width=80,
            force_terminal=True,
            color_system=color_system,
        )
        renderer = RichAnswerRenderer(console)

        renderer.render(
            "\033[48;5;214mSupported claim.\033[0m",
            80,
            background=background,
        )

        decoded = Text.from_ansi(output.getvalue().splitlines()[0])
        offset = decoded.plain.index("Supported claim.")
        expected = Color.from_ansi(11 if color_system == "standard" else 214)
        for index in range(offset, offset + len("Supported claim.")):
            assert (
                decoded.get_style_at_offset(
                    console,
                    index,
                ).bgcolor
                == expected
            )


def test_rich_renderer_background_spans_every_output_line():
    output = io.StringIO()
    renderer = RichAnswerRenderer(
        Console(file=output, width=60, force_terminal=True, color_system="truecolor")
    )
    answer = (
        "## Answer\n\n"
        "Fish are aquatic.\n\n"
        "| A | B |\n| - | - |\n| x | y |\n\n"
        "Closing sentence."
    )

    renderer.render(answer, 60, background="\033[48;2;45;45;45m")

    bg = "48;2;45;45;45"
    lines = [line for line in output.getvalue().splitlines() if line]
    assert len(lines) > 5
    # Every line — including blank spacer lines and the area next to the
    # table — must carry the answer background so the block is continuous.
    assert all(bg in line for line in lines)


@pytest.mark.parametrize("width", [30, 80])
@pytest.mark.parametrize("background", ["", "\033[48;5;238m"])
@pytest.mark.parametrize("grounded", [False, True])
def test_inline_command_inherits_background_without_breaking_padding(
    width: int,
    background: str,
    grounded: bool,
):
    from Grounding.Grounder import Grounder

    output = io.StringIO()
    console = Console(file=output, width=width, force_terminal=True, color_system="256")
    answer = Grounder.no_evidence_message()
    if grounded:
        answer = "\033[48;5;214m" + answer + "\033[0m"
    answer += "\n\nFollowing paragraph."

    RichAnswerRenderer(console).render(answer, width, background=background)

    lines = output.getvalue().splitlines()
    expected_background = Color.from_ansi(238) if background else None
    expected_command_background = (
        Color.from_ansi(214) if grounded else expected_background
    )
    command_line = next(line for line in lines if "new:" in _plain(line))
    decoded = Text.from_ansi(command_line)
    start = decoded.plain.index("new:")
    for offset in range(start, start + len("new:")):
        style = decoded.get_style_at_offset(console, offset)
        assert style.bgcolor == expected_command_background
        assert style.bold
    assert "`" not in decoded.plain
    assert "\033" not in decoded.plain
    for line in lines:
        decoded = Text.from_ansi(line)
        assert cell_len(decoded.plain) <= width
        if background:
            assert cell_len(decoded.plain) == width
            assert decoded.get_style_at_offset(console, width - 1).bgcolor == (
                expected_background
            )
        if "Following" in decoded.plain:
            assert (
                decoded.get_style_at_offset(
                    console, decoded.plain.index("Following")
                ).bgcolor
                == expected_background
            )
    # Answer rendering must not alter styles used by other console output.
    assert console.get_style("markdown.code").bgcolor == Color.parse("black")


def test_rich_renderer_wraps_at_configured_width_and_fills_terminal_width():
    output = io.StringIO()
    renderer = RichAnswerRenderer(
        Console(file=output, width=60, force_terminal=True, color_system="truecolor")
    )
    answer = "word " * 40

    renderer.render(answer, 30, background="\033[48;2;45;45;45m")

    lines = [line for line in output.getvalue().splitlines() if line]
    plain_lines = [_plain(line) for line in lines]
    assert lines
    assert all(len(line) == 60 for line in plain_lines)
    assert max(len(line.strip()) for line in plain_lines) <= 30


def test_rich_renderer_repairs_grounding_reset_holes_in_background():
    output = io.StringIO()
    renderer = RichAnswerRenderer(
        Console(file=output, width=60, force_terminal=True, color_system="truecolor")
    )
    answer = (
        "```mermaid\nflowchart LR\n"
        "  \033[48;5;214mA[Hedgehogs] --> B[Gardens]\033[0m\n"
        "```"
    )

    renderer.render(answer, 60, background="\033[48;2;45;45;45m")

    # The grounding reset must be followed by the block background again so
    # the rest of the line (padding) is not left unstyled (ragged edge).
    assert "\033[0m\033[48;2;45;45;45m" in output.getvalue()
    assert "\033[48;5;214m" in output.getvalue()


def test_rich_renderer_gives_answer_body_a_distinct_background():
    output = io.StringIO()
    renderer = RichAnswerRenderer(
        Console(file=output, width=60, force_terminal=True, color_system="truecolor")
    )
    answer = (
        "The grounded answer body."
        + ANSWER_META_SEPARATOR
        + "**Answer confidence:** LOW"
    )

    renderer.render(
        answer,
        60,
        background="\033[48;2;45;45;45m",
        body_background="\033[48;2;32;42;60m",
    )

    rendered = output.getvalue()
    body_line = next(line for line in rendered.splitlines() if "body" in line)
    meta_line = next(line for line in rendered.splitlines() if "confidence" in line)
    assert "48;2;32;42;60" in body_line  # body gets the distinct background
    assert "48;2;45;45;45" in meta_line  # metadata keeps the standard one
    assert "48;2;32;42;60" not in meta_line
    assert "answer-meta" not in rendered  # the separator itself is invisible


@pytest.mark.parametrize("terminal_width", [30, 60, 100])
def test_grounded_mermaid_fills_every_terminal_cell(terminal_width: int):
    output = io.StringIO()
    console = Console(
        file=output, width=100, force_terminal=True, color_system="truecolor"
    )
    renderer = RichAnswerRenderer(console)
    claims = [
        "    Lions -->|Mammals| Yes",
        "    Hedgehogs -->|Mammals| Yes",
        "    Elephants -->|Mammals| Yes",
    ]
    answer = (
        "```mermaid\nflowchart LR\n"
        + "\n".join(f"\033[48;5;214m{claim}\033[0m" for claim in claims)
        + "\n```"
        + ANSWER_META_SEPARATOR
        + "**Answer confidence:** HIGH"
    )

    renderer.render(
        answer,
        terminal_width,
        background="\033[48;2;45;45;45m",
        body_background="\033[48;2;32;42;60m",
    )

    lines = output.getvalue().splitlines()
    assert not _plain(lines[-2]).strip()
    body_lines = lines[:-2]
    assert all(len(_plain(line)) == 100 for line in lines)
    for line in body_lines:
        decoded = Text.from_ansi(line)
        for offset in range(len(decoded)):
            assert decoded.get_style_at_offset(console, offset).bgcolor in (
                Color.from_rgb(32, 42, 60),
                Color.from_ansi(214),
            )
    visible = "".join("".join(_plain(line) for line in body_lines).split())
    for claim in claims:
        assert "".join(claim.split()) in visible
    assert "\033[48;5;214m" in output.getvalue()


@pytest.mark.parametrize("width", [80, 300])
@pytest.mark.parametrize(
    ("level", "status_color"),
    [
        ("HIGH", Color.from_ansi(2)),
        ("MEDIUM", Color.from_ansi(3)),
        ("LOW", Color.from_rgb(255, 165, 0)),
    ],
)
def test_confidence_colors_only_status_and_preserves_normal_details(
    width: int,
    level: str,
    status_color: Color,
):
    from Chat.Chatter import Chatter
    from Chat.ConfidenceEvaluator import AnswerConfidenceResult

    output = io.StringIO()
    console = Console(
        file=output, width=width, force_terminal=True, color_system="truecolor"
    )
    notice = Chatter._build_answer_confidence_notice_cli(
        AnswerConfidenceResult(
            level=level,
            score=0.62,
            components={},
            summary=(
                f"{level}\n\nHeuristic Confidence:\n\n"
                "- C_final=0.62: final confidence in [0,1] after penalties.\n\n"
                "Subjective ratings, not probabilities. The judge sees neither "
                "the question nor source evidence and may share the generator's "
                "blind spots. Accuracy, answer completeness, reasoning validity, "
                "and citation support: not assessed."
            ),
        )
    )

    RichAnswerRenderer(console).render(
        "Answer body." + ANSWER_META_SEPARATOR + notice,
        width,
        background="\033[48;2;45;45;45m",
        foreground="\033[38;2;220;220;220m",
        body_background="\033[48;2;32;42;60m",
    )

    lines = output.getvalue().splitlines()
    assert all(cell_len(_plain(line)) == width for line in lines)
    expected_colors = {
        level: status_color,
        "Heuristic": Color.from_rgb(220, 220, 220),
        "C_final": Color.from_rgb(220, 220, 220),
        "Subjective": Color.from_rgb(220, 220, 220),
    }
    seen: set[str] = set()
    for line in lines[1:]:
        decoded = Text.from_ansi(line)
        for offset in range(len(decoded)):
            assert decoded.get_style_at_offset(
                console, offset
            ).bgcolor == Color.from_rgb(45, 45, 45)
        for word, expected_color in expected_colors.items():
            if word in decoded.plain:
                seen.add(word)
                offset = decoded.plain.index(word)
                assert (
                    decoded.get_style_at_offset(console, offset).color == expected_color
                )
    assert seen == set(expected_colors)


@pytest.mark.parametrize(
    "markup",
    [
        "Supported **claim**.",
        "## Supported claim",
        "- Supported claim",
        "| Claim |\n| --- |\n| Supported claim |",
    ],
)
def test_grounded_markdown_fills_terminal_and_retains_highlights(markup: str):
    output = io.StringIO()
    console = Console(
        file=output, width=80, force_terminal=True, color_system="truecolor"
    )
    marked = markup.replace("Supported", "\033[48;5;214mSupported")
    marked = marked.replace("claim", "claim\033[0m")

    RichAnswerRenderer(console).render(marked, 80, background="\033[48;2;45;45;45m")

    lines = output.getvalue().splitlines()
    assert all(cell_len(_plain(line)) == 80 for line in lines)
    supported = next(line for line in lines if "Supported" in line)
    decoded = Text.from_ansi(supported)
    for word in ("Supported", "claim"):
        offset = decoded.plain.index(word)
        assert decoded.get_style_at_offset(console, offset).bgcolor == Color.from_ansi(
            214
        )
    offset = decoded.plain.index("claim")
    if "**claim**" in markup:
        assert decoded.get_style_at_offset(console, offset).bold
    for line in lines:
        decoded = Text.from_ansi(line)
        assert all(
            decoded.get_style_at_offset(console, offset).bgcolor is not None
            for offset in range(len(decoded))
        )
