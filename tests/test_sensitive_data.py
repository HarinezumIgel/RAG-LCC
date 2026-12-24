import logging
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Config.Config import Config
from Gui.PrettyWriter import PrettyWriter
from Gui.Symbols import Symbols
from Helpers.SensitiveData import mask_sensitive_data


def test_masks_credentials_in_urls_and_text() -> None:
    text = (
        "Connecting to https://user:pass@example.test/v1"
        "?access_token=abc123&mode=fast "
        "Authorization: Bearer secret-token api_key='another-secret'"
        ' --api-key command-line-secret {"api_key": "json-secret"} '
        "https://example.test/?key=query-secret"
    )

    masked = mask_sensitive_data(text)

    assert "user" not in masked
    assert "pass@" not in masked
    assert "abc123" not in masked
    assert "secret-token" not in masked
    assert "another-secret" not in masked
    assert "command-line-secret" not in masked
    assert "json-secret" not in masked
    assert "query-secret" not in masked
    assert "mode=fast" in masked
    assert "******" in masked


def test_pretty_writer_masks_terminal_and_logger_output(capsys) -> None:
    logger = logging.getLogger("test_pretty_writer_masks_sensitive_data")
    logger.handlers.clear()
    logger.propagate = False
    records: list[str] = []

    class CaptureHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            records.append(record.getMessage())

    logger.addHandler(CaptureHandler())
    try:
        PrettyWriter(logger=logger, always_on=True).write(
            "ERROR",
            "Endpoint",
            "https://user:password@example.test/?api_key=private-value",
            max_line_length=200,
        )
    finally:
        logger.handlers.clear()

    terminal_output = capsys.readouterr().out
    assert "password@" not in terminal_output
    assert "private-value" not in terminal_output
    assert "password@" not in records[0]
    assert "private-value" not in records[0]


@pytest.mark.parametrize("use_emoji", [True, False])
def test_ragload_default_width_keeps_index_message_on_one_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], use_emoji: bool
) -> None:
    monkeypatch.setattr(Config, "_instance", None)
    monkeypatch.setattr(sys, "argv", ["RAGLoad.py"])
    monkeypatch.setattr(Symbols, "_use_emoji", staticmethod(lambda: use_emoji))
    cfg = Config()
    writer = PrettyWriter(cfg=cfg, always_on=True)
    message = (
        "Persisting BM25 index to "
        "/workspaces/RAG-LCC/chromadb/bm25/Test_embedder_bge_m3/bm25_index.pkl.gz "
        "(0 chunks)"
    )

    formatted = writer.write("I", "BM25", message)
    assert "\n" not in formatted
    assert message in formatted
    assert capsys.readouterr().out.count("\n") == 1

    assert "\n" in writer.write("I", "BM25", message, max_line_length=140)
    assert "\n" in writer.write("I", "BM25", message + " more words beyond the limit")


def test_pretty_writer_can_skip_wrapping_without_skipping_redaction(capsys) -> None:
    writer = PrettyWriter(logger=logging.getLogger("test_no_wrap"), always_on=True)
    message = "example " * 20 + "api_key=private-value"

    formatted = writer.write("I", "Table", message, max_line_length=60, wrap=False)

    assert "\n" not in formatted
    assert "private-value" not in formatted
    assert "******" in formatted
    assert capsys.readouterr().out.count("\n") == 1
