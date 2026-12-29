"""Tests for the optional, turn-scoped execution overview."""

from dataclasses import replace
from os import terminal_size
import re
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest

from Orchestrator.FlowVisionalizer import FlowVisionalizer
from Orchestrator.OrchestratorTypes import OrchestrationFlowProfile
from Globals.Session import Session
from Gui.PrettyWriter import PrettyWriter


def profile() -> OrchestrationFlowProfile:
    return OrchestrationFlowProfile(
        name="TEST",
        main_retrieval_query_source="ORIGINAL_QUERY",
        secondary_guardrail_query_source="ORIGINAL_QUERY",
        enable_guardrail_leg=True,
        enable_original_language_vector_leg=True,
        enable_indexed_query_shaping=True,
        enable_indexed_query_translation=True,
        enable_indexed_query_wordnet_expansion=True,
        enable_vector_alternate_queries=True,
        enable_query_rewrite=True,
        enable_pronoun_substitution=True,
        enable_vector_retriever=True,
        enable_bm25_retriever=True,
        enable_graph_retriever=True,
        enable_regex_retriever=True,
        enable_rerank=True,
        enable_low_score_fallback=True,
        enable_low_recall_rescue=True,
        enable_grounding=True,
        enable_hyde_retriever=True,
    )


def session(*, level: int = 3000, mode: str = "le", enabled: bool = True) -> Session:
    current = Session()
    current.flow_visualizer = enabled
    current.debug_level = level
    current.debug_mode = mode
    current.mark_text = True
    return current


@pytest.fixture(autouse=True)
def ignore_test_window(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep layouts independent of the window that runs the tests."""

    def size(fallback: tuple[int, int] = (80, 24)) -> terminal_size:
        return terminal_size(fallback)

    monkeypatch.setattr("shutil.get_terminal_size", size)


def wide_writer() -> Mock:
    """Record chart lines and live markers together, in a window wide enough for all."""
    writer = Mock(terminal_line_size=300)
    writer.write_plain = writer.write
    return writer


def lines(writer: Mock) -> list[str]:
    return [call.args[2] for call in writer.write.call_args_list if len(call.args) >= 3]


def test_chart_compacts_repeated_controls_without_losing_additions() -> None:
    current, writer = session(), wide_writer()
    current.hyde_weight = 0.8
    current.retriever_k = 60
    with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
    chart = lines(writer)

    def control(marker: str, variant: str = "") -> str:
        label = f"[{marker}]" + (f" * {variant} " if variant else " ")
        text = next(
            line.rsplit(" | ", 1)[1]
            for line in chart
            if label in line and " | " in line
        )
        return re.sub(
            r"  +", "  ", re.sub(r" \+ +", " + ", text)
        )  # without column padding

    assert (
        control("F20", "main")
        == "indexed_wordnet=true  per_language_indexed_query=true"
    )
    assert control("F20", "secondary") == "= F20/main + secondary_query=true"
    assert control("F20", "alternate") == (
        "= F20/main + keyword_action_splitter=false  indexed_queries_alternatives=true"
    )
    assert control("F30") == "hyde=true  hyde_weight=0.8"
    assert next(line for line in chart if "[F31] primary" in line).endswith(
        "| = F30 + fetch_k=60"
    )
    assert control("F31", "translated") == (
        "= F30 + fetch_k=60  indexed_translate=true  per_language_indexed_query=true"
    )
    assert control("F23", "secondary") == (
        "= F23/main + secondary_query=true  secondary_guardrail_query_source=ORIGINAL_QUERY"
    )
    assert control("F52") == "grounding=true  mark_text=true"
    assert control("F54") == "= F52"
    assert control("F01") == "–"


def test_flow_command_shows_effective_chart_even_when_visualizer_is_disabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from Chat.Chatter import Chatter
    from Chat.RAGChatImpl import RAGChatImpl
    from Config.Config import Config
    from Orchestrator.OrchestratorOverrides import OrchestratorOverrides

    current = session(level=0, enabled=False)
    current.query = "flow:"
    current.orchestrator_flow = "NATIVE_ALL"
    current.vector_weight = 0
    writer = wide_writer()
    host = SimpleNamespace(cfg=Config())
    overrides = OrchestratorOverrides(host)
    rag = Mock(
        spec=RAGChatImpl,
        orchestrator=SimpleNamespace(orchestratorOverrides=overrides),
        parse_chat_command=RAGChatImpl.parse_chat_command,
        retrieve=Mock(),
    )
    chatter = object.__new__(Chatter)
    chatter.rag = rag
    chatter.pretty = writer
    monkeypatch.setattr(
        Chatter, "_run_flow", Mock(side_effect=AssertionError("query executed"))
    )

    before = vars(current).copy()
    assert before["_flow_visualizer"] is None
    assert chatter.run(current) == (True, None)
    chart = lines(writer)
    assert any("Flow NATIVE_ALL:" in line for line in chart)
    assert any("[F22]" in line and "retriever weight is zero" in line for line in chart)
    assert any("[F50]" in line for line in chart)
    assert vars(current) == before
    rag.retrieve.assert_not_called()

    current.is_service = True
    chunks: list[str] = []
    success, answer = chatter.run(current, apiChunkHandler=chunks.append)
    assert success and answer is not None
    assert answer.startswith("```text\nFlow NATIVE_ALL:")
    assert "[F50]" in answer
    assert chunks == [answer]


def test_flow_command_rejects_arguments_without_running_query(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from Chat.Chatter import Chatter
    from Chat.RAGChatImpl import RAGChatImpl

    current = session()
    current.query = "flow: extra"
    chatter = object.__new__(Chatter)
    chatter.pretty = Mock()
    chatter.rag = Mock(
        spec=RAGChatImpl, parse_chat_command=RAGChatImpl.parse_chat_command
    )
    monkeypatch.setattr(
        Chatter, "_run_flow", Mock(side_effect=AssertionError("query executed"))
    )
    assert chatter.run(current) == (True, "flow: does not accept arguments.")
    chatter.pretty.write.assert_called_once()


@pytest.mark.parametrize(
    ("level", "mode", "enabled", "active"),
    [
        (3000, "le", True, True),
        (3320, "le", True, True),
        (3320, "is", True, False),
        (2900, "ge", True, True),
        (3000, "le", False, False),
        (0, "le", True, False),
    ],
)
def test_setting_and_debug_modes(
    level: int, mode: str, enabled: bool, active: bool
) -> None:
    current, writer = session(level=level, mode=mode, enabled=enabled), wide_writer()
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert (tracker is not None) is active
        if tracker:
            tracker.chart(profile(), current)
    assert getattr(current, "_flow_visualizer") is None
    assert bool(lines(writer)) is active


def test_effective_switches_and_nested_runtime_markers() -> None:
    current, writer = session(), wide_writer()
    current.vector_weight = 0
    current.mark_text = False
    configured = replace(
        profile(), enable_indexed_query_shaping=False, enable_rerank=False
    )
    with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
        assert tracker is not None
        tracker.chart(configured, current)
        previous = FlowVisionalizer.set_context(current, question="1", leg="translated")
        try:
            FlowVisionalizer.print_label(current, "F31", "started Lang=de")
        finally:
            FlowVisionalizer.restore_context(current, previous)
        FlowVisionalizer.abort(current, "query blocked")
    messages = lines(writer)
    assert any("[F20]" in text and "off" in text for text in messages)
    assert any(
        "[F22]" in text and "retriever weight is zero" in text for text in messages
    )
    assert any("[F42]" in text and "off" in text for text in messages)
    assert any(
        "[F52]" in text and "answer marking disabled" in text for text in messages
    )
    assert any(
        text.startswith("        [F31] * translated ")
        and "question=1 started Lang=de" in text
        for text in messages
    )
    assert not any("not reached: query blocked" in text for text in messages)


@pytest.mark.parametrize("aborted", [False, True])
def test_finish_does_not_repeat_unobserved_steps(aborted: bool) -> None:
    current, writer = session(), wide_writer()
    with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        FlowVisionalizer.print_label(current, "F22", "started")
        if aborted:
            FlowVisionalizer.abort(current, "query blocked")
        before_finish = lines(writer)
        FlowVisionalizer.finish_session(current)
        FlowVisionalizer.finish_session(current)
        FlowVisionalizer.print_label(current, "F23", "started")
        assert lines(writer) == before_finish
    assert lines(writer) == before_finish
    assert getattr(current, "_flow_visualizer") is None


def test_chart_and_runtime_use_matching_nested_indentation() -> None:
    current, writer = session(), wide_writer()
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        chart = lines(writer)
        assert "For each question (if split; otherwise once):" in chart
        assert "    For each indexed language (xy), before local searches:" in chart
        assert "    For each BM25 language and query variant (xy):" in chart
        assert "    For each additional HyDE language (xy):" in chart
        assert any(line.startswith("    [F22]") for line in chart)
        assert any(line.startswith("        [F23]") for line in chart)
        assert any(line.startswith("[F29]") for line in chart)
        assert any(line.startswith("        [F31]") for line in chart)
        FlowVisionalizer.print_label(current, "F23", "started Lang=de")
        previous = FlowVisionalizer.set_context(current, leg="translated")
        try:
            FlowVisionalizer.print_label(current, "F31", "started Lang=de")
        finally:
            FlowVisionalizer.restore_context(current, previous)
        assert any(
            line.startswith("        [F23]") and "started" in line
            for line in lines(writer)
        )
        assert any(
            line.startswith("        [F31]") and "started" in line
            for line in lines(writer)
        )


def test_asterisk_marks_iterations_without_changing_searchable_markers() -> None:
    current, writer = session(), wide_writer()
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        chart = lines(writer)
        assert any(line.startswith("        [F25] * ") for line in chart)
        assert any(
            line.startswith("    [F31] ") and not line.startswith("    [F31] *")
            for line in chart
        )
        assert any(line.startswith("        [F31] * ") for line in chart)
        assert any(
            line.startswith("[F40] ") and not line.startswith("[F40] *")
            for line in chart
        )

        FlowVisionalizer.print_label(current, "F25", "started Lang=de")
        previous = FlowVisionalizer.set_context(current, leg="primary")
        try:
            FlowVisionalizer.print_label(current, "F31", "started Lang=en")
        finally:
            FlowVisionalizer.restore_context(current, previous)
        previous = FlowVisionalizer.set_context(current, leg="translated")
        try:
            FlowVisionalizer.print_label(current, "F31", "started Lang=de")
        finally:
            FlowVisionalizer.restore_context(current, previous)
        output = lines(writer)
        assert any(
            line.startswith("        [F25] * ") and "Lang=de" in line for line in output
        )
        assert any(
            line.startswith("    [F31] primary ") and "started" in line
            for line in output
        )
        assert any(
            line.startswith("        [F31] * translated ") and "started" in line
            for line in output
        )


@pytest.mark.parametrize("split_enabled", [False, True])
def test_chart_marks_per_question_reranking_as_conditional(split_enabled: bool) -> None:
    current, writer = session(), wide_writer()
    configured = replace(profile(), enable_keyword_action_splitter=split_enabled)
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(configured, current)
    chart = lines(writer)
    assert any(
        "[F42] overall Reranking" in line and "✓ scheduled" in line for line in chart
    )
    per_question = next(
        line for line in chart if "[F42] * per-question Reranking" in line
    )
    assert ("? conditional" in per_question) is split_enabled
    assert ("request splitting disabled" in per_question) is not split_enabled


@pytest.mark.parametrize(
    ("rerank_enabled", "mode", "reason"),
    [
        (False, "VECTOR", "disabled by flow or session"),
        (True, "WEB", "local retrieval disabled in web-only mode"),
    ],
)
def test_chart_disables_per_question_reranking_when_unreachable(
    rerank_enabled: bool,
    mode: str,
    reason: str,
) -> None:
    current, writer = session(), wide_writer()
    current.retrieve_mode = mode
    configured = replace(
        profile(),
        enable_rerank=rerank_enabled,
        enable_keyword_action_splitter=True,
    )
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(configured, current)
    per_question = next(
        line for line in lines(writer) if "[F42] * per-question" in line
    )
    assert "– off" in per_question and reason in per_question


def test_operation_group_colors_are_distinct_and_match_runtime() -> None:
    current, writer = session(), wide_writer()
    with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
        assert tracker is not None
        tracker.use_color = True
        tracker.chart(profile(), current)
        groups = (
            ("F26", "F27", "F28", "F29", "F40"),
            ("F47", "F48"),
            ("F41",),
            ("F42",),
            ("F45", "F43", "F44"),
            ("F46",),
            ("F49",),
        )
        backgrounds: list[int] = []
        for group in groups:
            group_backgrounds: set[int] = set()
            for marker in group:
                FlowVisionalizer.print_label(current, marker, "started")
                calls = [
                    call
                    for call in writer.write.call_args_list
                    if len(call.args) >= 3 and f"[{marker}]" in call.args[2]
                ]
                assert len(calls) >= 2
                styles: list[int] = []
                for call in (calls[0], calls[-1]):
                    message = call.args[2]
                    styled = call.kwargs["display_formatter"](message)
                    match = re.search(
                        rf"\033\[48;5;(\d+);30m\[{marker}\]\033\[0m",
                        styled,
                    )
                    assert match is not None
                    styles.append(int(match.group(1)))
                    assert "\033" not in message
                assert styles[0] == styles[1]
                group_backgrounds.add(styles[0])
            assert len(group_backgrounds) == 1
            backgrounds.extend(group_backgrounds)
        assert len(set(backgrounds)) == len(groups)

        for marker in ("F01", "F09", "F22", "F23", "F30", "F34", "F50"):
            calls = [
                call
                for call in writer.write.call_args_list
                if len(call.args) >= 3 and f"[{marker}]" in call.args[2]
            ]
            styled = calls[0].kwargs["display_formatter"](calls[0].args[2])
            match = re.search(r"\033\[48;5;(\d+);30m", styled)
            assert match is not None
            backgrounds.append(int(match.group(1)))

        for background in backgrounds:
            assert 16 <= background <= 231
            index = background - 16
            rgb = ((index // 36) % 6, (index // 6) % 6, index % 6)
            assert rgb != (5, 5, 5)
            channels = [
                0 if channel == 0 else (55 + 40 * channel) / 255 for channel in rgb
            ]
            linear = [
                (
                    channel / 12.92
                    if channel <= 0.04045
                    else ((channel + 0.055) / 1.055) ** 2.4
                )
                for channel in channels
            ]
            luminance = sum(
                weight * channel
                for weight, channel in zip((0.2126, 0.7152, 0.0722), linear)
            )
            assert (luminance + 0.05) / 0.05 >= 4.5

        tracker.use_color = False
        call = calls[-1]
        assert call.kwargs["display_formatter"](call.args[2]) == call.args[2]


def test_nested_scopes_share_tracker_and_failure_cleans_up() -> None:
    current, other, writer = session(), session(), wide_writer()
    before_failure_exit: list[str] = []
    with pytest.raises(RuntimeError, match="search failed"):
        with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
            assert tracker is not None
            tracker.chart(profile(), current)
            with FlowVisionalizer.scope(current, writer, include_answer=False) as inner:
                assert inner is tracker
                FlowVisionalizer.print_label(current, "F23", "started Lang=de")
                try:
                    raise RuntimeError("search failed")
                except RuntimeError:
                    FlowVisionalizer.print_label(current, "F23", "failed Lang=de")
                    before_failure_exit = lines(writer)
                    raise
    messages = lines(writer)
    assert any("[F23]" in text and "failed Lang=de" in text for text in messages)
    assert messages == before_failure_exit
    assert getattr(current, "_flow_visualizer") is None
    assert getattr(other, "_flow_visualizer") is None


def test_chart_reports_known_states_and_styles_only_terminal_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    current, writer = session(), wide_writer()
    current.web_search = True
    current.hyde_weight = 0.0
    current.confidence_evaluation = "heuristic"
    values: dict[str, object] = {
        "_CHUNK_DEDUP.enabled": False,
        "_WEB_SEARCH.bm25_pre_filter": 0.0,
        "_WEB_SEARCH.cosine_pre_filter": 0.5,
        "_INDEXED_QUERY.use_alternates": False,
    }

    def config_value(key: str, default: object = None, **_: object) -> object:
        return values.get(key, default)

    monkeypatch.setattr(current.cfg, "get", config_value)
    monkeypatch.setenv("WEB_SEARCH_MODE", "1")
    configured = replace(profile(), enable_guardrail_leg=False, enable_rerank=False)
    with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
        assert tracker is not None
        tracker.use_color = True
        tracker.chart(configured, current)
        chart = lines(writer)
        assert any(
            "✓ scheduled if reached; ? conditional; – off" in line for line in chart
        )
        assert any(
            "[F01] Prepare turn" in line and "✓ scheduled" in line for line in chart
        )
        assert any(
            "[F23] * main BM25 search" in line and "? conditional" in line
            for line in chart
        )
        assert any(
            "[F23] * secondary BM25 search" in line
            and "– off: secondary query disabled" in line
            for line in chart
        )
        assert any(
            "[F23] * alternate BM25 search" in line
            and "– off: indexed alternates disabled" in line
            for line in chart
        )
        for marker, reason in (
            ("F30", "HyDE weight is zero"),
            ("F35", "web prefilter disabled"),
            ("F41", "chunk deduplication disabled"),
            ("F55", "answer-text review disabled"),
        ):
            assert any(
                f"[{marker}]" in line and f"– off: {reason}" in line for line in chart
            )
        assert any("[F36]" in line and "? conditional" in line for line in chart)
        assert any("[F53]" in line and "? conditional" in line for line in chart)
        FlowVisionalizer.print_label(current, "F23", "started Lang=en")
        marker_calls = [
            call
            for call in writer.write.call_args_list
            if len(call.args) >= 3 and "[F23]" in call.args[2]
        ]
        assert len(marker_calls) > 5
        for marker_call in marker_calls:
            styled_marker = marker_call.kwargs["display_formatter"](marker_call.args[2])
            assert "\033[0m\033[48;5;173;30m[F23]\033[0m" in styled_marker
            assert "\033" not in marker_call.args[2]
        graph_call = next(
            call
            for call in writer.write.call_args_list
            if len(call.args) >= 3 and "[F24]" in call.args[2]
        )
        assert "\033[48;5;116;30m[F24]\033[0m" in graph_call.kwargs[
            "display_formatter"
        ](graph_call.args[2])
        for token in ("✓ scheduled", "? conditional", "– off"):
            call = next(
                call
                for call in writer.write.call_args_list
                if len(call.args) >= 3
                and f"| {token}" in call.args[2]
                and "display_formatter" in call.kwargs
            )
            raw = call.args[2]
            styled = call.kwargs["display_formatter"](raw)
            assert "\033" not in raw
            colored = raw.split("|")[1].strip() if token == "– off" else token
            assert (
                f"\033[38;5;{'250' if token == '– off' else '34' if token == '✓ scheduled' else '114'}m{colored}\033[0m"
                in styled
            )


def test_disabled_web_reason_is_light_gray_without_coloring_control() -> None:
    current, writer = session(), wide_writer()
    current.web_search = False
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.use_color = True
        tracker.chart(profile(), current)
        call = next(
            call
            for call in writer.write.call_args_list
            if len(call.args) >= 3
            and "[F34]" in call.args[2]
            and "– off: web search disabled" in call.args[2]
        )
        raw = call.args[2]
        styled = call.kwargs["display_formatter"](raw)
        assert "\033[38;5;250m– off: web search disabled\033[0m" in styled
        assert "\033" not in raw
        assert styled.split("|")[-1] == raw.split("|")[-1]
        tracker.use_color = False
        assert call.kwargs["display_formatter"](raw) == raw


def test_chart_aligns_step_status_control_and_shows_actionable_controls() -> None:
    from Chat.Query.QueryCommandMetadata import COMMAND_SPECS, FRIENDLY_TOKEN_MAP

    current, writer = session(), wide_writer()
    current.bm25_weight = 0.7
    with FlowVisionalizer.scope(current, writer, include_answer=True) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        chart = lines(writer)
        header = next(
            line for line in chart if line.startswith("Step ") and "| Status" in line
        )
        first_column = header.index("|")
        second_column = header.index("|", first_column + 1)
        rows = [line for line in chart if re.search(r"\[F\d+\]", line)]
        assert rows
        for line in rows:
            assert line.index("|") == first_column
            assert line.index("|", first_column + 1) == second_column
            _, status, control = (part.strip() for part in line.split("|"))
            assert status.startswith(("✓ scheduled", "? conditional", "– off"))
            assert "session:" not in control
            for entry in re.split(r" \+ +|  +", control):
                if entry != "–" and not entry.startswith(("= ", "config: ", "env: ")):
                    token = entry.split("=")[0]
                    assert token in COMMAND_SPECS or token in FRIENDLY_TOKEN_MAP

        def columns(marker: str, variant: str = "") -> list[str]:
            return next(
                [part.strip() for part in line.split("|")]
                for line in rows
                if f"[{marker}]" in line and (not variant or f"* {variant} " in line)
            )

        assert columns("F01")[2] == "–"
        assert columns("F23", "main")[2].split()[:2] == ["bm25=true", "bm25_weight=0.7"]
        hyde_rows = [
            line
            for line in rows
            if any(f"[{marker}]" in line for marker in ("F30", "F31", "F32", "F33"))
        ]
        assert len(hyde_rows) == 5
        assert all("_HYDE.weight" not in line.split("|")[2] for line in hyde_rows)
        assert all(
            "hyde" in line.split("|")[2] or "= F3" in line.split("|")[2]
            for line in hyde_rows
        )
        assert "secondary_query" in columns("F23", "secondary")[2]
        assert "indexed_queries_alternatives" in columns("F23", "alternate")[2]
        assert "rerank_low_score_fallback" in columns("F43")[2]
        assert columns("F41")[2].startswith("config: _CHUNK_DEDUP.enabled=")
        assert columns("F34")[2].startswith(
            "web_search=local_only  env: WEB_SEARCH_MODE="
        )


def test_chart_uses_config_and_split_settings_for_alternates_and_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    current, writer = session(), wide_writer()
    values: dict[str, object] = {
        "_MULTI_QUERY.enabled": False,
        "_RERANK_LOW_SCORE_FALLBACK.enabled": False,
    }

    def config_value(key: str, default: object = None, **_: object) -> object:
        return values.get(key, default)

    monkeypatch.setattr(current.cfg, "get", config_value)
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        chart = lines(writer)
        assert any(
            "[F08]" in line and "– off: alternate query generation disabled" in line
            for line in chart
        )
        assert any(
            "[F43]" in line
            and "– off: low-score fallback disabled by config or session" in line
            for line in chart
        )


@pytest.mark.parametrize(
    ("configured", "override", "enabled"),
    [
        (False, None, False),
        (True, None, True),
        (False, True, True),
        (True, False, False),
    ],
)
def test_chart_respects_session_overrides(
    monkeypatch: pytest.MonkeyPatch,
    configured: bool,
    override: bool | None,
    enabled: bool,
) -> None:
    current, writer = session(), wide_writer()

    def config_value(key: str, default: object = None, **_: object) -> object:
        if key in {
            "_INDEXED_QUERY.use_alternates",
            "_RERANK_LOW_SCORE_FALLBACK.enabled",
        }:
            return configured
        return default

    monkeypatch.setattr(current.cfg, "get", config_value)
    current.indexed_queries_alternatives = override
    current.rerank_low_score_fallback = override
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
    chart = lines(writer)
    for marker, variant in (("F23", "alternate"), ("F28", ""), ("F43", "")):
        row = next(
            line
            for line in chart
            if f"[{marker}]" in line and (not variant or f"* {variant} " in line)
        )
        assert ("– off" not in row) is enabled


def test_web_only_chart_and_runtime_variant_reporting(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    current, writer = session(), wide_writer()
    current.retrieve_mode = "WEB"
    monkeypatch.setenv("WEB_SEARCH_MODE", "0")
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        chart = lines(writer)
        assert any(
            "[F22] * main " in line
            and "local retrieval disabled in web-only mode" in line
            for line in chart
        )
        assert any(
            "[F34]" in line and "web search not permitted" in line for line in chart
        )
        FlowVisionalizer.print_label(
            current, "F23", "completed Lang=en hits=0", variant="main"
        )
    output = lines(writer)
    assert any("[F23] * main " in line and "hits=0" in line for line in output)
    assert any(
        "[F23] * secondary " in line
        and "local retrieval disabled in web-only mode" in line
        for line in output
    )
    assert not any(
        "[F23] * main " in line and "not executed" in line for line in output
    )


def test_real_vector_and_indexed_paths_label_split_and_turn_wide_legs() -> None:
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    current, writer = session(), wide_writer()
    host: Any = SimpleNamespace(
        vector_store=SimpleNamespace(
            similarity_search_with_score=Mock(return_value=[])
        ),
        persist_directory="test",
        collection=object(),
        collection_name="test",
        pretty=Mock(),
        perf_logger=Mock(),
        _query_language_label=Mock(return_value="en"),
        _vector_kwargs=Mock(return_value={}),
        _print_chroma_debug=Mock(),
        chatContext=SimpleNamespace(annotate_chunks=Mock(side_effect=list)),
    )
    index = Mock()
    index.query.return_value = []
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(replace(profile(), enable_keyword_action_splitter=True), current)
        previous = FlowVisionalizer.set_context(current, question="1")
        try:
            LocalRetrieverExecutor.run_vector_retriever_with_guardrail(
                host,
                mySession=current,
                main_retrieval_query="main",
                secondary_guardrail_query="secondary",
                use_guardrail=True,
                alternate_queries=[],
            )
            LocalRetrieverExecutor._run_indexed_retriever_with_guardrail(  # pyright: ignore[reportPrivateUsage]
                host,
                mySession=current,
                retriever=index,
                directory_for_collection=Mock(return_value="index"),
                label="BM25",
                main_retrieval_query="main",
                secondary_guardrail_query="secondary",
                use_guardrail=True,
                file_filter={"Language": "en"},
            )
            native = FlowVisionalizer.set_context(current, leg="original")
            try:
                LocalRetrieverExecutor.run_vector_retriever_with_guardrail(
                    host,
                    mySession=current,
                    main_retrieval_query="original",
                    secondary_guardrail_query="",
                    use_guardrail=False,
                    alternate_queries=[],
                )
            finally:
                FlowVisionalizer.restore_context(current, native)
        finally:
            FlowVisionalizer.restore_context(current, previous)
        output = [line for line in lines(writer) if "completed" in line]
        for marker in ("F22", "F23"):
            assert any(
                f"[{marker}] * main " in line
                and "question=1 completed" in line
                and "hits=0" in line
                for line in output
            )
            assert any(
                f"[{marker}] * secondary " in line
                and "question=" not in line
                and "hits=0" in line
                for line in output
            )
        assert any(
            "[F22] * original " in line and "question=" not in line for line in output
        )
        assert all("need=" not in line and "leg=" not in line for line in output)


def test_real_search_failure_identifies_the_failed_variant() -> None:
    from Chat.LocalRetrieverExecutor import LocalRetrieverExecutor

    current, writer = session(), wide_writer()
    search = Mock(side_effect=[[], RuntimeError("guardrail unavailable"), []])
    host: Any = SimpleNamespace(
        vector_store=SimpleNamespace(similarity_search_with_score=search),
        persist_directory="test",
        pretty=Mock(),
        perf_logger=Mock(),
        _query_language_label=Mock(return_value="en"),
        _vector_kwargs=Mock(return_value={}),
        _print_chroma_debug=Mock(),
        chatContext=SimpleNamespace(annotate_chunks=Mock(side_effect=list)),
    )
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        result = LocalRetrieverExecutor.run_vector_retriever_with_guardrail(
            host,
            mySession=current,
            main_retrieval_query="main",
            secondary_guardrail_query="secondary",
            use_guardrail=True,
            alternate_queries=["alternate"],
        )
        assert result.alternate_queries == ["alternate"]
        output = lines(writer)
        assert any("[F22] * secondary " in line and "failed" in line for line in output)
        assert any(
            "[F22] * alternate " in line and "completed alternate=1 hits=0" in line
            for line in output
        )
        assert not any(
            "[F22] * secondary " in line and "completed" in line for line in output
        )


def test_split_gate_labels_questions_and_restores_context_on_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from Chat.Query.KeywordActionSplitter import KeywordActionSplit
    from Orchestrator.Orchestrator import Orchestrator
    from Orchestrator.OrchestratorTypes import RetrievalPlan

    current, writer = session(), wide_writer()
    host = Mock()
    orchestrator = Orchestrator(host)
    monkeypatch.setattr(orchestrator, "orchestratorMessages", Mock())
    split = KeywordActionSplit(["first", "second"], None, "", [], [], "first\nsecond")
    plan = RetrievalPlan("original", "first\nsecond", [], "ALL", "", "", split)

    def gate(session: Session, query: str) -> bool:
        FlowVisionalizer.print_label(session, "F09", f"started query={query}")
        if query == "second":
            raise RuntimeError("gate failed")
        return False

    host.check_gates.side_effect = gate
    with pytest.raises(RuntimeError, match="gate failed"):
        with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
            assert tracker is not None
            tracker.chart(
                replace(profile(), enable_keyword_action_splitter=True), current
            )
            try:
                orchestrator._is_retrieval_gated(
                    current, plan
                )  # pyright: ignore[reportPrivateUsage]
            finally:
                assert tracker.fields == {}
                assert current.query == plan.final_query
    output = lines(writer)
    assert any(
        "[F09] *" in line and "question=1 started query=first" in line
        for line in output
    )
    assert any(
        "[F09] *" in line and "question=2 started query=second" in line
        for line in output
    )


def test_indexed_shaping_variants_and_failure_restore_context(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from Commons.Exceptions import QueryTranslationError
    from Orchestrator.IndexedRetrievalPlanner import IndexedRetrievalPlanner

    current, writer = session(), wide_writer()
    planner = IndexedRetrievalPlanner(Mock(), Mock(), Mock(), Mock())

    def shape(session: Session, **kwargs: object) -> tuple[str, str]:
        FlowVisionalizer.print_label(session, "F20", "started Lang=de")
        if kwargs["main_retrieval_query"] == "bad":
            raise QueryTranslationError("translation failed")
        return "shaped", ""

    monkeypatch.setattr(planner, "_shape_indexed_stage_queries", shape)
    with FlowVisionalizer.scope(current, writer, include_answer=False) as tracker:
        assert tracker is not None
        tracker.chart(profile(), current)
        question = FlowVisionalizer.set_context(current, question="1")
        try:
            assert (
                planner._shape_primary_indexed_query(
                    current, language_bucket="de", query="main", failure_policy="stop"
                )
                == "shaped"
            )  # pyright: ignore[reportPrivateUsage]
            assert (
                planner._shape_optional_indexed_query(
                    current, language_bucket="de", query="bad", category="guardrail"
                )
                is None
            )  # pyright: ignore[reportPrivateUsage]
            assert (
                planner._shape_optional_indexed_query(
                    current,
                    language_bucket="de",
                    query="alternate",
                    category="alternative",
                )
                == "shaped"
            )  # pyright: ignore[reportPrivateUsage]
            assert tracker.fields == {"question": "1"}
        finally:
            FlowVisionalizer.restore_context(current, question)
        output = lines(writer)
        assert any(
            "[F20] * main " in line and "question=1 started Lang=de" in line
            for line in output
        )
        assert any(
            "[F20] * secondary " in line
            and "question=" not in line
            and "started Lang=de" in line
            for line in output
        )
        assert any(
            "[F20] * alternate " in line and "question=1 started Lang=de" in line
            for line in output
        )


def quiet_session() -> Session:
    """Set the rewrite mode so the bare test configuration logs no missing key."""
    current = session()
    current.query_rewrite_mode = "salient"
    return current


def printing_visualizer(width: int, *, color: bool = False) -> FlowVisionalizer:
    class Writer(PrettyWriter):
        @property
        def terminal_line_size(self) -> int:
            return width

    visualizer = FlowVisionalizer(Writer(), include_answer=True)
    visualizer.use_color = color
    return visualizer


@pytest.mark.parametrize("width", [200, 145, 135, 100, 80])
def test_settings_wrap_between_entries_at_every_window_width(
    capsys: pytest.CaptureFixture[str],
    width: int,
) -> None:
    configured = replace(profile(), enable_keyword_action_splitter=True)
    current = quiet_session()

    def blocks(size: int) -> list[str]:
        capsys.readouterr()
        printing_visualizer(size).chart(configured, current)
        chart = capsys.readouterr().out.splitlines()
        assert max(map(len, chart[2:])) <= size
        found: list[str] = []
        for line in chart[2:]:
            if re.match(r" *\[F\d+\]", line):
                found.append(line)
            elif found and "For each" not in line:
                found[-1] += " " + line
        return [" ".join(block.replace("|", " ").split()) for block in found]

    def words(block: str) -> list[str]:
        return sorted(word for word in block.split() if word != "–" or "off" in block)

    # Whichever layout the width selects, each step keeps its status and values.
    assert [words(block) for block in blocks(width)] == [
        words(block) for block in blocks(400)
    ]


def test_settings_of_one_step_share_columns(capsys: pytest.CaptureFixture[str]) -> None:
    current = quiet_session()

    def settings(width: int, marker: str) -> list[str]:
        capsys.readouterr()
        printing_visualizer(width).chart(profile(), current)
        chart = capsys.readouterr().out.splitlines()
        first = next(index for index, line in enumerate(chart) if f"[{marker}]" in line)
        found: list[str] = []
        for line in chart[first:]:
            if f"[{marker}]" not in line and line[: line.find("|")].strip():
                break
            found.append(line.split("|")[2][1:])
        return found

    fused = settings(199, "F26")
    assert (
        len(
            {
                line.index("_weight=") - len(name)
                for line, name in zip(
                    fused,
                    ("vector", "bm25", "graph", "regex"),
                    strict=True,
                )
            }
        )
        == 1
    )
    main, _, secondary, alternate, wrapped, _ = settings(199, "F24")
    column = main.index("graph_weight=")
    assert secondary.index("secondary_query=") == column
    assert alternate.index("per_language_indexed_query=") == column
    assert wrapped.index("indexed_queries_alternatives=") == column
    # A long entry moves to its own line without giving up the other columns.
    narrow = settings(140, "F24")
    assert narrow[0].index("graph_weight=") == narrow[2].index("secondary_query=")
    assert narrow[3].startswith("secondary_guardrail_query_source=")


def test_narrower_window_overrides_the_configured_line_size(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def size(fallback: object = None) -> terminal_size:
        return terminal_size((90, 24))

    monkeypatch.setattr("shutil.get_terminal_size", size)
    current = quiet_session()
    capsys.readouterr()
    printing_visualizer(200).chart(profile(), current)
    assert max(map(len, capsys.readouterr().out.splitlines()[2:])) < 90


def test_wrapped_off_reason_keeps_its_color(capsys: pytest.CaptureFixture[str]) -> None:
    printing_visualizer(140, color=True).chart(
        replace(profile(), enable_keyword_action_splitter=True),
        session(),
    )
    output = capsys.readouterr().out
    assert "\033[38;5;250m– off: alternates disabled for\033[0m" in output
    assert "\033[38;5;250msplit requests\033[0m" in output


def test_values_are_effective_rather_than_raw_session_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    current = session()
    monkeypatch.setenv("WEB_SEARCH_MODE", "1")
    current.enable_query_rewrite = None
    current.confidence_evaluation = None
    current.retrieve_mode = "WEB"
    current.web_fetch_k = 7
    configured = replace(
        profile(),
        enable_query_rewrite=False,
        enable_rerank=False,
        confidence_evaluation="llm",
        retrieval_language_mode="NATIVE",
    )
    rows = FlowVisionalizer(wide_writer(), include_answer=True).rows(
        configured, current
    )
    settings = {(row.step.marker, row.variant): row.settings for row in rows}
    assert settings["F03", ""][:2] == ("query_rewrite=off", "pronoun_subst=true")
    assert settings["F05", ""] == ("retrieval_language=native",)
    assert settings["F34", ""] == (
        "web_search=web_only",
        "env: WEB_SEARCH_MODE=1",
        "web_fetch_k=7",
        "fetch_page_content=snippets only",
    )
    assert settings["F42", "overall"] == (
        "rerank=false",
        "reranking_query_source=REWRITTEN_QUERY",
        "web_weight=0.5",
    )
    assert settings["F55", ""] == ("confidence_evaluation=llm",)


def test_changes_show_only_affected_rows_with_new_status_color(
    capsys: pytest.CaptureFixture[str],
) -> None:
    visualizer = printing_visualizer(300, color=True)
    current = quiet_session()
    enabled = visualizer.rows(profile(), current)
    disabled = visualizer.rows(replace(profile(), enable_rerank=False), current)
    capsys.readouterr()
    visualizer.show_changes(enabled, enabled)
    assert capsys.readouterr().out == ""

    visualizer.show_changes(enabled, disabled)
    output = capsys.readouterr().out
    assert set(re.findall(r"\[(F\d+)\]", output)) == {"F40", "F42", "F43", "F44"}
    assert "\033[38;5;250m– off: disabled by flow or session\033[0m" in output
    assert "rerank=false" in output

    visualizer.show_changes(disabled, enabled)
    output = capsys.readouterr().out
    assert "\033[38;5;34m✓ scheduled\033[0m" in output
    assert "\033[38;5;114m? conditional\033[0m" in output


def test_plain_output_omits_label_but_reaches_the_log(
    capsys: pytest.CaptureFixture[str],
) -> None:
    logger = Mock()
    writer = PrettyWriter(logger)
    writer.write_plain(
        "I", "Flow", "[F23] row", display_formatter=lambda text: f"<{text}>"
    )
    assert capsys.readouterr().out == "<[F23] row>\n"
    assert logger.log.call_args.args[1] == "Flow: [F23] row"
    with PrettyWriter.suppress_info():
        writer.write_plain("I", "Flow", "hidden")
    assert capsys.readouterr().out == ""
