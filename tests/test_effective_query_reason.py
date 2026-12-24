# pyright: reportUnknownParameterType=false, reportMissingParameterType=false
# pyright: reportUnknownVariableType=false, reportUnknownMemberType=false
# pyright: reportArgumentType=false, reportPrivateUsage=false
# pyright: reportUnknownArgumentType=false, reportMissingTypeArgument=false
"""Tests for the effective_query_reason feature.

Covers:
  * Session.effective_query_reason defaults to None
  * Chatter notice label mapping:
      translated / rewritten / translated+rewritten / unknown / None / ""
  * Chatter clarification path — no notice when query unchanged
  * Chatter clarification path — notice prepended for each reason value
  * Chatter clarification path — notice chunk arrives before clarification chunk
  * Chatter clarification path — no notice when effective_query equals original
"""

import os
import sys
from typing import Any
from unittest.mock import Mock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from Globals.Session import Session
from Chat.Query.KeywordActionSplitter import KeywordActionSplit
from Gui.Symbols import Symbols

# ===========================================================================
# Session defaults
# ===========================================================================


class TestSessionDefaults:
    def test_indexed_query_feedback_resets_between_turns(self):
        session = Session()
        session.indexed_query_notices = ["French skipped"]
        session.indexed_query_error = "Translation failed"
        session.indexed_query_warning_keys = {("alternative", "fr")}
        session.retrieval_queries_used = ["expanded query"]
        session.reset_turn_state()
        assert session.indexed_query_notices == []
        assert session.indexed_query_error is None
        assert session.indexed_query_warning_keys == set()
        assert session.retrieval_queries_used == []

    def test_retrieval_language_initial_and_reset_defaults(self):
        session = Session()
        assert session.retrieval_language is None
        assert session.keyword_action_status == "not_run"

        session.reset_turn_state()
        assert session.retrieval_language == "english"
        assert session.keyword_action_status == "not_run"

    def test_effective_query_reason_defaults_to_none(self):
        s = Session()
        assert s.effective_query_reason is None

    def test_effective_query_defaults_to_none(self):
        s = Session()
        assert s.effective_query is None

    def test_both_reset_independently(self):
        """Verify the two fields are distinct attributes, not aliases."""
        s = Session()
        s.effective_query = "translated query"
        assert s.effective_query_reason is None
        s.effective_query_reason = "translated"
        assert s.effective_query == "translated query"


# ===========================================================================
# Notice label mapping — mirrors the dict in Chatter.run()
# ===========================================================================

_NOTICE_LABELS: dict[str, str] = {
    "translated": "Translated query",
    "rewritten": "Rewritten query",
    "translated+rewritten": "Translated & rewritten query",
}


def _resolve_label(reason: str | None) -> str:
    """Replicate the exact label-resolution logic from Chatter.run()."""
    r = (reason or "").strip() or "changed"
    return _NOTICE_LABELS.get(r, "Query (changed)")


class TestNoticeLabelMapping:
    @pytest.mark.parametrize(
        "reason,expected",
        [
            ("translated", "Translated query"),
            ("rewritten", "Rewritten query"),
            ("translated+rewritten", "Translated & rewritten query"),
            ("changed", "Query (changed)"),
            ("other_unknown", "Query (changed)"),
            (None, "Query (changed)"),
            ("", "Query (changed)"),
        ],
    )
    def test_label_for_reason(self, reason: str | None, expected: str):
        assert _resolve_label(reason) == expected

    def test_notice_string_contains_label_and_query(self):
        """Verify the notice string format matches what Chatter produces."""
        label = _resolve_label("translated")
        effective_q = "do hedgehogs have spines?"
        notice = f'\U0001f50d *{label}: "{effective_q}"*\n\n---\n\n'
        assert notice.startswith("\U0001f50d")
        assert "Translated query" in notice
        assert effective_q in notice
        assert notice.endswith("---\n\n")

    def test_notice_string_for_rewritten(self):
        label = _resolve_label("rewritten")
        effective_q = "does the hedgehog have spines?"
        notice = f'\U0001f50d *{label}: "{effective_q}"*\n\n---\n\n'
        assert "Rewritten query" in notice

    def test_notice_string_for_translated_plus_rewritten(self):
        label = _resolve_label("translated+rewritten")
        effective_q = "do hedgehogs have spines?"
        notice = f'\U0001f50d *{label}: "{effective_q}"*\n\n---\n\n'
        assert "Translated & rewritten query" in notice


# ===========================================================================
# Stubs for Chatter.run() tests
# ===========================================================================


class _StubConfig:
    def __init__(self, friendly_name: str = "RAGChatService") -> None:
        self.friendly_name = friendly_name

    def get_str(self, key: str, default: str = "") -> str:
        return self.friendly_name if key == "_FRIENDLY_NAME" else default

    def get(self, key: str, default: Any = None) -> Any:
        return default

    def get_bool(self, key: str, default: bool = False) -> bool:
        return default

    def get_list(self, key: str, default: list | None = None) -> list:
        return default or []

    def get_dict(self, key: str, default: dict | None = None) -> dict:
        return default or {}


class _StubPretty:
    def write(self, *a: Any, **kw: Any) -> None:
        pass


class _StubConfidenceLogger:
    def flush_turn_csv(
        self,
        _session: Any,
        *,
        outcome: str,
        answer_text: str = "",
    ) -> None:
        _ = (outcome, answer_text)

    def log_step(self, *a: Any, **kw: Any) -> None:
        _ = (a, kw)

    def log_language_detection(self, *a: Any, **kw: Any) -> None:
        _ = (a, kw)


class _StubSession:
    """Minimal Session-like object satisfying Chatter.run() field checks."""

    def __init__(self, query: str = "original query") -> None:
        self.query = query
        self.retriever_k = 10
        self.max_output_tokens = 512
        self.temperature = 0.1
        self.top_k = 40
        self.top_p = 0.9
        self.effective_query: str | None = None
        self.effective_query_reason: str | None = None
        self.keyword_action_split: KeywordActionSplit | None = None
        self.user_query_input: str | None = None
        self.history_rewrite_output_query: str | None = None
        self.history_rewrite_input_query: str | None = None
        self.final_retrieval_query: str | None = None
        self.retrieval_queries_used: list[str] = []
        self.indexed_query_notices: list[str] = []
        self.indexed_query_error: str | None = None
        self.clarification_response: str | None = None
        self.web_search = False
        self.retrieve_mode = "ALL"
        self.debug_level = 0
        self.debug_mode = "ge"
        self.is_service = False
        self.ollamaTopLevelParams: dict | None = None
        self._flow_visualizer: Any = None


class _RagStub:
    """Simulates rag.retrieve(): sets session state and returns (context, 0)."""

    def __init__(
        self,
        effective_q: str | None,
        reason: str | None,
        clarification: str,
    ) -> None:
        self._effective_q = effective_q
        self._reason = reason
        self._clarification = clarification

    @staticmethod
    def parse_chat_command(query: str) -> tuple[str, str]:
        from Chat.RAGChatImpl import RAGChatImpl

        return RAGChatImpl.parse_chat_command(query)

    def retrieve(self, session: _StubSession) -> tuple[str, int]:
        session.effective_query = self._effective_q
        session.effective_query_reason = self._reason
        session.clarification_response = self._clarification
        return ("", 0)


def _make_chatter(rag_stub: _RagStub) -> Any:
    """Build an uninitialised Chatter instance with only the fields run() needs."""
    from Chat.Chatter import Chatter

    chatter: Any = object.__new__(Chatter)
    chatter.is_streaming = False
    chatter.llm_model = "stub-model"
    chatter.prompt = "{input}"
    chatter.prompt_name = None
    chatter.rag = rag_stub
    chatter.cfg = _StubConfig()
    chatter.pretty = _StubPretty()
    chatter.pretty_always = chatter.pretty
    chatter.confidence_logger = _StubConfidenceLogger()
    # terminal_line_size is a @property — it reads from self.cfg (returns 160 when None)
    return chatter


# ===========================================================================
# Chatter clarification-path tests
# ===========================================================================


class TestChatterClarificationNotice:
    def test_flow_list_finishes_before_clarification_is_rendered(self):
        from Orchestrator.FlowVisionalizer import FlowVisionalizer

        events: list[str] = []
        writer = Mock()

        def record_flow(*_args: Any, **_kwargs: Any) -> None:
            events.append(f"flow:{_args!r}:{_kwargs!r}")

        writer.write.side_effect = record_flow
        tracker = FlowVisionalizer(writer, include_answer=True)
        tracker.rendered = True
        chatter = _make_chatter(_RagStub(None, None, "Please clarify."))

        def record_answer(*_args: Any, **_kwargs: Any) -> None:
            events.append(f"answer:{_args!r}:{_kwargs!r}")

        chatter.print_llm_answer = Mock(side_effect=record_answer)
        session = _StubSession("question")
        session.clarification_response = "Please clarify."
        session._flow_visualizer = tracker

        chatter._handle_no_results(session, "question", "", None, None)

        assert events[-1].startswith("answer:")
        assert any(event.startswith("flow:") for event in events[:-1])
        assert tracker.finished
        finish_count = sum(event.startswith("flow:") for event in events)
        tracker.finish()
        assert sum(event.startswith("flow:") for event in events) == finish_count

    @pytest.mark.parametrize(
        ("web_mode", "expected"),
        [
            ("1", "Local-only search"),
            ("0", "Web search unavailable"),
        ],
    )
    def test_cli_no_results_includes_web_status_in_answer(
        self,
        monkeypatch,
        web_mode,
        expected,
    ):
        monkeypatch.setenv("WEB_SEARCH_MODE", web_mode)
        chatter = _make_chatter(_RagStub(None, None, "Please clarify."))
        chatter.cfg = _StubConfig("RAGChat")
        chatter.print_llm_answer = Mock()
        session = _StubSession("question")

        success, answer = chatter.run(session)

        assert success and answer
        assert answer.count(expected) == 1
        assert expected in chatter.print_llm_answer.call_args.args[0]
        assert "Please clarify." in answer

    @pytest.mark.parametrize("friendly_name", ["RAGChat", "RAGChatService"])
    @pytest.mark.parametrize("is_service", [False, True])
    @pytest.mark.parametrize("with_callback", [False, True])
    @pytest.mark.parametrize(
        ("web_mode", "expected"),
        [
            ("1", "Local-only search"),
            ("0", "Web search unavailable"),
        ],
    )
    def test_web_notice_depends_on_application_name(
        self,
        monkeypatch,
        friendly_name,
        is_service,
        with_callback,
        web_mode,
        expected,
    ):
        monkeypatch.setenv("WEB_SEARCH_MODE", web_mode)
        chatter = _make_chatter(_RagStub(None, None, "Please clarify."))
        chatter.cfg = _StubConfig(friendly_name)
        chatter.print_llm_answer = Mock()
        session = _StubSession("question")
        session.is_service = is_service
        chunks = []

        success, answer = chatter.run(
            session,
            apiChunkHandler=chunks.append if with_callback else None,
        )

        assert success and answer
        assert answer.count(expected) == (1 if friendly_name == "RAGChat" else 0)
        assert "Please clarify." in answer
        if with_callback:
            assert "".join(chunks) == "❔  Please clarify."

    def test_clarification_does_not_emit_splitter_turn_summary(self):
        chatter = _make_chatter(_RagStub(None, None, "Please clarify."))
        chatter.pretty_always = Mock()
        session = _StubSession("question")

        success, _ = chatter.run(session)

        assert success is True
        chatter.pretty_always.write.assert_not_called()

    def test_incomplete_coverage_notice_is_returned_and_streamed_without_rewrite(self):
        session = _StubSession("question")
        session.indexed_query_notices = [
            "French indexed searches skipped; coverage is incomplete."
        ]
        success, message, chunks = self._call(session, _RagStub(None, None, "Clarify?"))
        assert success is True
        assert message is not None
        assert "Retrieval coverage notice" in message
        assert "French indexed searches skipped" in message
        assert "French indexed searches skipped" in chunks[0]

    def test_translation_error_stops_before_generation_and_reports_language(self):
        from Commons.Exceptions import QueryTranslationError

        class _FailingRag:
            parse_chat_command = staticmethod(_RagStub.parse_chat_command)

            def retrieve(self, session):
                raise QueryTranslationError(
                    "Cannot translate the query for document language 'fr'."
                )

        chatter = _make_chatter(_FailingRag())
        session = _StubSession("question")
        chunks = []
        success, message = chatter.run(session, apiChunkHandler=chunks.append)
        assert success is False
        assert message == session.indexed_query_error
        assert "Retrieval stopped" in message and "'fr'" in message
        assert chunks == [message]

    @pytest.mark.parametrize(
        ("is_service", "with_callback"),
        [(False, False), (True, False), (True, True)],
    )
    def test_missing_collection_is_a_recoverable_turn_failure(
        self,
        is_service,
        with_callback,
    ):
        from Commons.Exceptions import CollectionNotFoundError
        from Gui.Colors import RED

        message = (
            r"Collection 'missing' not found at D:\private\docs\missing. "
            "Create a new collection running "
            "RAGLoad.py --collection MyCollection or provide an existing collection."
        )

        class SwitchingRag(_RagStub):
            def retrieve(self, session: Any) -> tuple[str, int]:
                if session.collection_name == "missing":
                    raise CollectionNotFoundError(message)
                return super().retrieve(session)

        chatter = _make_chatter(
            SwitchingRag(None, None, "Ready for your next question.")
        )
        chatter.pretty = Mock()
        chatter.confidence_logger = Mock()
        session = Session()
        session.query = "question"
        session.retriever_k = 10
        session.max_output_tokens = 512
        session.temperature = 0.1
        session.top_k = 40
        session.top_p = 0.9
        session.collection_name = "missing"
        session.is_service = is_service
        chunks = []

        success, response = chatter.run(
            session,
            apiChunkHandler=chunks.append if with_callback else None,
        )

        assert success is False
        expected = (
            "Collection unavailable. Select an existing collection and retry."
            if is_service
            else message
        )
        assert response == session.indexed_query_error == expected
        assert chunks == ([expected] if with_callback else [])
        chatter.pretty.write.assert_any_call("W", "Collection", message, color=RED)
        chatter.confidence_logger.flush_turn_csv.assert_called_once_with(
            session,
            outcome="collection_unavailable",
            answer_text=expected,
        )

        session.collection_name = "existing"
        success, response = chatter.run(session)
        assert success is True
        assert "Ready for your next question." in response

    def _call(
        self, session: _StubSession, rag_stub: _RagStub
    ) -> tuple[bool, str | None, list[str]]:
        chunks: list[str] = []
        chatter = _make_chatter(rag_stub)
        success, msg = chatter.run(session, apiChunkHandler=chunks.append)
        return success, msg, chunks

    # -------------------------------------------------------------------
    # No notice when query is unchanged
    # -------------------------------------------------------------------

    def test_no_notice_when_effective_query_is_none(self):
        """effective_query=None → clarification only, no notice prefix."""
        s = _StubSession("what are mammals?")
        rag = _RagStub(None, None, "Could you clarify?")
        success, msg, chunks = self._call(s, rag)
        assert success is True
        assert msg == "❔  Could you clarify?"
        assert "\U0001f50d" not in (msg or "")
        assert len(chunks) == 1
        assert chunks[0] == "❔  Could you clarify?"

    def test_no_notice_when_effective_query_equals_original(self):
        """effective_query same as session.query → condition false → no notice."""
        s = _StubSession("what are mammals?")
        rag = _RagStub("what are mammals?", "translated", "Could you clarify?")
        success, msg, chunks = self._call(s, rag)
        assert "\U0001f50d" not in (msg or "")
        assert msg == "❔  Could you clarify?"

    # -------------------------------------------------------------------
    # Notice is shown for each reason value
    # -------------------------------------------------------------------

    def test_notice_translated(self):
        """Translated query: notice says 'Translated query'."""
        s = _StubSession("haben igel stacheln?")
        rag = _RagStub("Is it igel?", "translated", "I'm not sure what 'it' refers to.")
        success, msg, chunks = self._call(s, rag)
        assert success is True
        assert msg is not None
        assert msg.startswith('\U0001f4c4 *Original query: "haben igel stacheln?"*')
        assert "\U0001f50d *Translated query:" in msg
        assert "Is it igel?" in msg
        assert "I'm not sure what 'it' refers to." in msg

    def test_notice_rewritten(self):
        """Rewritten query: notice says 'Rewritten query'."""
        s = _StubSession("does it eat fish?")
        rag = _RagStub("does the dolphin eat fish?", "rewritten", "Could you clarify?")
        success, msg, chunks = self._call(s, rag)
        assert "\U0001f50d *Rewritten query:" in (msg or "")
        assert "does the dolphin eat fish?" in (msg or "")

    def test_notice_translated_plus_rewritten(self):
        """Translated+rewritten: notice says 'Translated & rewritten query'."""
        s = _StubSession("hat es stacheln?")
        rag = _RagStub(
            "do hedgehogs have spines?", "translated+rewritten", "Clarify please."
        )
        success, msg, chunks = self._call(s, rag)
        assert "\U0001f50d *Translated & rewritten query:" in (msg or "")
        assert "do hedgehogs have spines?" in (msg or "")

    def test_notice_unknown_reason_uses_fallback_label(self):
        """Unrecognised reason → fallback label 'Query (changed)'."""
        s = _StubSession("original?")
        rag = _RagStub("changed query", "some_other_reason", "Clarify?")
        success, msg, chunks = self._call(s, rag)
        assert "\U0001f50d *Query (changed):" in (msg or "")

    # -------------------------------------------------------------------
    # Streaming order: notice chunk arrives before clarification chunk
    # -------------------------------------------------------------------

    def test_chunks_order_notice_then_clarification(self):
        """apiChunkHandler receives the notice chunk first, clarification second."""
        s = _StubSession("haben igel stacheln?")
        rag = _RagStub("Is it igel?", "translated", "Please clarify.")
        success, msg, chunks = self._call(s, rag)
        assert len(chunks) == 2
        assert "\U0001f50d" in chunks[0]
        assert "Translated query" in chunks[0]
        assert "Please clarify" in chunks[1]

    def test_chunks_single_when_no_notice(self):
        """No notice → only one chunk (the clarification) is sent."""
        s = _StubSession("what are mammals?")
        rag = _RagStub(None, None, "Please clarify.")
        success, msg, chunks = self._call(s, rag)
        assert len(chunks) == 1

    @pytest.mark.parametrize(
        "query,effective_query,action,changed",
        [
            ("create a table", "Which animals do herding?", "Create a table.", True),
            ("Which animals do herding?", None, "Create a table.", True),
            ("Does it herd?", "Do dogs herd?", None, True),
            ("Which animals do herding?", "Which animals do herding?", None, False),
            ("create a table", "create a table", "create a table", False),
        ],
    )
    def test_split_notice_shows_original_subject_and_action_only_when_changed(
        self,
        query,
        effective_query,
        action,
        changed,
    ):
        session = _StubSession(query)
        session.keyword_action_split = KeywordActionSplit(
            retrieval_queries=[effective_query or query],
            action_part=action,
            answer_instruction="Using only the retrieved context, answer the request.",
            entities=[],
            key_words=[],
            subject_query=effective_query or query,
        )
        success, message, chunks = self._call(
            session, _RagStub(effective_query, "rewritten", "Please clarify.")
        )

        assert success and message is not None
        assert "".join(chunks) == message
        if changed:
            assert f'Original query: "{query}"' in chunks[0]
            assert f'Rewritten query: "{effective_query or query}"' in chunks[0]
            assert f'Action: "{action or "(none)"}"' in chunks[0]
            assert len(chunks) == 2
        else:
            assert "Original query:" not in message
            assert "Rewritten query:" not in message
            assert "Action:" not in message
            assert len(chunks) == 1

    def test_new_topic_keeps_changed_query_details_without_command_prefix(self):
        session = _StubSession("new: Was essen Igel?")
        session.user_query_input = session.query

        success, message, chunks = self._call(
            session, _RagStub("What do hedgehogs eat?", "translated", "Please clarify.")
        )

        assert success and message is not None
        assert 'Original query: "Was essen Igel?"' in message
        assert 'Translated query: "What do hedgehogs eat?"' in message
        assert "new:" not in message
        assert "".join(chunks) == message

    def test_notice_includes_all_distinct_normalized_and_dispatched_query_forms(self):
        session = _StubSession("Fressen sie Fleisch?")
        session.history_rewrite_input_query = "Do they eat meat?"
        session.history_rewrite_output_query = "Fressen Katzen und Igel Fleisch?"
        session.final_retrieval_query = "Do cats and hedgehogs eat meat?"
        session.retrieval_queries_used = [
            session.final_retrieval_query,
            "cats hedgehogs meat carnivore diet",
            "Katzen Igel Fleisch Nahrung",
            "cats hedgehogs meat carnivore diet",
        ]
        session.keyword_action_split = KeywordActionSplit(
            retrieval_queries=[session.final_retrieval_query],
            subject_query=session.final_retrieval_query,
            action_part="Create a table.",
            answer_instruction="Using only the retrieved context, create a table.",
            entities=[],
            key_words=[],
        )

        success, message, chunks = self._call(
            session,
            _RagStub(
                session.final_retrieval_query, "translated+rewritten", "Please clarify."
            ),
        )

        assert success and message is not None
        assert 'Original query: "Fressen sie Fleisch?"' in message
        assert 'Translated query: "Do they eat meat?"' in message
        assert f'Rewritten query: "{session.history_rewrite_output_query}"' in message
        assert f'Retrieval query: "{session.final_retrieval_query}"' in message
        assert "Expanded / alternate retrieval queries (executed):" in message
        assert message.count("cats hedgehogs meat carnivore diet") == 1
        assert message.count("Katzen Igel Fleisch Nahrung") == 1
        assert 'Action: "Create a table."' in message
        notice_body = chunks[0].split("\n\n---", 1)[0]
        assert "\n\n" in notice_body
        assert f'{Symbols.sym_icon("RETRIEVAL")}*Expanded / alternate' in notice_body
        assert f'{Symbols.sym_icon("ACTION")}*Action:' in notice_body
        assert "\033" not in chunks[0]
        assert "".join(chunks) == message
        assert "Expanded / alternate retrieval queries (executed):" in chunks[0]

    @pytest.mark.parametrize("expanded", [False, True])
    def test_expansion_without_a_rewrite_shows_only_distinct_query_forms(
        self, expanded
    ):
        query = "Do cats eat meat?"
        session = _StubSession(query)
        session.retrieval_queries_used = [
            query,
            "cats meat carnivore diet" if expanded else query,
        ]

        success, message, chunks = self._call(
            session, _RagStub(None, None, "Please clarify.")
        )

        assert success and message is not None
        assert (
            "Expanded / alternate retrieval queries (executed):" in message
        ) is expanded
        if expanded:
            assert f'Original query: "{query}"' in message
            assert f'Rewritten query: "{query}"' in message
            assert '\u2022 "cats meat carnivore diet"' in message
        else:
            assert "Original query:" not in message
            assert "Rewritten query:" not in message
        assert "".join(chunks) == message

    # -------------------------------------------------------------------
    # Return value: notice is part of msg regardless of API vs CLI
    # -------------------------------------------------------------------

    def test_notice_in_return_value_for_cli(self):
        """run() return value includes notice even with no apiChunkHandler."""
        s = _StubSession("haben igel stacheln?")
        rag = _RagStub("Is it igel?", "translated", "Please clarify.")
        chatter = _make_chatter(rag)
        success, msg = chatter.run(session=s, apiChunkHandler=None)
        assert success is True
        assert msg is not None
        assert "\U0001f50d *Translated query:" in msg
        assert "Is it igel?" in msg
        assert "Please clarify" in msg


@pytest.mark.parametrize("clarification", ["Please clarify.", None])
def test_cli_repeats_original_query_before_no_results_answer_at_debug_zero(
    capsys: pytest.CaptureFixture[str],
    clarification: str | None,
):
    class RewritingRag(_RagStub):
        def retrieve(self, session: _StubSession) -> tuple[str, int]:
            session.query = "rewritten query"
            return super().retrieve(session)

    chatter = _make_chatter(RewritingRag("rewritten query", "rewritten", clarification))
    chatter.cfg.get_dict = lambda _key: {}
    session = _StubSession("What do they eat?")
    for query in ("What do they eat?", "Where do they live?"):
        session.query = query
        success, answer = chatter.run(session)
        output = capsys.readouterr().out
        assert success and answer
        assert output.count(f'Original query: "{query}"') == 1
        assert "Rewritten query:" in output
        assert "💬" in output.splitlines()[0]


@pytest.mark.parametrize("service", [False, True])
def test_service_answer_does_not_repeat_cli_query(
    capsys: pytest.CaptureFixture[str],
    service: bool,
):
    chatter = _make_chatter(_RagStub(None, None, "Please clarify."))
    session = _StubSession("private original query")
    session.is_service = service
    chunks: list[str] = []
    callback = None if service else chunks.append

    success, answer = chatter.run(session, apiChunkHandler=callback)

    assert success and answer == "❔  Please clarify."
    assert "Original query:" not in capsys.readouterr().out
    if callback:
        assert chunks == [answer]


@pytest.mark.parametrize("operation", ["", '\n```mermaid\nA["Subject"]\n```\n'])
def test_unchanged_query_does_not_repeat_rendered_user_query(operation: str):
    from markdown_it import MarkdownIt

    from Chat.Chatter import Chatter

    query = "How heavy are camels?"
    rendered_query = query + operation
    notice = Chatter._build_query_notice(
        object.__new__(Chatter),
        _StubSession(query),
        query,
        rendered_query=rendered_query,
    )

    assert "Rendered user query:" not in notice
    assert "Original query:" in notice
    assert "Rewritten query:" in notice
    fences = [token for token in MarkdownIt().parse(notice) if token.type == "fence"]
    assert not fences


def test_query_details_omit_missing_fields_and_escape_markdown():
    from markdown_it import MarkdownIt
    from Chat.Chatter import Chatter

    session = Session()
    session.keyword_action_split = KeywordActionSplit(
        retrieval_queries=["hedgehogs"],
        subject_query="hedgehogs",
        action_part=None,
        answer_instruction="Using only the retrieved context,\nshow *facts* about <animals>.",
        entities=[],
        key_words=[],
    )
    notice = Chatter._build_query_notice(
        object.__new__(Chatter),
        session,
        "hedgehogs",
        rendered_query="full prompt\n\nAdd evidence phrases.",
    )

    assert "Requested operation to execute" not in notice
    assert "Resolved information subject:" not in notice
    assert "Rendered user query:" not in notice
    assert "Add evidence phrases." not in notice
    html = MarkdownIt().render(notice)
    assert "show *facts* about &lt;animals&gt;." in html
    assert "<em>facts</em>" not in html
