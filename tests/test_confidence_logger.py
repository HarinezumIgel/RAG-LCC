import ast
import asyncio
import logging
import os
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest

from Helpers.ConfidenceLogger import ConfidenceLogger
from Helpers.PerfLogger import PerfLogger
from Gui.Informer import Informer


@pytest.fixture(autouse=True)
def _reset_confidence_logger_singleton() -> Iterator[None]:
    ConfidenceLogger._reset()
    yield
    ConfidenceLogger._reset()


def test_log_step_coerces_non_list_event_storage() -> None:
    logger = ConfidenceLogger()
    session = SimpleNamespace(confidence_step_events="not-a-list")

    logger.log_step(
        session,
        step_name="Retrieve",
        status="executed",
        confidence_level="high",
        confidence_score=0.91,
        detail="ok",
    )

    events = session.confidence_step_events
    assert isinstance(events, list)
    assert len(events) == 1
    assert events[0]["step"] == "Retrieve"
    assert events[0]["confidence_level"] == "HIGH"


def test_log_language_detection_records_fallback_status() -> None:
    logger = ConfidenceLogger()
    session = SimpleNamespace(lang_detection_events=None, confidence_step_events=[])

    logger.log_language_detection(
        session,
        {
            "stage": "query",
            "language": "de",
            "confidence": 0.32,
            "threshold": 0.65,
            "fell_back": True,
            "override_applied": False,
            "level": "LOW",
        },
    )

    assert len(session.lang_detection_events) == 1
    assert len(session.confidence_step_events) == 1
    assert session.confidence_step_events[0]["status"] == "fallback"
    assert session.confidence_step_events[0]["source"] == "langdetect"


def test_stringify_handles_dict_and_sequence_branches() -> None:
    logger = ConfidenceLogger()

    assert logger._stringify({"b": 2, "a": 1}) == '{"a": 1, "b": 2}'
    assert logger._stringify([1, "x", None]) == '[1, "x", null]'
    assert logger._stringify([{"x": 1}]) == "<list len=1>"


@pytest.mark.parametrize("scorer", ["both", "heuristic", "llm"])
def test_flush_turn_csv_emits_component_and_step_columns(
    monkeypatch: pytest.MonkeyPatch,
    scorer: str,
) -> None:
    logger = ConfidenceLogger()
    logger.enabled = True
    logger.csv_enabled = True

    captured: dict[str, Any] = {}

    def _capture(path: str, row: dict[str, Any]) -> None:
        captured["path"] = path
        captured["row"] = row

    monkeypatch.setattr(logger, "_confidence_csv_path", lambda: "dummy_confidence.csv")
    monkeypatch.setattr(logger.csvWriter, "append_dynamic_row", _capture)

    session = SimpleNamespace(
        confidence_step_events=[
            {"step": "My Step", "confidence_level": "HIGH", "status": "executed"},
            {"step": "Skipped Step", "confidence_level": "LOW", "status": "skipped"},
            "invalid-entry",
        ],
        lang_detection_events=[{"stage": "query"}, "invalid-entry"],
        answer_confidence_result=SimpleNamespace(
            components={
                "c_final": 0.87,
                "c_heuristic": 0.87,
                "slot_utilization": 0.75,
                "coverage": 0.75,
                42: 0.5,
            },
            level="HIGH",
            score=0.87,
            summary="summary",
            quality_dimensions={
                "evidence_relevance": {"heuristic": 0.8},
                "internal_consistency": {"llm": 0.9},
            },
            quality_subsignals={"relevance_support": 0.85},
            quality_mode="both",
            quality_error=None,
        ),
        query="q",
        user_query_original="uq",
        orchestration_step_confidence={"retrieve": "HIGH"},
        retriever_best_scores={"Vector": object()},
        retriever_language_scores={"Vector": {"en": object()}},
        marked_documents=[1, 2],
        last_chosen_chunks=[1],
        chunk_texts_for_grounding=[],
    )
    if scorer == "heuristic":
        del session.answer_confidence_result.quality_dimensions["internal_consistency"]
    elif scorer == "llm":
        del session.answer_confidence_result.quality_dimensions["evidence_relevance"]

    logger.flush_turn_csv(session, outcome="ok", answer_text="hello")

    assert captured["path"] == "dummy_confidence.csv"
    row = captured["row"]
    assert not any(key.startswith("session_retriever_best_scores") for key in row)
    assert not any(key.startswith("session_retriever_language_scores") for key in row)
    assert row["confidence_steps_total"] == "2"
    assert row["lang_detection_events_total"] == "1"
    assert row["step.My Step.1.confidence_level"] == "HIGH"
    assert "answer_confidence_c_final" not in row
    assert "answer_confidence_c_heuristic" not in row
    assert row["answer_confidence_slot_utilization"] == "0.75"
    assert row["answer_confidence_coverage"] == "0.75"
    assert row["answer_confidence_42"] == "0.5"
    assert row["session_marked_documents_count"] == "2"
    assert row["answer_confidence_level"] == "HIGH"
    assert row["answer_confidence_score"] == "0.87"
    assert "answer_confidence_summary" not in row
    assert row["quality_mode"] == "both"
    assert row.get("quality_internal_consistency_llm") == (
        None if scorer == "heuristic" else "0.9"
    )
    assert row.get("quality_evidence_relevance_heuristic") == (
        None if scorer == "llm" else "0.8"
    )
    assert row["quality_retrieval_relevance_support"] == "0.85"
    assert not any(key.endswith("_avg") for key in row)
    assert not any(key.startswith("quality_accuracy") for key in row)
    assert "session_query" not in row
    assert "session_answer_confidence_result" not in row
    assert not any(key.endswith("_json") for key in row)


def test_flatten_columns_preserves_nested_values_long_text_and_key_paths() -> None:
    logger = ConfidenceLogger()
    text = "x" * 5000
    columns = logger._flatten_columns(
        "options",
        {
            "nested": {"enabled": True, "unset": None},
            "list": [{"score": 0.9}, "other"],
            "a.b": text,
            "a": {"b": "different"},
        },
    )

    assert columns == {
        "options.nested.enabled": "true",
        "options.nested.unset": "",
        "options.list.1.score": "0.9",
        "options.list.2": "other",
        "options.a~1b": text,
        "options.a.b": "different",
    }


def test_repeated_steps_are_not_overwritten_and_summaries_not_duplicated() -> None:
    logger = ConfidenceLogger()
    columns = logger._step_columns(
        [
            {"step": "Rerank", "status": "executed", "confidence_score": 0.2},
            {"step": "Rerank", "status": "fallback", "confidence_score": 0.1},
            {
                "step": "final answer confidence",
                "source": "answer",
                "detail": "duplicated rendered summary",
                "quality_dimensions": {"accuracy": {"llm": 1.0}},
            },
        ]
    )

    assert columns["step.Rerank.1.confidence_score"] == "0.2"
    assert columns["step.Rerank.2.confidence_score"] == "0.1"
    assert columns["step.Rerank.2.status"] == "fallback"
    assert not any("detail" in key or "quality_dimensions" in key for key in columns)


def test_flat_csv_round_trip_preserves_events_and_nested_settings(
    tmp_path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import csv

    logger = ConfidenceLogger()
    logger.enabled = True
    logger.csv_enabled = True
    path = tmp_path / "confidence_flat.csv"
    monkeypatch.setattr(logger, "_confidence_csv_path", lambda: str(path))
    session = SimpleNamespace(
        query="q" * 600,
        confidence_step_events=[
            {"step": "Retrieve", "status": "executed", "detail": "x" * 5000},
            {"step": "Retrieve", "status": "fallback"},
        ],
        lang_detection_events=[
            {"stage": "query", "language": "english", "confidence": 0.9}
        ],
        extraOllamaOptions={"temperature": 0.2},
        orchestration_step_confidence={"Retrieve": "HIGH"},
    )
    logger.flush_turn_csv(session, outcome="ok")
    session.extraOllamaOptions["seed"] = 42
    logger.flush_turn_csv(session, outcome="ok")

    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter=logger.csvWriter.csv_delimiter))
    assert len(rows) == 2
    assert rows[0]["query"] == "q" * 600
    assert rows[0]["step.Retrieve.1.detail"] == "x" * 5000
    assert rows[0]["step.Retrieve.2.status"] == "fallback"
    assert rows[0]["language_detection.1.language"] == "english"
    assert rows[0]["session_extraOllamaOptions.temperature"] == "0.2"
    assert rows[0]["session_extraOllamaOptions.seed"] == ""
    assert rows[1]["session_extraOllamaOptions.seed"] == "42"
    assert rows[0]["orchestration.Retrieve"] == "HIGH"
    assert not any(value.startswith(("{", "[", "<list")) for value in rows[0].values())


@pytest.mark.parametrize("existing_header", [False, True])
def test_flat_csv_preserves_canonical_retrieval_fields(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    existing_header: bool,
) -> None:
    import csv

    from Globals.Session import Session

    logger = ConfidenceLogger()
    logger.enabled = True
    logger.csv_enabled = True
    path = tmp_path / "confidence_flat.csv"
    monkeypatch.setattr(logger, "_confidence_csv_path", lambda: str(path))
    removed_columns = {
        "session_t2_query",
        "session_retrieval_top_k_seed_query",
        "session_retrieval_top_k_final_query",
        "session_retrieval_top_k_before_t2",
        "session_retrieval_top_k_after_t2",
        "session_t1_query",
        "session_seed_retrieval_query",
        "session_orig_translated_query_en",
        "session_post_rewrite_query_en",
        "session_retrieval_top_k_orig_query_en",
        "session_retrieval_top_k_post_rewrite_query_en",
    }
    if existing_header:
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=sorted(removed_columns),
                delimiter=logger.csvWriter.csv_delimiter,
            )
            writer.writeheader()
            writer.writerow({column: "old" for column in removed_columns})

    session = Session()
    session.reset_turn_state()
    session.final_retrieval_query = "final query"
    session.guardrail_retrieval_hit_count = 2
    session.main_retrieval_hit_count = 3
    logger.flush_turn_csv(session, outcome="ok")

    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter=logger.csvWriter.csv_delimiter))
    row = rows[-1]
    assert row["session_final_retrieval_query"] == "final query"
    assert row["session_guardrail_retrieval_hit_count"] == "2"
    assert row["session_main_retrieval_hit_count"] == "3"
    if existing_header:
        assert all(rows[0][column] == "old" for column in removed_columns)
        assert all(row[column] == "" for column in removed_columns)
    else:
        assert removed_columns.isdisjoint(row)


def test_written_csv_path_only_after_successful_write(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    logger = ConfidenceLogger()
    logger.enabled = True
    logger.csv_enabled = True
    path = tmp_path / "confidence.csv"
    monkeypatch.setattr(logger, "_confidence_csv_path", lambda: str(path))
    assert logger.written_csv_path() is None
    logger.flush_turn_csv(SimpleNamespace(query="hedgehogs"), outcome="ok")
    assert path.is_file()
    assert logger.written_csv_path() == str(path)
    path.unlink()
    assert logger.written_csv_path() is None


@pytest.mark.parametrize(
    "enabled,csv_enabled,write_fails",
    [
        (False, True, False),
        (True, False, False),
        (True, True, True),
    ],
)
def test_written_csv_path_does_not_claim_disabled_or_failed_write(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    enabled: bool,
    csv_enabled: bool,
    write_fails: bool,
) -> None:
    logger = ConfidenceLogger()
    logger.enabled = enabled
    logger.csv_enabled = csv_enabled
    path = tmp_path / "old-confidence.csv"
    path.write_text("older data", encoding="utf-8")
    monkeypatch.setattr(logger, "_confidence_csv_path", lambda: str(path))
    writer = Mock()
    monkeypatch.setattr(logger.pretty, "write", writer)
    if write_fails:
        monkeypatch.setattr(
            logger.csvWriter,
            "append_dynamic_row",
            Mock(side_effect=OSError("disk full")),
        )

    logger.flush_turn_csv(SimpleNamespace(query="hedgehogs"), outcome="ok")
    assert logger.written_csv_path() is None
    if write_fails:
        assert any("disk full" in str(call.args[2]) for call in writer.call_args_list)


def test_informer_reports_existing_diagnostic_logs(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    confidence = ConfidenceLogger()
    confidence.enabled = True
    confidence.csv_enabled = True
    confidence_path = tmp_path / "confidence.csv"
    monkeypatch.setattr(
        confidence, "_confidence_csv_path", lambda: str(confidence_path)
    )
    PerfLogger._reset()
    perf = PerfLogger()
    file_logger = logging.getLogger("PerfLogger")
    previous_handlers = file_logger.handlers[:]
    previous_level = file_logger.level
    previous_propagate = file_logger.propagate
    for handler in previous_handlers:
        file_logger.removeHandler(handler)
    monkeypatch.setattr("Helpers.PerfLogger._LOG_DIR", str(tmp_path))
    monkeypatch.setattr(PerfLogger, "_is_enabled", staticmethod(lambda: True))
    informer = object.__new__(Informer)
    informer.pretty = Mock()
    informer.csvWriter = Mock()
    informer.csvWriter.convert_csv2xlsx.return_value = None

    try:
        informer.show_chat_results()
        assert not any(
            call.args[1] == "Logs" for call in informer.pretty.write.call_args_list
        )
        confidence.flush_turn_csv(SimpleNamespace(query="hedgehogs"), outcome="ok")
        perf.log("test", None, "start")
        performance_path = perf.written_log_path()
        assert performance_path is not None
        assert Path(performance_path).is_file()
        informer.pretty.reset_mock()
        informer.show_chat_results()
        informer.pretty.write.assert_any_call(
            "I", "Logs", f"Confidence log CSV: {confidence_path}"
        )
        informer.pretty.write.assert_any_call(
            "I", "Logs", f"Performance log: {performance_path}"
        )
        informer.processedCounter = Mock()
        informer.humanReviewCounter = Mock()
        informer.failedCounter = Mock()
        informer.ignoredCounter = Mock()
        for counter in (
            informer.processedCounter,
            informer.humanReviewCounter,
            informer.failedCounter,
            informer.ignoredCounter,
        ):
            counter.get.return_value = 0
        informer.use_exclusions = False
        informer.pretty.reset_mock()
        informer.show_results()
        informer.pretty.write.assert_any_call(
            "I", "Logs", f"Performance log: {performance_path}"
        )
        assert not any(
            "Confidence log CSV:" in str(call.args)
            for call in informer.pretty.write.call_args_list
        )
    finally:
        for handler in file_logger.handlers[:]:
            file_logger.removeHandler(handler)
            handler.close()
        for handler in previous_handlers:
            file_logger.addHandler(handler)
        file_logger.setLevel(previous_level)
        file_logger.propagate = previous_propagate
        PerfLogger._reset()


def test_performance_path_not_created_when_disabled(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    PerfLogger._reset()
    try:
        perf = PerfLogger()
        monkeypatch.setattr("Helpers.PerfLogger._LOG_DIR", str(tmp_path))
        monkeypatch.setattr(PerfLogger, "_is_enabled", staticmethod(lambda: False))
        perf.log("test", None, "start")
        assert perf.written_log_path() is None
        assert not list(tmp_path.iterdir())
    finally:
        PerfLogger._reset()


def test_ragchat_results_use_informer() -> None:
    path = Path(__file__).parents[1] / "src" / "Apps" / "RAGChat.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    method = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "_show_results"
    )
    namespace: dict[str, Any] = {}
    exec(
        compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"),
        namespace,
    )
    informer = Mock()
    namespace["_show_results"](SimpleNamespace(inf=informer))
    informer.show_chat_results.assert_called_once()


def test_service_shutdown_uses_informer(monkeypatch: pytest.MonkeyPatch) -> None:
    path = Path(__file__).parents[1] / "src" / "Apps" / "RAGChatService.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    method = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "lifespan"
    )
    method.decorator_list = []
    method.returns = None
    for arg in method.args.args:
        arg.annotation = None
    informer, executor = Mock(), Mock()
    chatter = Mock()
    namespace: dict[str, Any] = {
        "Globals": Mock,
        "Helpers": Mock,
        "FileUtils": Mock,
        "Informer": Mock(return_value=informer),
        "HFDownloader": Mock,
        "QueryParts": Mock,
        "AIHelpers": Mock,
        "RAGChatImpl": Mock,
        "Chatter": Mock(return_value=chatter),
        "asyncio": asyncio,
        "ThreadPoolExecutor": Mock(return_value=executor),
        "PrettyWriter": Mock,
        "os": os,
    }
    exec(
        compile(ast.Module(body=[method], type_ignores=[]), str(path), "exec"),
        namespace,
    )
    service = SimpleNamespace(cfg=SimpleNamespace(get_int=Mock(return_value=1)))
    monkeypatch.setenv("RAG_LCC_NW_TRACE", "0")

    async def run_lifespan() -> None:
        lifespan = namespace["lifespan"](service, None)
        await lifespan.__anext__()
        with pytest.raises(StopAsyncIteration):
            await lifespan.__anext__()

    asyncio.run(run_lifespan())
    informer.show_chat_results.assert_called_once()
    executor.shutdown.assert_called_once_with(wait=False)
